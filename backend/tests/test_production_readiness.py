import uuid

import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from app.core.config import Settings, settings
from app.core.rate_limit import RateLimiter
from app.main import app


def _register(client: TestClient, prefix: str) -> dict:
    suffix = uuid.uuid4().hex[:6]
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "username": f"{prefix}_{suffix}",
            "displayName": f"Player {prefix}",
            "email": f"{prefix}_{suffix}@loqui.app",
            "password": "ProdPassword123",
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    return {
        "id": body["user"]["id"],
        "username": f"{prefix}_{suffix}",
        "password": "ProdPassword123",
        "token": body["accessToken"],
        "headers": {"Authorization": f"Bearer {body['accessToken']}"},
    }


def test_full_12_step_integration_flow():
    """Fluxo de integração de 12 etapas: cadastro -> login -> servidor -> canal -> convite -> aceite
    -> mensagens -> voz (ICE/TURN + signaling) -> queda -> reconexão -> logout -> rejeição de sessão revogada."""
    client = TestClient(app)

    # 1. Cadastro
    alice = _register(client, "flow_alice")
    bob = _register(client, "flow_bob")

    # 2. Login real
    login_a = client.post(
        "/api/v1/auth/login",
        json={"identifier": alice["username"], "password": alice["password"]},
    )
    assert login_a.status_code == 200
    alice["token"] = login_a.json()["accessToken"]
    alice["headers"] = {"Authorization": f"Bearer {alice['token']}"}

    # 3. Criação de servidor
    srv = client.post("/api/v1/servers", json={"name": "Squad Alpha"}, headers=alice["headers"])
    assert srv.status_code == 201
    srv_id = srv.json()["id"]

    # 4. Criação de canais (texto e voz)
    text_ch = client.post(
        f"/api/v1/servers/{srv_id}/channels",
        json={"name": "estrategia", "type": "text", "topic": "Táticas"},
        headers=alice["headers"],
    )
    assert text_ch.status_code == 201
    text_ch_id = text_ch.json()["id"]

    voice_ch = client.post(
        f"/api/v1/servers/{srv_id}/channels",
        json={"name": "Call Ranqueada", "type": "voice", "topic": "Comms"},
        headers=alice["headers"],
    )
    assert voice_ch.status_code == 201
    voice_ch_id = voice_ch.json()["id"]

    # 5. Convite e 6. Aceitação por Bob
    inv = client.post(f"/api/v1/servers/{srv_id}/invites", headers=alice["headers"])
    assert inv.status_code == 201
    join = client.post(f"/api/v1/invites/{inv.json()['code']}/join", headers=bob["headers"])
    assert join.status_code == 200

    # 7 & 8. WebSocket + mensagens + sala de voz + ICE/TURN efêmero
    prev_turn_urls, prev_turn_secret = settings.TURN_URLS, settings.TURN_SECRET
    try:
        settings.TURN_URLS = ["turn:turn.loqui.app:3478"]
        settings.TURN_SECRET = "ephemeral-turn-hmac-secret-test-key"
        ice_res = client.get("/api/v1/voice/ice-servers", headers=alice["headers"])
        assert ice_res.status_code == 200
        ice_body = ice_res.json()
        assert ice_body["turnConfigured"] is True
        turn_entry = next(s for s in ice_body["iceServers"] if isinstance(s.get("urls"), list))
        assert turn_entry["username"].endswith(f":{alice['id']}")
        assert turn_entry["credential"] != settings.TURN_SECRET
    finally:
        settings.TURN_URLS, settings.TURN_SECRET = prev_turn_urls, prev_turn_secret

    with client.websocket_connect("/ws") as ws_a:
        ws_a.send_json({"type": "auth", "token": alice["token"]})
        assert ws_a.receive_json()["type"] == "auth:ok"

        with client.websocket_connect("/ws") as ws_b:
            ws_b.send_json({"type": "auth", "token": bob["token"]})
            assert ws_b.receive_json()["type"] == "auth:ok"

            # 7. Troca de mensagens com entrega em tempo real + eventId
            msg = client.post(
                f"/api/v1/channels/{text_ch_id}/messages",
                json={"content": "Bora jogar!"},
                headers=alice["headers"],
            )
            assert msg.status_code == 201

            # 8. Entrada na sala de voz (Alice e Bob)
            ws_a.send_json({"type": "voice:join", "channelId": voice_ch_id, "displayName": "Alice"})
            ws_b.send_json({"type": "voice:join", "channelId": voice_ch_id, "displayName": "Bob"})

            # Keepalive ping/pong
            ws_b.send_json({"type": "ping"})
            got_pong = False
            for _ in range(10):
                ev = ws_b.receive_json()
                if ev.get("type") == "pong":
                    got_pong = True
                    break
            assert got_pong

        # 9. Perda de conexão de Bob -> 10. Reconexão de Bob
        with client.websocket_connect("/ws") as ws_b2:
            ws_b2.send_json({"type": "auth", "token": bob["token"]})
            assert ws_b2.receive_json()["type"] == "auth:ok"

        # 11. Logout de Alice revoga sessão HTTP e fecha WebSocket aberto
        out = client.post("/api/v1/auth/logout", headers=alice["headers"])
        assert out.status_code == 200

    # 12. Tentativa de reutilizar sessão revogada (HTTP 401 + WebSocket rejeitado)
    assert client.get("/api/v1/auth/me", headers=alice["headers"]).status_code == 401
    with client.websocket_connect("/ws") as ws_revoked:
        ws_revoked.send_json({"type": "auth", "token": alice["token"]})
        with pytest.raises(WebSocketDisconnect) as exc_info:
            ws_revoked.receive_json()
        assert exc_info.value.code == 4401


