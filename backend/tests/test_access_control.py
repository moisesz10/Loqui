import io
import uuid

from fastapi.testclient import TestClient

from app.main import app


def _register(client: TestClient, prefix: str) -> dict:
    suffix = uuid.uuid4().hex[:6]
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "username": f"{prefix}_{suffix}",
            "displayName": f"User {prefix}",
            "email": f"{prefix}_{suffix}@loqui.app",
            "password": "SafePassword123",
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    return {
        "id": body["user"]["id"],
        "username": f"{prefix}_{suffix}",
        "token": body["accessToken"],
        "headers": {"Authorization": f"Bearer {body['accessToken']}"},
    }


def test_cross_account_idor_channels_dms_messages_topics_and_uploads():
    """Comprova que Usuário B não acessa, modifica nem exclui registros de Usuário A mesmo conhecendo os IDs."""
    client = TestClient(app)
    alice = _register(client, "idor_alice")
    bob = _register(client, "idor_bob")
    carol = _register(client, "idor_carol")

    # 1. Servidor privado de Alice: Bob não consegue listar, ler mensagens, postar, criar canais ou gerar convites
    srv = client.post("/api/v1/servers", json={"name": "Cofre Alice"}, headers=alice["headers"]).json()
    srv_id = srv["id"]
    ch_id = srv["channels"][0]["id"]

    msg_alice = client.post(
        f"/api/v1/channels/{ch_id}/messages",
        json={"content": "Segredo de Alice"},
        headers=alice["headers"],
    ).json()
    msg_id = msg_alice["id"]

    # Bob conhece srv_id, ch_id e msg_id, mas não é membro
    bob_servers = client.get("/api/v1/servers", headers=bob["headers"]).json()
    assert all(s["id"] != srv_id for s in bob_servers)
    assert client.get(f"/api/v1/channels/{ch_id}/messages", headers=bob["headers"]).status_code == 403
    assert (
        client.post(f"/api/v1/channels/{ch_id}/messages", json={"content": "invasao"}, headers=bob["headers"]).status_code
        == 403
    )
    assert (
        client.post(
            f"/api/v1/servers/{srv_id}/channels",
            json={"name": "hack", "type": "text"},
            headers=bob["headers"],
        ).status_code
        == 403
    )
    assert client.post(f"/api/v1/servers/{srv_id}/invites", headers=bob["headers"]).status_code == 403
    assert (
        client.patch(f"/api/v1/messages/{msg_id}", json={"content": "alterado"}, headers=bob["headers"]).status_code
        == 403
    )
    assert client.delete(f"/api/v1/messages/{msg_id}", headers=bob["headers"]).status_code == 403

    # 2. DM privada entre Alice e Carol: Bob conhece o dm_id exato e é bloqueado (403)
    pair = sorted([alice["id"], carol["id"]])
    dm_id = f"dm_{pair[0]}_{pair[1]}"
    dm_msg = client.post(
        f"/api/v1/channels/{dm_id}/messages",
        json={"content": "DM confidencial Alice -> Carol"},
        headers=alice["headers"],
    )
    assert dm_msg.status_code == 201
    assert client.get(f"/api/v1/channels/{dm_id}/messages", headers=carol["headers"]).status_code == 200
    assert client.get(f"/api/v1/channels/{dm_id}/messages", headers=bob["headers"]).status_code == 403
    assert (
        client.post(
            f"/api/v1/channels/{dm_id}/messages", json={"content": "espionagem"}, headers=bob["headers"]
        ).status_code
        == 403
    )

    # 3. Upload privado de Alice: Bob conhece a URL exata mas NÃO pode baixar (403);
    #    Alice pode baixar (200), e após anexar na DM com Carol, Carol pode baixar (200) mas Bob continua bloqueado (403)!
    png_bytes = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
    up = client.post(
        "/api/v1/uploads",
        files={"file": ("privado.png", io.BytesIO(png_bytes), "image/png")},
        headers=alice["headers"],
    )
    assert up.status_code == 200
    img_url = up.json()["url"]

    assert client.get(img_url, headers=alice["headers"]).status_code == 200
    assert client.get(img_url, headers=bob["headers"]).status_code == 403

    # Anexa na DM Alice <-> Carol
    dm_img = client.post(
        f"/api/v1/channels/{dm_id}/messages",
        json={"content": "foto privada", "imageUrl": img_url},
        headers=alice["headers"],
    )
    assert dm_img.status_code == 201
    assert client.get(img_url, headers=carol["headers"]).status_code == 200
    assert client.get(img_url, headers=bob["headers"]).status_code == 403

    # 4. RBAC dentro de servidor compartilhado: mesmo após entrar por convite como 'member',
    #    Bob NÃO pode criar canais nem gerar convites nem editar/excluir mensagens de Alice
    inv = client.post(f"/api/v1/servers/{srv_id}/invites", headers=alice["headers"])
    assert inv.status_code == 201
    assert client.post(f"/api/v1/invites/{inv.json()['code']}/join", headers=bob["headers"]).status_code == 200

    assert (
        client.post(
            f"/api/v1/servers/{srv_id}/channels",
            json={"name": "nao-autorizado", "type": "text"},
            headers=bob["headers"],
        ).status_code
        == 403
    )
    assert client.post(f"/api/v1/servers/{srv_id}/invites", headers=bob["headers"]).status_code == 403
    assert (
        client.patch(f"/api/v1/messages/{msg_id}", json={"content": "hack"}, headers=bob["headers"]).status_code == 403
    )
    assert client.delete(f"/api/v1/messages/{msg_id}", headers=bob["headers"]).status_code == 403

    # 5. Comunidade: Bob conhece topic_id e reply_id de Alice, mas não pode editar nem excluir
    topic = client.post(
        "/api/v1/community/topics",
        json={"title": "Tópico da Alice", "content": "Conteúdo original", "tag": "Geral"},
        headers=alice["headers"],
    ).json()
    topic_id = topic["id"]
    reply_resp = client.post(
        f"/api/v1/community/topics/{topic_id}/replies",
        json={"content": "Resposta da Alice"},
        headers=alice["headers"],
    ).json()
    reply_id = reply_resp["replies"][0]["id"]

    assert (
        client.patch(
            f"/api/v1/community/topics/{topic_id}",
            json={"title": "Alterado", "content": "Hack"},
            headers=bob["headers"],
        ).status_code
        == 403
    )
    assert client.delete(f"/api/v1/community/topics/{topic_id}", headers=bob["headers"]).status_code == 403
    assert (
        client.delete(
            f"/api/v1/community/topics/{topic_id}/replies/{reply_id}",
            headers=bob["headers"],
        ).status_code
        == 403
    )


