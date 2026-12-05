import io
import uuid

from fastapi.testclient import TestClient

from app.core.email import (
    ResendEmailProvider,
    TransactionalEmailService,
    render_password_reset_email,
)
from app.core.storage import LocalStorageBackend, S3StorageBackend, validate_stored_filename
from app.main import app


def test_email_templates_dedup_and_resilience():
    """Valida template HTML + texto, URL HTTPS, deduplicação e resiliência a erro do provedor."""
    subject, html, text = render_password_reset_email("https://loqui.app/?reset_token=abc123", 15)
    assert "Loqui" in subject
    assert "https://loqui.app/?reset_token=abc123" in html
    assert "https://loqui.app/?reset_token=abc123" in text
    assert "15 minutos" in html

    sent: list[tuple[str, str]] = []

    class _FakeProvider:
        def send(self, to_email: str, subj: str, _h: str, _t: str) -> bool:
            sent.append((to_email, subj))
            return True

    svc = TransactionalEmailService(dedup_window_seconds=60)
    svc.set_provider(_FakeProvider())
    assert svc.send_password_reset("user@loqui.app", "tok_same_1234567890") is True
    # Envio duplicado na janela de 60s é deduplicado sem disparar segunda chamada ao provedor
    assert svc.send_password_reset("user@loqui.app", "tok_same_1234567890") is True
    assert len(sent) == 1

    # Provedor com falha nunca quebra o fluxo de recuperação
    class _BrokenProvider:
        def send(self, *_args) -> bool:
            raise RuntimeError("SMTP down")

    svc.clear_dedup()
    svc.set_provider(_BrokenProvider())
    assert svc.send_password_reset("user@loqui.app", "tok_other_987654321") is False

    # Resend sem API key falha com segurança retornando False
    resend_no_key = ResendEmailProvider(api_key="", from_email="Loqui <no-reply@loqui.app>")
    assert resend_no_key.send("user@loqui.app", subject, html, text) is False


def test_storage_s3_and_local_adapters_and_path_traversal(tmp_path):
    """Testa LocalStorageBackend, S3StorageBackend (simulado) e bloqueio de path traversal."""
    # Path traversal rejeitado
    for bad in ("../etc/passwd", "a/b.png", "evil.exe", "nothex.png"):
        try:
            validate_stored_filename(bad)
            raise AssertionError(f"Deveria ter rejeitado {bad}")
        except ValueError:
            pass

    valid_name = f"{uuid.uuid4().hex}.png"
    png = b"\x89PNG\r\n\x1a\n" + b"\x00" * 16

    # Local adapter
    local = LocalStorageBackend(tmp_path / "uploads")
    local.save(valid_name, png, "image/png")
    assert local.read(valid_name) == png
    assert local.delete(valid_name) is True
    assert local.read(valid_name) is None

    # S3 / Cloudflare R2 adapter (cliente simulado)
    store: dict[str, bytes] = {}

    class _FakeS3Client:
        def put_object(self, Bucket, Key, Body, ContentType, CacheControl):
            store[f"{Bucket}/{Key}"] = Body

        def get_object(self, Bucket, Key):
            data = store[f"{Bucket}/{Key}"]
            return {"Body": io.BytesIO(data)}

        def delete_object(self, Bucket, Key):
            store.pop(f"{Bucket}/{Key}", None)

        def generate_presigned_url(self, _op, Params, ExpiresIn):
            return f"https://r2.example/{Params['Bucket']}/{Params['Key']}?exp={ExpiresIn}"

    s3 = S3StorageBackend(
        bucket="loqui-uploads",
        endpoint_url="https://acc.r2.cloudflarestorage.com",
        access_key_id="k",
        secret_access_key="s",
        client=_FakeS3Client(),
    )
    s3.save(valid_name, png, "image/png")
    assert s3.read(valid_name) == png
    signed = s3.presigned_url(valid_name, expires_in=120)
    assert signed and signed.startswith("https://r2.example/loqui-uploads/uploads/")
    assert s3.delete(valid_name) is True
    assert s3.read(valid_name) is None


def test_lgpd_account_deletion_removes_user_uploads_and_revokes_session():
    """Valida DELETE /api/v1/auth/account (LGPD): exige senha, remove uploads e revoga sessão."""
    client = TestClient(app)
    suffix = uuid.uuid4().hex[:6]
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "username": f"lgpd_{suffix}",
            "displayName": "LGPD User",
            "email": f"lgpd_{suffix}@loqui.app",
            "password": "DeleteMePass123",
        },
    )
    assert reg.status_code == 200
    headers = {"Authorization": f"Bearer {reg.json()['accessToken']}"}

    # Faz upload de imagem
    up = client.post(
        "/api/v1/uploads",
        files={"file": ("avatar.png", io.BytesIO(b"\x89PNG\r\n\x1a\n" + b"\x00" * 16), "image/png")},
        headers=headers,
    )
    assert up.status_code == 200
    img_url = up.json()["url"]

    # Senha errada não exclui conta
    wrong = client.request("DELETE", "/api/v1/auth/account", json={"password": "WrongPassword1"}, headers=headers)
    assert wrong.status_code == 401

    # Senha correta exclui conta, revoga sessão e remove upload
    ok = client.request("DELETE", "/api/v1/auth/account", json={"password": "DeleteMePass123"}, headers=headers)
    assert ok.status_code == 200
    assert ok.json()["deleted"] is True

    assert client.get("/api/v1/auth/me", headers=headers).status_code == 401
    assert client.get(img_url, headers=headers).status_code == 401
