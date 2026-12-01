from __future__ import annotations

import json
import zipfile

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker

from apps.api.db.models.export_job import VaultExportJob
from apps.api.errors import AppError
from apps.api.exports.schemas import VaultExportRequest
from apps.api.exports.vault import VaultService, build_vault_files
from apps.api.ingestion.local.decoders import decode, decode_jsonl
from apps.api.ingestion.local.discovery import discover
from apps.api.ingestion.normalizer import Normalizer
from apps.api.ingestion.schemas import SourceType
from apps.api.ingestion.web import _is_public_host


def test_jsonl_decoder_and_orphan_timestamp(tmp_path):
    path = tmp_path / "session.jsonl"
    events = [
        {"role": "user", "content": "问题", "timestamp": "2026-12-01T10:00:00Z"},
        {"role": "assistant", "content": "回答", "timestamp": "2026-12-01T10:00:01Z"},
        {"role": "tool", "content": "不应入库"},
        {"role": "user", "content": "未配对问题", "timestamp": "2026-12-01T10:00:02Z"},
    ]
    path.write_text("\n".join(json.dumps(x) for x in events), encoding="utf-8")
    items = decode_jsonl(path)
    conversation = Normalizer().normalize(
        raw_text="", items=items, source_type=SourceType.LOCAL_SESSION, source_ref="test"
    )
    assert len(conversation.turns) == 2
    assert conversation.turns[-1].assistant_content == ""
    assert conversation.captured_at.isoformat().startswith("2026-12-01T10:00:00")
    assert all(
        "不应入库" not in turn.user_content + turn.assistant_content for turn in conversation.turns
    )


def test_discovery_incremental_fingerprint_and_dsh_guard(tmp_path):
    sample = tmp_path / "session.jsonl"
    sample.write_text('{"role":"user","content":"hi"}\n', encoding="utf-8")
    files = discover(tmp_path, "generic_jsonl")
    assert len(files) == 1 and len(files[0].fingerprint) == 64
    sample.write_text('{"role":"user","content":"changed"}\n', encoding="utf-8")
    assert discover(tmp_path, "generic_jsonl")[0].fingerprint != files[0].fingerprint
    with pytest.raises(AppError, match="真实样本"):
        decode(sample, "dsh")


async def test_vault_empty_build_is_deterministic_and_downloadable(
    db_session, monkeypatch, tmp_path
):
    from apps.api.exports import vault

    monkeypatch.setattr(vault, "ARCHIVE_DIR", tmp_path)
    options = VaultExportRequest()
    first = await build_vault_files(db_session, 999991, options)
    second = await build_vault_files(db_session, 999991, options)
    assert first.keys() == second.keys()
    assert first["README.md"] == second["README.md"]
    assert "manifest.json" in first and "views/graph.html" in first
    assert "generated_at" in json.loads(first["manifest.json"])

    factory = async_sessionmaker(db_session.bind, expire_on_commit=False)
    monkeypatch.setattr(vault, "SessionLocal", factory)
    job = VaultExportJob(user_id=999991, status="queued", options_json=options.model_dump())
    db_session.add(job)
    await db_session.commit()
    await VaultService().build(job.id)
    await db_session.refresh(job)
    assert job.status == "succeeded"
    path = await VaultService.download(db_session, 999991, job.id)
    with zipfile.ZipFile(path) as archive:
        assert "cairn-vault/README.md" in archive.namelist()
        assert archive.read("cairn-vault/manifest.json")
    with pytest.raises(AppError, match="不存在"):
        await VaultService.download(db_session, 999992, job.id)


async def test_scan_retry_reuses_candidates(db_session, monkeypatch, tmp_path):
    from apps.api.db.models.local_source import LocalScanJob, LocalSourceConfig
    from apps.api.ingestion.local import service as local_module

    (tmp_path / "session.jsonl").write_text(
        '{"role":"user","content":"问题"}\n{"role":"assistant","content":"回答"}\n',
        encoding="utf-8",
    )
    source = LocalSourceConfig(
        user_id=1, source_kind="generic_jsonl", root_path=str(tmp_path), is_enabled=True
    )
    db_session.add(source)
    await db_session.flush()
    job = LocalScanJob(user_id=1, source_id=source.id, mode="full", status="queued", counts_json={})
    db_session.add(job)
    await db_session.commit()
    monkeypatch.setattr(
        local_module, "SessionLocal", async_sessionmaker(db_session.bind, expire_on_commit=False)
    )
    service = local_module.LocalScanService()
    await service.run_scan(job.id)
    await service.run_scan(job.id)
    candidates = await service.candidates(db_session, 1, job.id)
    assert len(candidates) == 1
    assert candidates[0]["status"] == "parsed"


async def test_local_candidate_commit_and_duplicate(db_session, monkeypatch, tmp_path):
    from apps.api.db.models.local_source import LocalScanCandidate, LocalScanJob
    from apps.api.ingestion.local import service as local_module

    sample = tmp_path / "session.jsonl"
    sample.write_text(
        '{"role":"user","content":"本地测试问题"}\n{"role":"assistant","content":"本地测试回答"}\n',
        encoding="utf-8",
    )
    items = decode_jsonl(sample)
    job = LocalScanJob(user_id=1, source_id=999, mode="full", status="succeeded", counts_json={})
    db_session.add(job)
    await db_session.flush()
    candidate = LocalScanCandidate(
        scan_job_id=job.id,
        source_key="session.jsonl",
        file_fingerprint="a" * 64,
        status="parsed",
        preview_json={"items": [item.model_dump(mode="json") for item in items]},
    )
    db_session.add(candidate)
    await db_session.commit()
    monkeypatch.setattr(
        local_module, "SessionLocal", async_sessionmaker(db_session.bind, expire_on_commit=False)
    )
    from apps.api.ingestion.local import committer as committer_module

    monkeypatch.setattr(
        committer_module,
        "SessionLocal",
        async_sessionmaker(db_session.bind, expire_on_commit=False),
    )
    service = local_module.LocalScanService()
    first = await service.commit(db_session, 1, job.id, [candidate.id])
    second = await service.commit(db_session, 1, job.id, [candidate.id])
    assert first[0]["status"] == "committed"
    assert second[0]["status"] == "duplicate"


def test_private_hosts_are_blocked():
    assert _is_public_host("127.0.0.1") is False
    assert _is_public_host("169.254.169.254") is False
    assert _is_public_host("10.0.0.1") is False


async def test_local_sources_api_and_unsafe_share(client, tmp_path):
    from tests.test_ingestion import auth_headers

    headers = await auth_headers(client, "local-vault@x.com")
    listing = await client.get("/api/v1/ingestion/local/sources", headers=headers)
    assert listing.status_code == 200
    assert (
        next(x for x in listing.json() if x["source_kind"] == "dsh")["capability_status"]
        == "待验证"
    )
    saved = await client.post(
        "/api/v1/ingestion/local/sources",
        headers=headers,
        json={"source_kind": "generic_jsonl", "root_path": str(tmp_path), "is_enabled": True},
    )
    assert saved.status_code == 200
    unsafe = await client.post(
        "/api/v1/ingestion/share-link/preview",
        headers=headers,
        json={"url": "http://127.0.0.1/private"},
    )
    assert unsafe.status_code == 422
    assert unsafe.json()["code"] == "SHARE_FETCH_FAILED"