def test_no_excessive_data_exposure_and_unauthenticated_blocking():
    """Garante que dados sensíveis nunca vazam nas respostas e que rotas protegidas exigem autenticação."""
    anon = TestClient(app)
    alice = _register(anon, "exp_alice")
    bob = _register(anon, "exp_bob")

    # 1. Rotas protegidas sem token retornam 401
    unauth = TestClient(app)
    protected_calls = [
        ("GET", "/api/v1/auth/me"),
        ("PATCH", "/api/v1/auth/profile"),
        ("GET", "/api/v1/servers"),
        ("POST", "/api/v1/servers"),
        ("GET", "/api/v1/friends"),
        ("POST", "/api/v1/friends"),
        ("POST", "/api/v1/community/topics"),
        ("POST", "/api/v1/auth/mfa/setup"),
    ]
    for method, path in protected_calls:
        res = unauth.request(method, path, json={})
        assert res.status_code == 401, f"{method} {path} deveria retornar 401, retornou {res.status_code}"

    # 2. Proteção contra exposição excessiva de dados em tópicos e membros de servidor
    topic = anon.post(
        "/api/v1/community/topics",
        json={"title": "Teste privacidade", "content": "Verificando campos expostos"},
        headers=alice["headers"],
    ).json()

    forbidden_public_fields = {
        "email",
        "password_hash",
        "passwordHash",
        "mfa_secret",
        "mfaSecret",
        "mfaEnabled",
        "token_version",
        "failed_login_attempts",
        "locked_until",
    }
    author_obj = topic["author"]
    assert forbidden_public_fields.isdisjoint(author_obj.keys())

    # O próprio /auth/me inclui mfaEnabled (privado do dono), mas nunca password_hash/mfa_secret/email vazado
    me = anon.get("/api/v1/auth/me", headers=alice["headers"]).json()
    assert "mfaEnabled" in me
    assert {"password_hash", "mfa_secret", "token_version", "failed_login_attempts", "locked_until"}.isdisjoint(
        me.keys()
    )

    # 3. Erro de validação sanitizado (sem vazar tracebacks ou valores internos)
    bad = anon.post("/api/v1/servers", json={"name": "x"}, headers=bob["headers"])
    assert bad.status_code == 422
    body = bad.json()
    assert body["detail"] == "Parâmetros inválidos na requisição."
    assert "Traceback" not in str(body)
