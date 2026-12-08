"""Suíte completa de testes do Sistema de Mensagens Diretas (DM) do Loqui."""

import io
from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app


def _register_user(client: TestClient, prefix: str) -> dict:
    suffix = uuid4().hex[:8]
    username = f"{prefix}_{suffix}"
    res = client.post(
        "/api/v1/auth/register",
        json={
            "username": username,
            "displayName": f"{prefix.capitalize()} {suffix}",
            "email": f"{username}@example.com",
            "password": "Password123!",
        },
    )
    assert res.status_code == 200, res.text
    data = res.json()
    return {
        "user": data["user"],
        "token": data["accessToken"],
        "headers": {"Authorization": f"Bearer {data['accessToken']}"},
    }


def test_dm_conversation_creation_deduplication_and_search():
    client = TestClient(app)
    alice = _register_user(client, "alice")
    bob = _register_user(client, "bob")

    # Cria conversa Alice -> Bob
    c1 = client.post("/api/v1/dm/conversations", json={"targetUserId": bob["user"]["id"]}, headers=alice["headers"])
    assert c1.status_code == 201
    conv_id = c1.json()["id"]

    # Tentar criar novamente (inclusive pelo lado reverso Bob -> Alice) retorna a MESMA conversa sem duplicar
    c2 = client.post("/api/v1/dm/conversations", json={"username": alice["user"]["username"]}, headers=bob["headers"])
    assert c2.status_code == 201
    assert c2.json()["id"] == conv_id

    # Busca por username
    found = client.get(f"/api/v1/dm/conversations?q={bob['user']['username']}", headers=alice["headers"])
    assert found.status_code == 200
    assert len(found.json()) == 1
    assert found.json()[0]["id"] == conv_id


def test_dm_messages_reply_edit_delete_reactions_pagination_and_read_receipts():
    client = TestClient(app)
    alice = _register_user(client, "alice")
    bob = _register_user(client, "bob")

    conv = client.post(
        "/api/v1/dm/conversations", json={"targetUserId": bob["user"]["id"]}, headers=alice["headers"]
    ).json()
    conv_id = conv["id"]

    # Envia 3 mensagens (incluindo reply)
    m1 = client.post(
        f"/api/v1/dm/conversations/{conv_id}/messages",
        json={"content": "Primeira mensagem"},
        headers=alice["headers"],
    )
    assert m1.status_code == 201
    m1_id = m1.json()["id"]

    m2 = client.post(
        f"/api/v1/dm/conversations/{conv_id}/messages",
        json={"content": "Respondendo a primeira", "replyToId": m1_id},
        headers=bob["headers"],
    )
    assert m2.status_code == 201
    assert m2.json()["replyTo"]["id"] == m1_id
    m2_id = m2.json()["id"]

    m3 = client.post(
        f"/api/v1/dm/conversations/{conv_id}/messages",
        json={"content": "Terceira mensagem"},
        headers=alice["headers"],
    )
    assert m3.status_code == 201

    # Paginação por cursor (limit=2)
    page1 = client.get(f"/api/v1/dm/conversations/{conv_id}/messages?limit=2", headers=bob["headers"]).json()
    assert len(page1["messages"]) == 2
    assert page1["hasMore"] is True
    assert page1["nextCursor"] is not None

    page2 = client.get(
        f"/api/v1/dm/conversations/{conv_id}/messages?limit=2&before={page1['nextCursor']}",
        headers=bob["headers"],
    ).json()
    assert len(page2["messages"]) == 1
    assert page2["messages"][0]["id"] == m1_id

    # Edição da própria mensagem funciona; editar mensagem do outro retorna 403
    assert (
        client.patch(
            f"/api/v1/dm/messages/{m1_id}", json={"content": "Editada por Alice"}, headers=alice["headers"]
        ).json()["edited"]
        is True
    )
    assert (
        client.patch(
            f"/api/v1/dm/messages/{m1_id}", json={"content": "Tentativa Bob"}, headers=bob["headers"]
        ).status_code
        == 403
    )

    # Reação toggle
    react_add = client.post(
        f"/api/v1/dm/messages/{m2_id}/reactions", json={"emoji": "🔥"}, headers=alice["headers"]
    ).json()
    assert react_add["reactions"][0]["emoji"] == "🔥"
    assert react_add["reactions"][0]["count"] == 1
    react_rem = client.post(
        f"/api/v1/dm/messages/{m2_id}/reactions", json={"emoji": "🔥"}, headers=alice["headers"]
    ).json()
    assert react_rem["reactions"] == []

    # Marcar como lida zera unreadCount e marca receiptStatus = read
    read_res = client.post(
        f"/api/v1/dm/conversations/{conv_id}/read", json={"lastMessageId": m3.json()["id"]}, headers=bob["headers"]
    )
    assert read_res.status_code == 200
    assert read_res.json()["markedCount"] >= 1

    bob_convs = client.get("/api/v1/dm/conversations", headers=bob["headers"]).json()
    assert bob_convs[0]["unreadCount"] == 0

    alice_msgs = client.get(f"/api/v1/dm/conversations/{conv_id}/messages", headers=alice["headers"]).json()["messages"]
    m3_loaded = next(m for m in alice_msgs if m["id"] == m3.json()["id"])
    assert m3_loaded["receiptStatus"] == "read"

    # Excluir própria mensagem (soft delete); outro usuário recebe 403
    assert client.delete(f"/api/v1/dm/messages/{m1_id}", headers=bob["headers"]).status_code == 403
    assert client.delete(f"/api/v1/dm/messages/{m1_id}", headers=alice["headers"]).status_code == 200


