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

    # 7. Security regressions: security headers, DM IDOR, imageUrl/avatarUrl validation, weak password, WS auth
    assert srv.headers.get("x-content-type-options") == "nosniff"
    assert srv.headers.get("x-frame-options") == "DENY"

    # Legacy 2-part DM IDOR must be rejected
    legacy_dm = client.get("/api/v1/channels/dm_otheruser/messages", headers=headers_b)
    assert legacy_dm.status_code == 403

    # External tracking pixel / javascript URL in message imageUrl & profile avatarUrl must be rejected
    bad_img = client.post(
        f"/api/v1/channels/{ch_id}/messages",
        json={"content": "hi", "imageUrl": "https://tracker.evil.com/pixel.png"},
        headers=headers_a,
    )
    assert bad_img.status_code == 422

    bad_avatar = client.patch(
        "/api/v1/auth/profile",
        json={"avatarUrl": "javascript:alert(1)"},
        headers=headers_a,
    )
    assert bad_avatar.status_code == 422

    # Weak password (no digits) must be rejected
    weak_reg = client.post(
        "/api/v1/auth/register",
        json={
            "username": f"weak_{suffix}",
            "displayName": "Weak",
            "email": f"weak_{suffix}@loqui.app",
            "password": "onlyletters",
        },
    )
    assert weak_reg.status_code == 422

    # WebSocket authenticates via first JSON frame (no token in URL)
    with client.websocket_connect("/ws") as ws:
        ws.send_json({"type": "auth", "token": token_a})
        auth_ack = ws.receive_json()
        assert auth_ack["type"] == "auth:ok"

    # CSS injection in bannerColor & invalid status must be rejected
    bad_banner = client.patch(
        "/api/v1/auth/profile",
        json={"bannerColor": "red; background-image: url(https://evil.com)"},
        headers=headers_a,
    )
    assert bad_banner.status_code == 422

    bad_status = client.patch(
        "/api/v1/auth/profile",
        json={"status": "hacked"},
        headers=headers_a,
    )
    assert bad_status.status_code == 422

    # Regular member (Bob) cannot create channels in Alice's server (RBAC)
    member_ch = client.post(
        f"/api/v1/servers/{srv_id}/channels",
        json={"name": "canal-nao-autorizado", "type": "text"},
        headers=headers_b,
    )
    assert member_ch.status_code == 403

    # 8. AppSec audit fixes: unauthenticated upload blocked (401), email format (422), pagination,
    # proxy IP anti-spoofing, and server-side logout session revocation
    unauth_client = TestClient(app)
    anon_upload = unauth_client.get(img_url)
    assert anon_upload.status_code == 401
    auth_upload = unauth_client.get(img_url, headers=headers_a)
    assert auth_upload.status_code == 200

    bad_email = client.post(
        "/api/v1/auth/register",
        json={
            "username": f"bademail_{suffix}",
            "displayName": "Bad Email",
            "email": "nao-e-um-email",
            "password": "ValidPassword123",
        },
    )
    assert bad_email.status_code == 422

    # Pagination limit enforced on community topics
    bad_limit = client.get("/api/v1/community/topics?limit=500")
    assert bad_limit.status_code == 422
    ok_page = client.get("/api/v1/community/topics?skip=0&limit=1")
    assert ok_page.status_code == 200
    assert len(ok_page.json()) <= 1

    # Proxy anti-spoofing unit check
    from types import SimpleNamespace

    from app.main import get_client_ip

    untrusted_req = SimpleNamespace(
        client=SimpleNamespace(host="203.0.113.10"),
        headers={"x-forwarded-for": "1.2.3.4", "cf-connecting-ip": "9.9.9.9"},
    )
    assert get_client_ip(untrusted_req) == "203.0.113.10"

    trusted_req = SimpleNamespace(
        client=SimpleNamespace(host="127.0.0.1"),
        headers={"x-forwarded-for": "1.2.3.4, 198.51.100.77, 10.0.0.5"},
    )
    assert get_client_ip(trusted_req) == "198.51.100.77"

    # Server-side logout revokes existing JWT immediately (token_version++)
    logout_resp = unauth_client.post("/api/v1/auth/logout", headers=headers_a)
    assert logout_resp.status_code == 200
    revoked_me = unauth_client.get("/api/v1/auth/me", headers=headers_a)
    assert revoked_me.status_code == 401


