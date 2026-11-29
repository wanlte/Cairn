async def _token(client, email: str) -> str:
    await client.post(
        "/api/v1/auth/register", json={"email": email, "password": "password123"}
    )
    response = await client.post(
        "/api/v1/auth/login", json={"email": email, "password": "password123"}
    )
    return response.json()["access_token"]


async def test_profile_read_update_and_password_change(client):
    token = await _token(client, "profile@x.com")
    headers = {"Authorization": f"Bearer {token}"}

    me = await client.get("/api/v1/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == "profile@x.com"
    assert me.json()["nickname"] == ""
    assert me.json()["avatar_preset"] == "spark"

    updated = await client.patch(
        "/api/v1/auth/me",
        json={
            "nickname": "小林",
            "bio": "把对话变成成长记录",
            "avatar_preset": "pulse",
            "avatar_color": "#14B8A6",
        },
        headers=headers,
    )
    assert updated.status_code == 200
    assert updated.json()["nickname"] == "小林"
    assert updated.json()["avatar_preset"] == "pulse"
    assert updated.json()["avatar_color"] == "#14B8A6"

    invalid = await client.patch(
        "/api/v1/auth/me", json={"avatar_preset": "unknown"}, headers=headers
    )
    assert invalid.status_code == 422

    wrong = await client.post(
        "/api/v1/auth/change-password",
        json={"old_password": "wrongpass123", "new_password": "newpass123"},
        headers=headers,
    )
    assert wrong.status_code == 400
    assert wrong.json()["code"] == "INVALID_PASSWORD"

    changed = await client.post(
        "/api/v1/auth/change-password",
        json={"old_password": "password123", "new_password": "newpass123"},
        headers=headers,
    )
    assert changed.status_code == 200
    assert changed.json() == {"updated": True}

    login = await client.post(
        "/api/v1/auth/login",
        json={"email": "profile@x.com", "password": "newpass123"},
    )
    assert login.status_code == 200