def test_dm_archive_mute_local_hide_and_idor_protection():
    client = TestClient(app)
    alice = _register_user(client, "alice")
    bob = _register_user(client, "bob")
    charlie = _register_user(client, "charlie")

    conv_id = client.post(
        "/api/v1/dm/conversations", json={"targetUserId": bob["user"]["id"]}, headers=alice["headers"]
    ).json()["id"]

    client.post(
        f"/api/v1/dm/conversations/{conv_id}/messages",
        json={"content": "Segredo entre Alice e Bob"},
        headers=alice["headers"],
    )

    # Anti-IDOR: Charlie não pode listar mensagens, enviar, marcar lida ou alterar settings
    assert client.get(f"/api/v1/dm/conversations/{conv_id}/messages", headers=charlie["headers"]).status_code == 403
    assert (
        client.post(
            f"/api/v1/dm/conversations/{conv_id}/messages", json={"content": "Intruso"}, headers=charlie["headers"]
        ).status_code
        == 403
    )
    assert client.post(f"/api/v1/dm/conversations/{conv_id}/read", headers=charlie["headers"]).status_code == 403

    # Arquivar e silenciar
    patched = client.patch(
        f"/api/v1/dm/conversations/{conv_id}/settings",
        json={"archived": True, "muted": True},
        headers=alice["headers"],
    ).json()
    assert patched["archived"] is True and patched["muted"] is True
    assert client.get("/api/v1/dm/conversations?archived=false", headers=alice["headers"]).json() == []
    assert len(client.get("/api/v1/dm/conversations?archived=true", headers=alice["headers"]).json()) == 1

    # Excluir conversa localmente (Alice oculta da própria lista, mas Bob mantém histórico intacto)
    assert client.delete(f"/api/v1/dm/conversations/{conv_id}", headers=alice["headers"]).status_code == 200
    assert client.get("/api/v1/dm/conversations", headers=alice["headers"]).json() == []
    bob_msgs = client.get(f"/api/v1/dm/conversations/{conv_id}/messages", headers=bob["headers"]).json()["messages"]
    assert len(bob_msgs) == 1
    assert bob_msgs[0]["content"] == "Segredo entre Alice e Bob"


