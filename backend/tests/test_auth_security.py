import uuid
from datetime import UTC, datetime, timedelta

import bcrypt
from fastapi.testclient import TestClient

import app.main as main_mod
from app.core.config import settings
from app.core.database import SessionLocal
from app.core.security import (
    create_access_token,
    create_refresh_token,
    generate_totp_code,
    hash_opaque_token,
)
from app.models import PasswordResetTokenModel, UserModel


def _new_client() -> TestClient:
    return TestClient(main_mod.app)


def _register(client: TestClient, prefix: str, password: str = "StrongPass123") -> dict:
    suffix = uuid.uuid4().hex[:6]
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "username": f"{prefix}_{suffix}",
            "displayName": f"User {prefix}",
            "email": f"{prefix}_{suffix}@loqui.app",
            "password": password,
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    data["email"] = f"{prefix}_{suffix}@loqui.app"
    data["username"] = f"{prefix}_{suffix}"
    data["password"] = password
    data["headers"] = {"Authorization": f"Bearer {data['accessToken']}"}
    data["set_cookie_headers"] = resp.headers.get_list("set-cookie")
    return data


def test_argon2id_hashing_no_72byte_truncation_and_bcrypt_migration():
    """Verifica armazenamento em Argon2id, ausência de truncamento em 72 bytes e migração transparente de bcrypt."""
    client = _new_client()
    long_pw_base = "A1" * 40  # 80 chars (> 72 bytes)
    reg = _register(client, "argon", password=long_pw_base + "X")

    # 1. Hash persistido deve ser Argon2id
    db = SessionLocal()
    try:
        user = db.query(UserModel).filter(UserModel.id == reg["user"]["id"]).first()
        assert user is not None
        assert user.password_hash.startswith("$argon2id$")
    finally:
        db.close()

    # 2. Senha longa diferindo apenas após o byte 72 NÃO deve autenticar
    wrong_long = client.post(
        "/api/v1/auth/login",
        json={"identifier": reg["username"], "password": long_pw_base + "Y"},
    )
    assert wrong_long.status_code == 401

    ok_long = client.post(
        "/api/v1/auth/login",
        json={"identifier": reg["username"], "password": long_pw_base + "X"},
    )
    assert ok_long.status_code == 200

    # 3. Migração transparente de hash bcrypt legado -> Argon2id no próximo login
    legacy_hash = bcrypt.hashpw(b"LegacyPass123", bcrypt.gensalt(rounds=4)).decode("utf-8")
    db = SessionLocal()
    try:
        user = db.query(UserModel).filter(UserModel.id == reg["user"]["id"]).first()
        user.password_hash = legacy_hash
        db.commit()
    finally:
        db.close()

    migrated_login = client.post(
        "/api/v1/auth/login",
        json={"identifier": reg["username"], "password": "LegacyPass123"},
    )
    assert migrated_login.status_code == 200

    db = SessionLocal()
    try:
        user = db.query(UserModel).filter(UserModel.id == reg["user"]["id"]).first()
        assert user.password_hash.startswith("$argon2id$")
    finally:
        db.close()


def test_cookie_security_attributes():
    """Verifica HttpOnly, SameSite, Path e suporte a Secure nos cookies de sessão."""
    client = _new_client()
    reg = _register(client, "cookies")
    cookies = reg["set_cookie_headers"]

    access_cookie = next(c for c in cookies if c.startswith("loqui_access="))
    refresh_cookie = next(c for c in cookies if c.startswith("loqui_refresh="))

    assert "httponly" in access_cookie.lower()
    assert "samesite=lax" in access_cookie.lower()
    assert "path=/" in access_cookie.lower()

    assert "httponly" in refresh_cookie.lower()
    assert "samesite=lax" in refresh_cookie.lower()
    assert "path=/api/v1/auth" in refresh_cookie.lower()

    # Em modo COOKIE_SECURE=True (produção), todos os cookies de auth/CSRF devem emitir Secure
    prev_secure = settings.COOKIE_SECURE
    try:
        settings.COOKIE_SECURE = True
        login_res = client.post(
            "/api/v1/auth/login",
            json={"identifier": reg["username"], "password": reg["password"]},
        )
        assert login_res.status_code == 200
        for hdr in login_res.headers.get_list("set-cookie"):
            assert "secure" in hdr.lower()
            if hdr.startswith(("loqui_access=", "loqui_refresh=")):
                assert "httponly" in hdr.lower()
    finally:
        settings.COOKIE_SECURE = prev_secure


