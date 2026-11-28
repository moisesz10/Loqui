import ast
import uuid
from pathlib import Path

from fastapi.testclient import TestClient

from app.core.database import SessionLocal
from app.main import app
from app.models import MessageModel, ServerModel, UserModel

client = TestClient(app)

SQLI_PAYLOADS = [
    "' OR '1'='1",
    "' OR 1=1 --",
    "admin'--",
    "'; DROP TABLE users; --",
    "' UNION SELECT id, username, password_hash FROM users --",
    "1' AND (SELECT COUNT(*) FROM users) > 0 --",
]


def _register_user(prefix: str) -> tuple[str, dict, str]:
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
    return body["user"]["id"], {"Authorization": f"Bearer {body['accessToken']}"}, body["user"]["username"]


def test_auth_blocks_sqli_and_nosqli_payloads():
    """Garante que payloads SQLi e operadores NoSQL nunca autenticam ou alteram o banco."""
    _uid, _headers, username = _register_user("sqli_auth")

    db = SessionLocal()
    try:
        users_before = db.query(UserModel).count()
    finally:
        db.close()

    # 1. Tentativas de SQL Injection no login
    for payload in SQLI_PAYLOADS:
        res = client.post(
            "/api/v1/auth/login",
            json={"identifier": payload, "password": "wrongpassword1"},
        )
        assert res.status_code == 401

        res_pwd = client.post(
            "/api/v1/auth/login",
            json={"identifier": username, "password": payload},
        )
        assert res_pwd.status_code in (401, 429)

    # 2. Tentativas de NoSQL Injection (operadores JSON $ne, $gt, $regex)
    nosql_payloads = [
        {"identifier": {"$ne": None}, "password": {"$ne": None}},
        {"identifier": {"$regex": ".*"}, "password": {"$gt": ""}},
        {"identifier": ["admin", username], "password": "SafePassword123"},
    ]
    for payload in nosql_payloads:
        res = client.post("/api/v1/auth/login", json=payload)
        assert res.status_code == 422

    # 3. NUL byte injection rejeitada na borda da API
    nul_res = client.post(
        "/api/v1/auth/login",
        json={"identifier": f"{username}\x00' OR 1=1--", "password": "SafePassword123"},
    )
    assert nul_res.status_code == 422

    # 4. Tabela users permanece íntegra
    db = SessionLocal()
    try:
        assert db.query(UserModel).count() == users_before
    finally:
        db.close()


def test_path_params_and_filters_reject_sqli_payloads():
    """Garante que parâmetros de rota com metacaracteres SQL são rejeitados antes do banco."""
    _uid, headers, _username = _register_user("sqli_path")

    malicious_ids = [
        "' OR '1'='1",
        "1; DROP TABLE messages;--",
        "1 UNION SELECT * FROM users",
        "dm_a_b' OR '1'='1",
    ]

    for bad_id in malicious_ids:
        assert client.get(f"/api/v1/channels/{bad_id}/messages", headers=headers).status_code == 422
        assert (
            client.post(f"/api/v1/channels/{bad_id}/messages", json={"content": "hi"}, headers=headers).status_code
            == 422
        )
        assert (
            client.patch(f"/api/v1/messages/{bad_id}", json={"content": "edit"}, headers=headers).status_code
            == 422
        )
        assert client.delete(f"/api/v1/messages/{bad_id}", headers=headers).status_code == 422
        assert (
            client.post(
                f"/api/v1/servers/{bad_id}/channels",
                json={"name": "geral", "type": "text"},
                headers=headers,
            ).status_code
            == 422
        )
        assert client.post(f"/api/v1/invites/{bad_id}/join", headers=headers).status_code == 422
        assert client.delete(f"/api/v1/friends/{bad_id}", headers=headers).status_code == 422
        assert client.post(f"/api/v1/community/topics/{bad_id}/upvote", headers=headers).status_code == 422

    # Paginação não numérica / SQLi em query params
    assert client.get("/api/v1/community/topics?limit=10;DROP+TABLE+users").status_code == 422
    assert client.get("/api/v1/community/topics?skip=0+OR+1=1").status_code == 422


def test_stored_sqli_strings_are_parameterized_and_never_executed():
    """Garante que strings contendo sintaxe SQL em campos de texto são salvas literalmente sem alterar tabelas."""
    _uid, headers, _username = _register_user("sqli_stored")

    srv = client.post(
        "/api/v1/servers",
        json={"name": "Srv '; DROP TABLE users; --"},
        headers=headers,
    )
    assert srv.status_code == 201
    ch_id = srv.json()["channels"][0]["id"]

    payload = "Teste '; DELETE FROM messages; --"
    msg = client.post(
        f"/api/v1/channels/{ch_id}/messages",
        json={"content": payload},
        headers=headers,
    )
    assert msg.status_code == 201
    assert msg.json()["content"] == payload

    # Verifica que NUL byte em texto é rejeitado (proteção PostgreSQL)
    nul_msg = client.post(
        f"/api/v1/channels/{ch_id}/messages",
        json={"content": "hello\x00world"},
        headers=headers,
    )
    assert nul_msg.status_code == 422

    # Verifica integridade das tabelas após escrita
    db = SessionLocal()
    try:
        assert db.query(UserModel).count() >= 1
        assert db.query(ServerModel).count() >= 1
        assert db.query(MessageModel).filter(MessageModel.id == msg.json()["id"]).first() is not None
    finally:
        db.close()

    # Operador NoSQL em adição de amigo rejeitado
    nosql_friend = client.post("/api/v1/friends", json={"username": {"$ne": ""}}, headers=headers)
    assert nosql_friend.status_code == 422


def test_static_ast_no_dynamic_raw_sql_in_app():
    """Auditoria estática AST: proíbe f-strings, concatenação ou % em chamadas text() / execute()."""
    app_dir = Path(__file__).resolve().parent.parent / "app"
    for py_file in app_dir.rglob("*.py"):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            func_name = None
            if isinstance(node.func, ast.Name):
                func_name = node.func.id
            elif isinstance(node.func, ast.Attribute):
                func_name = node.func.attr

            if func_name in {"text", "execute"} and node.args:
                first_arg = node.args[0]
                # Se for text("...") ou execute("..."), o argumento SQL deve ser literal constante ou Call(text(...))
                if isinstance(first_arg, (ast.JoinedStr, ast.BinOp)):
                    raise AssertionError(
                        f"SQL dinâmico inseguro detectado em {py_file}:{node.lineno} na chamada {func_name}()"
                    )