def test_dm_blocks_privacy_reports_and_attachments_authorization():
    client = TestClient(app)
    alice = _register_user(client, "alice")
    bob = _register_user(client, "bob")
    charlie = _register_user(client, "charlie")

    conv_id = client.post(
        "/api/v1/dm/conversations", json={"targetUserId": bob["user"]["id"]}, headers=alice["headers"]
    ).json()["id"]

    # Upload válido de anexo PDF + envio na DM
    pdf_bytes = b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF"
    up = client.post(
        "/api/v1/dm/attachments",
        files={"file": ("relatorio.pdf", io.BytesIO(pdf_bytes), "application/pdf")},
        headers=alice["headers"],
    )
    assert up.status_code == 201, up.text
    att = up.json()
    assert att["kind"] == "document"

    # Rejeita extensão proibida (.exe)
    bad_up = client.post(
        "/api/v1/dm/attachments",
        files={"file": ("malware.exe", io.BytesIO(b"MZ123456"), "application/octet-stream")},
        headers=alice["headers"],
    )
    assert bad_up.status_code == 400

    msg = client.post(
        f"/api/v1/dm/conversations/{conv_id}/messages",
        json={"content": "Segue o PDF", "attachmentIds": [att["id"]]},
        headers=alice["headers"],
    )
    assert msg.status_code == 201
    assert len(msg.json()["attachments"]) == 1

    # Download autorizado para Alice e Bob; bloqueado (403) para Charlie
    assert client.get(att["url"], headers=alice["headers"]).status_code == 200
    assert client.get(att["url"], headers=bob["headers"]).status_code == 200
    assert client.get(att["url"], headers=charlie["headers"]).status_code == 403

    # Bloqueio impede envio de mensagens; desbloqueio restaura
    assert client.post(f"/api/v1/dm/blocks/{bob['user']['id']}", headers=alice["headers"]).status_code == 201
    assert (
        client.post(
            f"/api/v1/dm/conversations/{conv_id}/messages", json={"content": "Oi"}, headers=bob["headers"]
        ).status_code
        == 403
    )
    assert client.delete(f"/api/v1/dm/blocks/{bob['user']['id']}", headers=alice["headers"]).status_code == 200
    assert (
        client.post(
            f"/api/v1/dm/conversations/{conv_id}/messages", json={"content": "Voltou!"}, headers=bob["headers"]
        ).status_code
        == 201
    )

    # Denúncia
    rep = client.post(
        "/api/v1/dm/reports",
        json={"reportedUserId": bob["user"]["id"], "conversationId": conv_id, "reason": "Spam repetitivo no chat"},
        headers=alice["headers"],
    )
    assert rep.status_code == 201

    # Privacidade: Charlie bloqueia DMs de desconhecidos (friends_only)
    priv = client.patch(
        "/api/v1/dm/privacy",
        json={"allowDmsFrom": "friends_only", "readReceiptsEnabled": False},
        headers=charlie["headers"],
    )
    assert priv.status_code == 200
    assert (
        client.post(
            "/api/v1/dm/conversations", json={"targetUserId": charlie["user"]["id"]}, headers=alice["headers"]
        ).status_code
        == 403
    )