def test_session_refresh_rotation_and_reuse_detection():
    """Verifica rotação de refresh token e revogação total da família em caso de replay."""
    client = _new_client()
    _register(client, "rotation")
    old_refresh = client.cookies.get("loqui_refresh")
    old_csrf = client.cookies.get("loqui_csrf")
    assert old_refresh and old_csrf

    # 1. Refresh legítimo (com X-CSRF-Token) rotaciona o token
    ref1 = client.post("/api/v1/auth/refresh", headers={"X-CSRF-Token": old_csrf})
    assert ref1.status_code == 200
    new_access = ref1.json()["accessToken"]
    new_refresh = client.cookies.get("loqui_refresh")
    new_csrf = client.cookies.get("loqui_csrf")
    assert new_refresh and new_refresh != old_refresh

    # Novo access token funciona
    assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {new_access}"}).status_code == 200

    # 2. Ataque de replay: reutilizar o refresh token antigo já rotacionado
    attacker = _new_client()
    attacker.cookies.set("loqui_refresh", old_refresh, path="/api/v1/auth")
    attacker.cookies.set("loqui_csrf", old_csrf, path="/")
    replay = attacker.post("/api/v1/auth/refresh", headers={"X-CSRF-Token": old_csrf})
    assert replay.status_code == 401

    # 3. Toda a família de sessões do usuário foi revogada (nem o novo access nem o novo refresh funcionam mais)
    assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {new_access}"}).status_code == 401
    assert client.post("/api/v1/auth/refresh", headers={"X-CSRF-Token": new_csrf or ""}).status_code == 401


def test_expired_and_wrong_type_tokens_are_rejected():
    """Verifica proteção contra reutilização de tokens expirados e troca de tipo (refresh como access)."""
    client = _new_client()
    reg = _register(client, "expired")
    uid = reg["user"]["id"]

    # 1. Access token expirado
    expired_access = create_access_token(uid, reg["username"], token_version=0, expires_delta=timedelta(seconds=-10))
    assert (
        client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {expired_access}"}).status_code == 401
    )

    # 2. Refresh token usado no header Authorization como access token
    refresh_cookie = client.cookies.get("loqui_refresh")
    assert (
        client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {refresh_cookie}"}).status_code == 401
    )

    # 3. Refresh token expirado
    expired_refresh = create_refresh_token(
        uid, reg["username"], token_version=0, expires_delta=timedelta(seconds=-10)
    )
    c2 = _new_client()
    c2.cookies.set("loqui_refresh", expired_refresh, path="/api/v1/auth")
    c2.cookies.set("loqui_csrf", "valid-csrf-token", path="/")
    assert c2.post("/api/v1/auth/refresh", headers={"X-CSRF-Token": "valid-csrf-token"}).status_code == 401


def test_logout_revokes_access_and_refresh_tokens():
    """Verifica que logout invalida imediatamente tanto o JWT de acesso quanto o refresh token."""
    client = _new_client()
    reg = _register(client, "logout_rev")
    old_refresh = client.cookies.get("loqui_refresh")
    old_csrf = client.cookies.get("loqui_csrf") or "csrf-tok"

    out = client.post("/api/v1/auth/logout", headers=reg["headers"])
    assert out.status_code == 200

    # Access token revogado
    assert client.get("/api/v1/auth/me", headers=reg["headers"]).status_code == 401

    # Refresh token antigo também revogado
    c2 = _new_client()
    c2.cookies.set("loqui_refresh", old_refresh, path="/api/v1/auth")
    c2.cookies.set("loqui_csrf", old_csrf, path="/")
    assert c2.post("/api/v1/auth/refresh", headers={"X-CSRF-Token": old_csrf}).status_code == 401