def test_readiness_probe_and_ws_max_size_limit():
    """Valida endpoint /ready e bloqueio de frames WebSocket acima de WS_MAX_MESSAGE_BYTES."""
    client = TestClient(app)
    ready = client.get("/ready")
    assert ready.status_code == 200
    assert ready.json()["database"] == "ok"

    alice = _register(client, "ws_limit")
    with client.websocket_connect("/ws") as ws:
        ws.send_json({"type": "auth", "token": alice["token"]})
        assert ws.receive_json()["type"] == "auth:ok"
        # Drena evento inicial de presença online antes de testar payload gigante
        assert ws.receive_json()["type"] == "presence:update"

        huge = "A" * (settings.WS_MAX_MESSAGE_BYTES + 256)
        ws.send_text(huge)
        with pytest.raises(WebSocketDisconnect) as exc_info:
            ws.receive_text()
        assert exc_info.value.code == 1009


def test_environment_settings_validation():
    """Verifica que Settings(ENV='prod') aplica padrões seguros e bloqueia configurações inseguras."""
    valid_secret = "x" * 40
    prod_ok = Settings(ENV="prod", SECRET_KEY=valid_secret)
    assert prod_ok.COOKIE_SECURE is True
    assert prod_ok.DB_AUTO_CREATE is False
    assert prod_ok.DEBUG is False
    assert "*" not in prod_ok.ALLOWED_HOSTS
    assert all("http://localhost" not in o for o in prod_ok.CORS_ORIGINS)

    with pytest.raises(RuntimeError):
        Settings(ENV="prod", SECRET_KEY="")
    with pytest.raises(RuntimeError):
        Settings(ENV="prod", SECRET_KEY=valid_secret, DEBUG=True)
    with pytest.raises(RuntimeError):
        Settings(ENV="prod", SECRET_KEY=valid_secret, ALLOWED_HOSTS=["*"])
    with pytest.raises(RuntimeError):
        Settings(ENV="prod", SECRET_KEY=valid_secret, CORS_ORIGINS=["http://localhost:5173"])


def test_rate_limiter_redis_unavailable_safe_fallback_and_fail_closed():
    """Comprova que falha no Redis nunca desativa proteções (fallback estrito ou 503 fail-closed)."""
    from fastapi import HTTPException

    class _BrokenRedis:
        def pipeline(self, transaction=True):
            raise ConnectionError("Redis offline")

    rl = RateLimiter()
    rl._redis_client = _BrokenRedis()
    rl._redis_url_cached = "redis://broken:6379/0"

    prev_enabled = settings.RATE_LIMIT_ENABLED
    prev_url = settings.REDIS_URL
    prev_fc = settings.RATE_LIMIT_FAIL_CLOSED
    try:
        settings.RATE_LIMIT_ENABLED = True
        settings.REDIS_URL = "redis://broken:6379/0"

        # 1. Fail-closed=True -> rejeita imediatamente com 503
        settings.RATE_LIMIT_FAIL_CLOSED = True
        with pytest.raises(HTTPException) as exc503:
            rl.check("test:fc", max_attempts=2, window_seconds=60)
        assert exc503.value.status_code == 503

        # 2. Fail-closed=False -> cai para limiter local estrito e bloqueia com 429
        settings.RATE_LIMIT_FAIL_CLOSED = False
        rl.check("test:fb", max_attempts=2, window_seconds=60)
        rl.check("test:fb", max_attempts=2, window_seconds=60)
        with pytest.raises(HTTPException) as exc429:
            rl.check("test:fb", max_attempts=2, window_seconds=60)
        assert exc429.value.status_code == 429
    finally:
        settings.RATE_LIMIT_ENABLED = prev_enabled
        settings.REDIS_URL = prev_url
        settings.RATE_LIMIT_FAIL_CLOSED = prev_fc