def test_dm_realtime_websocket_delivery_typing_and_read_receipt():
    from app.realtime import hub

    client = TestClient(app)
    alice = _register_user(client, "alice")
    bob = _register_user(client, "bob")

    conv_id = client.post(
        "/api/v1/dm/conversations", json={"targetUserId": bob["user"]["id"]}, headers=alice["headers"]
    ).json()["id"]

    # Captura eventos enviados em tempo real pelo hub para Bob (sem deadlock entre 2 portais do TestClient)
    bob_received: list[dict] = []

    class _RecordingSocket:
        async def send_json(self, payload: dict) -> None:
            bob_received.append(payload)

        async def close(self, code: int = 1000, reason: str = "") -> None:
            pass

    rec_bob = _RecordingSocket()
    hub.user_sockets.setdefault(bob["user"]["id"], set()).add(rec_bob)  # type: ignore[arg-type]
    try:
        # 1. Autenticação WebSocket + dm:typing em tempo real para Bob
        with client.websocket_connect("/ws") as ws_alice:
            ws_alice.send_json({"type": "auth", "token": alice["token"]})
            assert ws_alice.receive_json()["type"] == "auth:ok"
            ws_alice.send_json(
                {"type": "dm:typing", "conversationId": conv_id, "displayName": "Alice", "isTyping": True}
            )
            ws_alice.send_json({"type": "ping"})
            for _ in range(4):
                if ws_alice.receive_json().get("type") == "pong":
                    break

        assert any(
            ev.get("type") == "dm:typing" and ev.get("conversationId") == conv_id and ev.get("isTyping") is True
            for ev in bob_received
        )

        # 2. Envio de mensagem entrega dm:message-created em tempo real para Bob
        sent = client.post(
            f"/api/v1/dm/conversations/{conv_id}/messages",
            json={"content": "Mensagem instantânea"},
            headers=alice["headers"],
        )
        assert sent.status_code == 201
        msg_id = sent.json()["id"]
        assert any(
            ev.get("type") == "dm:message-created" and ev.get("message", {}).get("id") == msg_id
            for ev in bob_received
        )

        # 3. Reconexão limpa de WebSocket + recibo de leitura persistido sem duplicidade
        with client.websocket_connect("/ws") as ws_bob_reconnected:
            ws_bob_reconnected.send_json({"type": "auth", "token": bob["token"]})
            assert ws_bob_reconnected.receive_json()["type"] == "auth:ok"

        read_res = client.post(
            f"/api/v1/dm/conversations/{conv_id}/read",
            json={"lastMessageId": msg_id},
            headers=bob["headers"],
        )
        assert read_res.status_code == 200
        assert read_res.json()["markedCount"] >= 1

        hist = client.get(f"/api/v1/dm/conversations/{conv_id}/messages", headers=alice["headers"]).json()["messages"]
        matching = [m for m in hist if m["id"] == msg_id]
        assert len(matching) == 1
        assert matching[0]["receiptStatus"] == "read"
    finally:
        hub.user_sockets.get(bob["user"]["id"], set()).discard(rec_bob)  # type: ignore[arg-type]


def test_dm_two_independent_accounts_idempotency_persistence_and_relogin():
    """Cenário obrigatório: duas contas independentes, envio/resposta, idempotência, re-login e verificação direta no banco."""
    from app.core.database import SessionLocal
    from app.models import ConversationParticipantModel, DirectMessageModel

    client_a = TestClient(app)
    client_b = TestClient(app)

    alice = _register_user(client_a, "usera")
    bob = _register_user(client_b, "userb")

    # 1. Usuário A abre conversa com B e envia "Teste de comunicação Loqui 001" com chave de idempotência
    conv_a = client_a.post(
        "/api/v1/dm/conversations",
        json={"targetUserId": bob["user"]["id"]},
        headers=alice["headers"],
    )
    assert conv_a.status_code == 201
    conv_id = conv_a.json()["id"]

    idem_key = f"idem_{uuid4().hex[:12]}"
    m1 = client_a.post(
        f"/api/v1/dm/conversations/{conv_id}/messages",
        json={"content": "Teste de comunicação Loqui 001", "clientMessageId": idem_key},
        headers=alice["headers"],
    )
    assert m1.status_code == 201
    m1_id = m1.json()["id"]

    # Retry com a mesma chave de idempotência NÃO duplica no banco
    m1_retry = client_a.post(
        f"/api/v1/dm/conversations/{conv_id}/messages",
        json={"content": "Teste de comunicação Loqui 001", "clientMessageId": idem_key},
        headers=alice["headers"],
    )
    assert m1_retry.status_code == 201
    assert m1_retry.json()["id"] == m1_id

    # 2. Usuário B (cliente independente) vê a conversa e responde A
    b_convs = client_b.get("/api/v1/dm/conversations", headers=bob["headers"]).json()
    assert any(c["id"] == conv_id and c["unreadCount"] == 1 for c in b_convs)

    m2 = client_b.post(
        f"/api/v1/dm/conversations/{conv_id}/messages",
        json={"content": "Recebido em tempo real, Usuário A!"},
        headers=bob["headers"],
    )
    assert m2.status_code == 201
    m2_id = m2.json()["id"]

    # 3. A e B fecham sessão e entram novamente em clientes novos -> recuperam o MESMO histórico persistido
    fresh_a = TestClient(app)
    login_a = fresh_a.post(
        "/api/v1/auth/login",
        json={"identifier": alice["user"]["username"], "password": "Password123!"},
    ).json()
    hist_a = fresh_a.get(
        f"/api/v1/dm/conversations/{conv_id}/messages",
        headers={"Authorization": f"Bearer {login_a['accessToken']}"},
    ).json()["messages"]

    fresh_b = TestClient(app)
    login_b = fresh_b.post(
        "/api/v1/auth/login",
        json={"identifier": bob["user"]["username"], "password": "Password123!"},
    ).json()
    hist_b = fresh_b.get(
        f"/api/v1/dm/conversations/{conv_id}/messages",
        headers={"Authorization": f"Bearer {login_b['accessToken']}"},
    ).json()["messages"]

    assert [m["id"] for m in hist_a] == [m1_id, m2_id]
    assert [m["id"] for m in hist_b] == [m1_id, m2_id]
    assert hist_a[0]["content"] == "Teste de comunicação Loqui 001"
    assert hist_b[1]["content"] == "Recebido em tempo real, Usuário A!"

    # 4. Verificação direta no banco de dados (integridade, participantes, sender_id e ausência de duplicata)
    db = SessionLocal()
    try:
        participants = (
            db.query(ConversationParticipantModel.user_id)
            .filter(ConversationParticipantModel.conversation_id == conv_id)
            .all()
        )
        assert {p[0] for p in participants} == {alice["user"]["id"], bob["user"]["id"]}

        db_msgs = (
            db.query(DirectMessageModel)
            .filter(DirectMessageModel.conversation_id == conv_id)
            .order_by(DirectMessageModel.created_at.asc())
            .all()
        )
        assert len(db_msgs) == 2
        assert db_msgs[0].sender_id == alice["user"]["id"]
        assert db_msgs[0].client_message_id == idem_key
        assert db_msgs[1].sender_id == bob["user"]["id"]
    finally:
        db.close()