def test_brute_force_account_lockout_and_rate_limiting():
    """Verifica bloqueio progressivo por conta (lockout) e rate limiting por IP/conta."""
    client = _new_client()
    reg = _register(client, "lockout")

    # 1. Lockout após MAX_FAILED_LOGIN_ATTEMPTS senhas erradas
    for i in range(settings.MAX_FAILED_LOGIN_ATTEMPTS):
        res = client.post(
            "/api/v1/auth/login",
            json={"identifier": reg["username"], "password": f"WrongPass{i}"},
        )
        if i < settings.MAX_FAILED_LOGIN_ATTEMPTS - 1:
            assert res.status_code == 401
        else:
            assert res.status_code == 429

    # Mesmo com a senha correta, conta permanece bloqueada (429)
    blocked = client.post(
        "/api/v1/auth/login",
        json={"identifier": reg["username"], "password": reg["password"]},
    )
    assert blocked.status_code == 429

    # 2. Rate limiting explícito (habilitando temporariamente RATE_LIMIT_ENABLED)
    prev_rl = settings.RATE_LIMIT_ENABLED
    prev_max = settings.AUTH_RATE_LIMIT_MAX
    main_mod._rate_hits.clear()
    try:
        settings.RATE_LIMIT_ENABLED = True
        settings.AUTH_RATE_LIMIT_MAX = 3
        for _ in range(3):
            r = client.post(
                "/api/v1/auth/login",
                json={"identifier": "nobody_rate_test", "password": "BadPassword1"},
            )
            assert r.status_code == 401
        throttled = client.post(
            "/api/v1/auth/login",
            json={"identifier": "nobody_rate_test", "password": "BadPassword1"},
        )
        assert throttled.status_code == 429
    finally:
        settings.RATE_LIMIT_ENABLED = prev_rl
        settings.AUTH_RATE_LIMIT_MAX = prev_max
        main_mod._rate_hits.clear()


def test_password_recovery_policy_and_password_change():
    """Verifica anti-enumeração, hash SHA-256 do token de reset, uso único, expiração e revogação de sessões."""
    client = _new_client()
    reg = _register(client, "pwdreset")

    captured: list[tuple[str, str]] = []
    prev_dispatcher = main_mod.password_reset_dispatcher
    main_mod.password_reset_dispatcher = lambda email, tok: captured.append((email, tok))
    try:
        # 1. E-mail inexistente retorna resposta genérica idêntica (anti-enumeração)
        unknown = client.post(
            "/api/v1/auth/password-reset/request",
            json={"email": "nao_existe_12345@loqui.app"},
        )
        assert unknown.status_code == 200
        assert len(captured) == 0

        # 2. E-mail válido gera token (não retornado no HTTP, apenas hash SHA-256 no banco)
        known = client.post(
            "/api/v1/auth/password-reset/request",
            json={"email": reg["email"]},
        )
        assert known.status_code == 200
        assert known.json() == unknown.json()
        assert len(captured) == 1
        raw_token = captured[0][1]
        assert raw_token not in known.text

        db = SessionLocal()
        try:
            row = (
                db.query(PasswordResetTokenModel)
                .filter(PasswordResetTokenModel.token_hash == hash_opaque_token(raw_token))
                .first()
            )
            assert row is not None
            assert row.token_hash != raw_token
        finally:
            db.close()

        # 3. Confirmação atualiza senha, revoga sessões anteriores e invalida token após uso único
        confirm = client.post(
            "/api/v1/auth/password-reset/confirm",
            json={"token": raw_token, "newPassword": "NewSecurePassword456"},
        )
        assert confirm.status_code == 200

        # Token anterior não pode ser reutilizado
        replay = client.post(
            "/api/v1/auth/password-reset/confirm",
            json={"token": raw_token, "newPassword": "AnotherPassword789"},
        )
        assert replay.status_code == 400

        # Sessão anterior foi revogada
        assert client.get("/api/v1/auth/me", headers=reg["headers"]).status_code == 401

        # Token expirado é rejeitado
        client.post("/api/v1/auth/password-reset/request", json={"email": reg["email"]})
        expired_raw = captured[1][1]
        db = SessionLocal()
        try:
            row = (
                db.query(PasswordResetTokenModel)
                .filter(PasswordResetTokenModel.token_hash == hash_opaque_token(expired_raw))
                .first()
            )
            row.expires_at = datetime.now(UTC) - timedelta(minutes=1)
            db.commit()
        finally:
            db.close()

        exp_confirm = client.post(
            "/api/v1/auth/password-reset/confirm",
            json={"token": expired_raw, "newPassword": "ExpiredTestPassword9"},
        )
        assert exp_confirm.status_code == 400

        # 4. Login com nova senha + troca autenticada de senha revoga token antigo
        login_new = client.post(
            "/api/v1/auth/login",
            json={"identifier": reg["username"], "password": "NewSecurePassword456"},
        )
        assert login_new.status_code == 200
        old_tok = login_new.json()["accessToken"]

        bad_chg = client.post(
            "/api/v1/auth/password/change",
            json={"currentPassword": "WrongCurrent1", "newPassword": "FinalPassword999"},
            headers={"Authorization": f"Bearer {old_tok}"},
        )
        assert bad_chg.status_code == 401

        chg = client.post(
            "/api/v1/auth/password/change",
            json={"currentPassword": "NewSecurePassword456", "newPassword": "FinalPassword999"},
            headers={"Authorization": f"Bearer {old_tok}"},
        )
        assert chg.status_code == 200
        new_tok = chg.json()["accessToken"]
        assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {old_tok}"}).status_code == 401
        assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {new_tok}"}).status_code == 200
    finally:
        main_mod.password_reset_dispatcher = prev_dispatcher


