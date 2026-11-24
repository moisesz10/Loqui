import io
import uuid
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_full_auth_servers_invites_messages_community_and_uploads():
    suffix = uuid.uuid4().hex[:6]
    # 1. Register User A
    reg_a = client.post(
        "/api/v1/auth/register",
        json={
            "username": f"alice_{suffix}",
            "displayName": "Alice",
            "email": f"alice_{suffix}@loqui.app",
            "password": "securepassword123",
        },
    )
    assert reg_a.status_code == 200
    token_a = reg_a.json()["accessToken"]
    headers_a = {"Authorization": f"Bearer {token_a}"}

    # 2. Register User B
    reg_b = client.post(
        "/api/v1/auth/register",
        json={
            "username": f"bob_{suffix}",
            "displayName": "Bob",
            "email": f"bob_{suffix}@loqui.app",
            "password": "securepassword123",
        },
    )
    assert reg_b.status_code == 200
    token_b = reg_b.json()["accessToken"]
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # 3. Create Server & Real Invite, Bob cannot access channel before joining (anti-IDOR)
    srv = client.post("/api/v1/servers", json={"name": "Equipe Produto"}, headers=headers_a)
    assert srv.status_code == 201
    srv_id = srv.json()["id"]
    ch_id = srv.json()["channels"][0]["id"]

    idor_read = client.get(f"/api/v1/channels/{ch_id}/messages", headers=headers_b)
    assert idor_read.status_code == 403
    idor_write = client.post(
        f"/api/v1/channels/{ch_id}/messages", json={"content": "invasão"}, headers=headers_b
    )
    assert idor_write.status_code == 403

    inv = client.post(f"/api/v1/servers/{srv_id}/invites", headers=headers_a)
    assert inv.status_code == 201
    code = inv.json()["code"]

    joined = client.post(f"/api/v1/invites/{code}/join", headers=headers_b)
    assert joined.status_code == 200
    assert len(joined.json()["members"]) == 2

    # 4. Upload real PNG & block spoofed PNG
    fake_png = client.post(
        "/api/v1/uploads",
        files={"file": ("evil.png", io.BytesIO(b"<script>alert(1)</script>"), "image/png")},
        headers=headers_a,
    )
    assert fake_png.status_code == 400

    real_png = client.post(
        "/api/v1/uploads",
        files={"file": ("ok.png", io.BytesIO(b"\x89PNG\r\n\x1a\n" + b"\x00" * 24), "image/png")},
        headers=headers_a,
    )
    assert real_png.status_code == 200
    img_url = real_png.json()["url"]

    # 5. Send, edit, and list messages
    msg = client.post(
        f"/api/v1/channels/{ch_id}/messages",
        json={"content": "Olá equipe!", "imageUrl": img_url},
        headers=headers_a,
    )
    assert msg.status_code == 201
    msg_id = msg.json()["id"]

    # Bob cannot edit Alice's message
    forbidden_edit = client.patch(
        f"/api/v1/messages/{msg_id}", json={"content": "hack"}, headers=headers_b
    )
    assert forbidden_edit.status_code == 403

    edited = client.patch(
        f"/api/v1/messages/{msg_id}", json={"content": "Olá equipe atualizada!"}, headers=headers_a
    )
    assert edited.status_code == 200
    assert edited.json()["edited"] is True

    # 6. Community Topic + Reply + Upvote
    topic = client.post(
        "/api/v1/community/topics",
        json={"title": "Ideia de temas", "content": "Mais temas escuros", "tag": "Design"},
        headers=headers_a,
    )
    assert topic.status_code == 201
    topic_id = topic.json()["id"]

    reply = client.post(
        f"/api/v1/community/topics/{topic_id}/replies",
        json={"content": "Apoio muito!"},
        headers=headers_b,
    )
    assert reply.status_code == 201
    assert len(reply.json()["replies"]) == 1
