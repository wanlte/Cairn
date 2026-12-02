from __future__ import annotations

from apps.api.db.models.knowledge import KnowledgeChunk, KnowledgeFile, KnowledgeSource
from apps.api.knowledge import parsers, scanner
from apps.api.knowledge.schemas import KnowledgeSearchRequest, KnowledgeSourceCreate
from apps.api.knowledge.service import knowledge_service


def test_classify_and_chunk_markdown(tmp_path):
    path = tmp_path / "note.md"
    path.write_text("# 标题\n\n第一段内容。\n\n第二段内容。", encoding="utf-8")

    assert parsers.classify_file("note.md") == "md"
    text = parsers.parse_to_text(path, "md")
    chunks = parsers.chunk_text(text, "md")
    assert chunks and any("第一段" in chunk for chunk in chunks)


def test_scanner_discovers_supported_files_and_skips_junk(tmp_path):
    (tmp_path / "a.md").write_text("hello", encoding="utf-8")
    (tmp_path / "b.txt").write_text("world", encoding="utf-8")
    (tmp_path / "c.py").write_text("print(1)", encoding="utf-8")
    (tmp_path / "d.bin").write_bytes(b"\x00\x01")
    node_modules = tmp_path / "node_modules"
    node_modules.mkdir()
    (node_modules / "x.js").write_text("ignored", encoding="utf-8")

    found = scanner.discover(tmp_path)
    keys = {item.rel_path for item in found}
    assert keys == {"a.md", "b.txt", "c.py"}
    assert all(item.fingerprint for item in found)


async def test_sources_roundtrip(db_session, tmp_path):
    await knowledge_service.save_source(
        db_session, 1, KnowledgeSourceCreate(root_path=str(tmp_path), is_enabled=True)
    )
    sources = await knowledge_service.sources(db_session, 1)
    assert len(sources) == 1
    assert sources[0].root_path == str(tmp_path)
    assert sources[0].file_count == 0


async def test_search_bm25_over_inserted_chunks(db_session):
    source = KnowledgeSource(user_id=1, root_path="/tmp/x", is_enabled=True)
    db_session.add(source)
    await db_session.flush()

    file_row = KnowledgeFile(
        source_id=source.id,
        user_id=1,
        rel_path="a.md",
        source_key="a.md",
        file_type="md",
        file_fingerprint="fingerprint",
        file_size=10,
        title="a.md",
        status="indexed",
        chunk_count=1,
    )
    db_session.add(file_row)
    await db_session.flush()

    db_session.add(
        KnowledgeChunk(
            file_id=file_row.id,
            user_id=1,
            seq=0,
            content="关于 pgvector 向量检索的说明",
            content_hash="hash",
            char_count=14,
        )
    )
    await db_session.flush()

    result = await knowledge_service.search(
        db_session,
        1,
        KnowledgeSearchRequest(query="pgvector", enable_vector=False, enable_bm25=True),
    )
    assert result.items
    assert any("pgvector" in item.snippet for item in result.items)
    assert result.used_bm25 is True
    assert result.used_vector is False


async def test_insights_aggregate(db_session):
    source = KnowledgeSource(user_id=1, root_path="/tmp/y", is_enabled=True)
    db_session.add(source)
    await db_session.flush()
    file_row = KnowledgeFile(
        source_id=source.id,
        user_id=1,
        rel_path="b.md",
        source_key="b.md",
        file_type="md",
        file_fingerprint="fingerprint",
        file_size=10,
        title="b.md",
        status="indexed",
        chunk_count=1,
    )
    db_session.add(file_row)
    await db_session.flush()
    db_session.add(
        KnowledgeChunk(
            file_id=file_row.id,
            user_id=1,
            seq=0,
            content="机器学习 学习 学习 复盘",
            content_hash="hash",
            char_count=12,
        )
    )
    await db_session.flush()

    result = await knowledge_service.insights(db_session, 1, window_days=14, use_llm=False)
    assert result.stats["totals"]["chunks"] == 1
    assert result.stats["recent_top_terms"]
    assert result.summary is None


async def test_knowledge_requires_auth(client):
    resp = await client.get("/api/v1/knowledge/sources")
    assert resp.status_code == 401


async def test_knowledge_endpoints_flow(client, tmp_path):
    await client.post(
        "/api/v1/auth/register", json={"email": "kb@x.com", "password": "password123"}
    )
    tokens = (
        await client.post(
            "/api/v1/auth/login",
            json={"email": "kb@x.com", "password": "password123"},
        )
    ).json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    resp = await client.post(
        "/api/v1/knowledge/sources",
        json={"root_path": str(tmp_path), "is_enabled": True},
        headers=headers,
    )
    assert resp.status_code == 200
    assert resp.json()["root_path"] == str(tmp_path)

    resp = await client.get("/api/v1/knowledge/sources", headers=headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 1

    resp = await client.get("/api/v1/knowledge/files", headers=headers)
    assert resp.status_code == 200
    assert resp.json() == []

    resp = await client.post(
        "/api/v1/knowledge/search",
        json={"query": "hello", "enable_vector": False, "enable_bm25": True},
        headers=headers,
    )
    assert resp.status_code == 200
    assert resp.json()["items"] == []

    resp = await client.get("/api/v1/knowledge/insights?llm=false", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["stats"]["totals"]["chunks"] == 0