def test_mfa_totp_setup_login_and_disable():
    """Verifica fluxo completo de MFA TOTP (RFC 6238): setup, ativação, bloqueio sem 2FA, login válido e desativação."""
    client = _new_client()
    reg = _register(client, "mfa_user")

    # 1. Setup gera segredo e URI otpauth; /auth/me nunca expõe mfa_secret
    setup = client.post("/api/v1/auth/mfa/setup", headers=reg["headers"])
    assert setup.status_code == 200
    secret = setup.json()["secret"]
    assert setup.json()["otpauthUri"].startswith("otpauth://totp/")

    me = client.get("/api/v1/auth/me", headers=reg["headers"])
    assert me.status_code == 200
    assert "mfa_secret" not in me.json()
    assert me.json()["mfaEnabled"] is False

    # 2. Código inválido não ativa MFA
    bad_enable = client.post("/api/v1/auth/mfa/enable", json={"code": "000000"}, headers=reg["headers"])
    assert bad_enable.status_code == 400

    # 3. Código TOTP válido ativa MFA
    valid_code = generate_totp_code(secret)
    ok_enable = client.post("/api/v1/auth/mfa/enable", json={"code": valid_code}, headers=reg["headers"])
    assert ok_enable.status_code == 200
    assert ok_enable.json()["mfaEnabled"] is True

    # 4. Login sem totpCode ou com totpCode errado é bloqueado (401)
    no_mfa = client.post(
        "/api/v1/auth/login",
        json={"identifier": reg["username"], "password": reg["password"]},
    )
    assert no_mfa.status_code == 401

    bad_mfa = client.post(
        "/api/v1/auth/login",
        json={"identifier": reg["username"], "password": reg["password"], "totpCode": "999999"},
    )
    assert bad_mfa.status_code == 401

    # 5. Login com totpCode válido funciona
    ok_mfa = client.post(
        "/api/v1/auth/login",
        json={
            "identifier": reg["username"],
            "password": reg["password"],
            "totpCode": generate_totp_code(secret),
        },
    )
    assert ok_mfa.status_code == 200
    mfa_token = ok_mfa.json()["accessToken"]

    # 6. Desativação exige senha + código TOTP e revoga tokens anteriores
    dis = client.post(
        "/api/v1/auth/mfa/disable",
        json={"password": reg["password"], "code": generate_totp_code(secret)},
        headers={"Authorization": f"Bearer {mfa_token}"},
    )
    assert dis.status_code == 200
    assert dis.json()["mfaEnabled"] is False
    assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {mfa_token}"}).status_code == 401