def test_dm_cors_preflight_allows_idempotency_key():
    """Garante que o preflight CORS aceita o header Idempotency-Key usado pelo frontend."""
    from app.core.config import settings

    origin = settings.CORS_ORIGINS[0]
    test_client = TestClient(app)
    res = test_client.options(
        "/api/v1/dm/conversations/test-conv/messages",
        headers={
            "Origin": origin,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "authorization,content-type,idempotency-key",
        },
    )
    assert res.status_code == 200
    allowed = (res.headers.get("access-control-allow-headers") or "").lower()
    assert "idempotency-key" in allowed


def test_dm_admin_reports_moderation_queue_authorization():
    """Garante que apenas founder/admin acessam e resolvem denúncias de usuários."""
    from app.core.database import SessionLocal
    from app.models import UserModel

    test_client = TestClient(app)
    reporter = _register_user(test_client, "modrep")
    target = _register_user(test_client, "modtgt")
    admin_user = _register_user(test_client, "modadm")

    # Usuário comum registra denúncia
    r_create = test_client.post(
        "/api/v1/dm/reports",
        json={"reportedUserId": target["user"]["id"], "reason": "Spam recorrente nas mensagens diretas."},
        headers=reporter["headers"],
    )
    assert r_create.status_code == 201
    report_id = r_create.json()["reportId"]

    # Usuário comum NÃO pode listar nem resolver denúncias
    assert test_client.get("/api/v1/dm/admin/reports", headers=reporter["headers"]).status_code == 403
    assert test_client.delete(f"/api/v1/dm/admin/reports/{report_id}", headers=reporter["headers"]).status_code == 403

    # Promove admin_user para admin no banco de teste
    db = SessionLocal()
    try:
        db_admin = db.query(UserModel).filter(UserModel.id == admin_user["user"]["id"]).first()
        assert db_admin is not None
        db_admin.role = "admin"
        db.commit()
    finally:
        db.close()

    r_list = test_client.get("/api/v1/dm/admin/reports", headers=admin_user["headers"])
    assert r_list.status_code == 200
    items = r_list.json()
    assert any(item["id"] == report_id and item["reportedUser"]["id"] == target["user"]["id"] for item in items)

    r_resolve = test_client.delete(f"/api/v1/dm/admin/reports/{report_id}", headers=admin_user["headers"])
    assert r_resolve.status_code == 200
    assert r_resolve.json()["resolved"] is True

    r_after = test_client.get("/api/v1/dm/admin/reports", headers=admin_user["headers"])
    assert not any(item["id"] == report_id for item in r_after.json())