def test_public_profile_avatar_and_server_channel_settings():
    suffix = uuid.uuid4().hex[:6]
    a_client = TestClient(app)
    b_client = TestClient(app)

    ra = a_client.post(
        "/api/v1/auth/register",
        json={
            "username": f"own_{suffix}",
            "displayName": "Owner User",
            "email": f"own_{suffix}@loqui.app",
            "password": "Password123!",
        },
    )
    rb = b_client.post(
        "/api/v1/auth/register",
        json={
            "username": f"mem_{suffix}",
            "displayName": "Member User",
            "email": f"mem_{suffix}@loqui.app",
            "password": "Password123!",
        },
    )
    assert ra.status_code == 200 and rb.status_code == 200
    ha = {"Authorization": f"Bearer {ra.json()['accessToken']}"}
    hb = {"Authorization": f"Bearer {rb.json()['accessToken']}"}
    uid_a = ra.json()["user"]["id"]
    uid_b = rb.json()["user"]["id"]

    # 1. Upload avatar PNG e salvar no perfil (aceita URL absoluta ou relativa do upload oficial)
    png_bytes = (
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
        b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01"
        b"\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
    )
    up = a_client.post("/api/v1/uploads", files={"file": ("avatar.png", png_bytes, "image/png")}, headers=ha)
    assert up.status_code in (200, 201)
    rel_url = up.json()["url"]

    prof_upd = a_client.patch(
        "/api/v1/auth/profile",
        json={"bio": "Bio persistida!", "customStatus": "Jogando Loqui", "avatarUrl": f"https://api.loquichat.com.br{rel_url}"},
        headers=ha,
    )
    assert prof_upd.status_code == 200
    assert prof_upd.json()["avatarUrl"] == rel_url

    # Outro usuário vê o perfil público completo e consegue baixar o avatar
    pub = b_client.get(f"/api/v1/users/{uid_a}", headers=hb)
    assert pub.status_code == 200
    assert pub.json()["bio"] == "Bio persistida!"
    assert pub.json()["customStatus"] == "Jogando Loqui"
    assert pub.json()["avatarUrl"] == rel_url
    assert b_client.get(rel_url, headers=hb).status_code == 200

    # 2. Servidor: criar, editar, promover membro, editar/excluir canal, expulsar e excluir servidor
    srv = a_client.post("/api/v1/servers", json={"name": f"Squad {suffix}"}, headers=ha)
    assert srv.status_code == 201
    srv_id = srv.json()["id"]
    ch_id = srv.json()["channels"][0]["id"]
    assert srv.json()["ownerId"] == uid_a

    # Bob entra no servidor
    assert b_client.post(f"/api/v1/servers/{srv_id}/join", headers=hb).status_code == 200

    # Bob (member) NÃO pode editar servidor nem canal
    assert b_client.patch(f"/api/v1/servers/{srv_id}", json={"name": "Hack"}, headers=hb).status_code == 403
    assert b_client.patch(f"/api/v1/channels/{ch_id}", json={"name": "hack"}, headers=hb).status_code == 403

    # Owner edita servidor e canal
    upd_srv = a_client.patch(f"/api/v1/servers/{srv_id}", json={"name": "Squad Pro", "iconInitials": "SP"}, headers=ha)
    assert upd_srv.status_code == 200
    assert upd_srv.json()["name"] == "Squad Pro"
    assert upd_srv.json()["iconInitials"] == "SP"

    upd_ch = a_client.patch(f"/api/v1/channels/{ch_id}", json={"name": "anuncios", "topic": "Avisos oficiais"}, headers=ha)
    assert upd_ch.status_code == 200
    assert upd_ch.json()["name"] == "anuncios"
    assert upd_ch.json()["topic"] == "Avisos oficiais"

    # Owner promove Bob a moderador e depois expulsa
    prom = a_client.patch(f"/api/v1/servers/{srv_id}/members/{uid_b}", json={"role": "moderator"}, headers=ha)
    assert prom.status_code == 200
    assert any(m["id"] == uid_b and m["serverRole"] == "moderator" for m in prom.json()["members"])

    kick = a_client.delete(f"/api/v1/servers/{srv_id}/members/{uid_b}", headers=ha)
    assert kick.status_code == 200
    assert not any(m["id"] == uid_b for m in kick.json()["members"])

    # Owner exclui um canal (mantendo pelo menos 1) e depois exclui o servidor
    del_ch = a_client.delete(f"/api/v1/channels/{ch_id}", headers=ha)
    assert del_ch.status_code == 200
    del_srv = a_client.delete(f"/api/v1/servers/{srv_id}", headers=ha)
    assert del_srv.status_code == 200
