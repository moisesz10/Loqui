import io
import re
import uuid
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app


def _register_cookie_client(prefix: str) -> tuple[TestClient, dict]:
    client = TestClient(app)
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
    return client, resp.json()


def test_csrf_origin_and_referer_validation():
    """Rejeita mutações com Origin ou Referer malicioso (403) e permite origens autorizadas."""
    client, data = _register_cookie_client("csrf_origin")
    csrf = client.cookies.get("loqui_csrf")
    assert csrf

    # 1. Origin externo não autorizado -> 403 mesmo com Bearer ou cookie
    evil_origin = client.post(
        "/api/v1/servers",
        json={"name": "CSRF Server"},
        headers={"Origin": "https://evil.attacker.com", "X-CSRF-Token": csrf},
    )
    assert evil_origin.status_code == 403

    # 2. Referer externo não autorizado (sem Origin) -> 403
    evil_referer = client.post(
        "/api/v1/servers",
        json={"name": "CSRF Server"},
        headers={"Referer": "https://evil.attacker.com/phish.html", "X-CSRF-Token": csrf},
    )
    assert evil_referer.status_code == 403

    # 3. Origin autorizado + X-CSRF-Token válido -> 201
    ok_origin = client.post(
        "/api/v1/servers",
        json={"name": "Servidor Legitimo"},
        headers={"Origin": "http://localhost:5173", "X-CSRF-Token": csrf},
    )
    assert ok_origin.status_code == 201
    assert data["user"]["id"]


def test_csrf_double_submit_required_for_cookie_mutations():
    """Mutações autenticadas via cookie exigem X-CSRF-Token idêntico ao cookie loqui_csrf."""
    client, _data = _register_cookie_client("csrf_double")
    csrf = client.cookies.get("loqui_csrf")
    assert csrf

    # 1. Sem header X-CSRF-Token -> 403
    missing = client.post("/api/v1/servers", json={"name": "Sem CSRF"})
    assert missing.status_code == 403

    # 2. Header X-CSRF-Token forjado/incorreto -> 403
    forged = client.post(
        "/api/v1/servers",
        json={"name": "CSRF Forjado"},
        headers={"X-CSRF-Token": "token-invalido-12345"},
    )
    assert forged.status_code == 403

    # 3. Refresh sem X-CSRF-Token -> 403
    assert client.post("/api/v1/auth/refresh").status_code == 403

    # 4. Com X-CSRF-Token válido -> 201 e refresh 200
    ok_srv = client.post(
        "/api/v1/servers",
        json={"name": "Com CSRF"},
        headers={"X-CSRF-Token": csrf},
    )
    assert ok_srv.status_code == 201

    ok_refresh = client.post("/api/v1/auth/refresh", headers={"X-CSRF-Token": csrf})
    assert ok_refresh.status_code == 200


def test_xss_headers_csp_and_dangerous_inputs_blocked():
    """Verifica CSP na API, bloqueio de URLs javascript:/SVG/HTML e retorno seguro JSON."""
    client, data = _register_cookie_client("xss_api")
    headers = {"Authorization": f"Bearer {data['accessToken']}"}

    # 1. Headers CSP e nosniff em respostas da API
    me = client.get("/api/v1/auth/me", headers=headers)
    assert me.status_code == 200
    csp = me.headers.get("content-security-policy", "")
    assert "default-src 'none'" in csp
    assert "frame-ancestors 'none'" in csp
    assert me.headers.get("x-content-type-options") == "nosniff"
    assert me.headers.get("x-frame-options") == "DENY"

    # 2. Scripts em URLs (avatarUrl / imageUrl) e CSS injection em bannerColor são rejeitados (422)
    assert (
        client.patch(
            "/api/v1/auth/profile",
            json={"avatarUrl": "javascript:alert(document.cookie)"},
            headers=headers,
        ).status_code
        == 422
    )
    assert (
        client.patch(
            "/api/v1/auth/profile",
            json={"avatarUrl": "data:text/html,<script>alert(1)</script>"},
            headers=headers,
        ).status_code
        == 422
    )
    assert (
        client.patch(
            "/api/v1/auth/profile",
            json={"bannerColor": "#000000; background: url(javascript:alert(1))"},
            headers=headers,
        ).status_code
        == 422
    )

    # 3. Upload de SVG com script embutido ou HTML disfarçado de PNG é bloqueado (400)
    svg_xss = client.post(
        "/api/v1/uploads",
        files={"file": ("xss.svg", io.BytesIO(b"<svg onload=alert(1)></svg>"), "image/svg+xml")},
        headers=headers,
    )
    assert svg_xss.status_code == 400

    html_as_png = client.post(
        "/api/v1/uploads",
        files={"file": ("xss.png", io.BytesIO(b"<html><script>alert(1)</script></html>"), "image/png")},
        headers=headers,
    )
    assert html_as_png.status_code == 400

    # 4. Payload de script em mensagem é armazenado como texto puro JSON (nunca HTML executável)
    srv = client.post("/api/v1/servers", json={"name": "XSS Room"}, headers=headers).json()
    ch_id = srv["channels"][0]["id"]
    script_payload = "<script>alert('xss')</script><img src=x onerror=alert(1)>"
    msg = client.post(
        f"/api/v1/channels/{ch_id}/messages",
        json={"content": script_payload},
        headers=headers,
    )
    assert msg.status_code == 201
    assert msg.headers.get("content-type", "").startswith("application/json")
    assert msg.json()["content"] == script_payload


def test_frontend_static_xss_sink_and_csp_audit():
    """Auditoria estática do frontend: proíbe {@html}, innerHTML, eval e verifica CSP no app.html e Tauri."""
    repo_root = Path(__file__).resolve().parent.parent.parent
    src_dir = repo_root / "src"
    dangerous_pattern = re.compile(
        r"(\{@html\b|\.innerHTML\b|\.outerHTML\b|insertAdjacentHTML\b|document\.write\b|\beval\s*\(|new\s+Function\b)"
    )

    for file_path in src_dir.rglob("*"):
        if file_path.suffix not in {".svelte", ".ts", ".js"}:
            continue
        content = file_path.read_text(encoding="utf-8")
        match = dangerous_pattern.search(content)
        assert not match, f"Sink XSS perigoso '{match.group(0)}' encontrado em {file_path}"

    # Verifica CSP em src/app.html e src-tauri/tauri.conf.json
    app_html = (src_dir / "app.html").read_text(encoding="utf-8")
    assert 'http-equiv="Content-Security-Policy"' in app_html
    assert "object-src 'none'" in app_html

    tauri_conf = (repo_root / "src-tauri" / "tauri.conf.json").read_text(encoding="utf-8")
    assert '"csp":' in tauri_conf
    assert "object-src 'none'" in tauri_conf
