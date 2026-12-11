import io
import stat
import uuid
from pathlib import Path

from fastapi.testclient import TestClient

from app.core.config import settings
from app.main import UPLOAD_DIR, _mask_email, app


def _register_headers() -> dict:
    client = TestClient(app)
    suffix = uuid.uuid4().hex[:6]
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "username": f"secfs_{suffix}",
            "displayName": "Sec FS",
            "email": f"secfs_{suffix}@loqui.app",
            "password": "SafePassword123",
        },
    )
    assert resp.status_code == 200
    return {"Authorization": f"Bearer {resp.json()['accessToken']}"}


def test_executable_polyglot_mime_and_oversized_uploads_blocked():
    """Bloqueia executáveis (ELF, PE/MZ, shebang, PHP, SVG), dupla extensão, MIME inválido e arquivos > limite."""
    client = TestClient(app)
    headers = _register_headers()

    bad_uploads = [
        ("malware.exe", b"MZ\x90\x00" + b"\x00" * 32, "application/octet-stream"),
        ("payload.sh", b"#!/bin/sh\nwhoami\n", "text/x-sh"),
        ("elf.png", b"\x7fELF\x02\x01\x01\x00" + b"\x00" * 32, "image/png"),
        ("pe.png", b"MZ\x90\x00" + b"\x00" * 32, "image/png"),
        ("shell.php.png", b"\x89PNG\r\n\x1a\n" + b"\x00" * 32, "image/png"),
        ("script.png", b"<?php system($_GET['c']); ?>", "image/png"),
        ("mismatch.png", b"\x89PNG\r\n\x1a\n" + b"\x00" * 32, "application/javascript"),
    ]
    for fname, content, mime in bad_uploads:
        res = client.post(
            "/api/v1/uploads",
            files={"file": (fname, io.BytesIO(content), mime)},
            headers=headers,
        )
        assert res.status_code == 400, f"{fname} ({mime}) deveria ser bloqueado com 400, retornou {res.status_code}"

    # Arquivo acima de MAX_UPLOAD_BYTES -> 413
    prev_limit = settings.MAX_UPLOAD_BYTES
    try:
        settings.MAX_UPLOAD_BYTES = 64
        too_big = client.post(
            "/api/v1/uploads",
            files={"file": ("big.png", io.BytesIO(b"\x89PNG\r\n\x1a\n" + b"\x00" * 100), "image/png")},
            headers=headers,
        )
        assert too_big.status_code == 413
    finally:
        settings.MAX_UPLOAD_BYTES = prev_limit


def test_upload_directory_and_file_permissions_are_restrictive():
    """Garante que o diretório uploads é 0700 e cada arquivo salvo é 0600 (sem bit de execução)."""
    client = TestClient(app)
    headers = _register_headers()

    ok = client.post(
        "/api/v1/uploads",
        files={"file": ("safe.png", io.BytesIO(b"\x89PNG\r\n\x1a\n" + b"\x00" * 24), "image/png")},
        headers=headers,
    )
    assert ok.status_code == 200
    saved_name = ok.json()["url"].rsplit("/", 1)[-1]
    saved_path = UPLOAD_DIR / saved_name
    assert saved_path.is_file()

    dir_mode = stat.S_IMODE(UPLOAD_DIR.stat().st_mode)
    file_mode = stat.S_IMODE(saved_path.stat().st_mode)
    assert dir_mode == 0o700
    assert file_mode == 0o600
    assert (file_mode & 0o111) == 0

    # Nomes legítimos do WhatsApp com pontos no horário e .jfif devem ser aceitos (com magic bytes JPEG válidos)
    jpeg_bytes = b"\xff\xd8\xff\xe0\x00\x10JFIF" + b"\x00" * 24
    wa_ok = client.post(
        "/api/v1/uploads",
        files={"file": ("WhatsApp Image 2026-12-11 at 20.48.10.jpeg", io.BytesIO(jpeg_bytes), "image/jpeg")},
        headers=headers,
    )
    assert wa_ok.status_code == 200
    jfif_ok = client.post(
        "/api/v1/uploads",
        files={"file": ("foto_whats.jfif", io.BytesIO(jpeg_bytes), "image/jpeg")},
        headers=headers,
    )
    assert jfif_ok.status_code == 200
    assert jfif_ok.json()["url"].endswith(".jpg")


def test_no_hardcoded_secret_and_gitignore_protects_env_and_backups():
    """Verifica ausência de SECRET_KEY hardcoded, mascaramento de PII em logs e proteção no .gitignore."""
    repo_root = Path(__file__).resolve().parent.parent.parent
    config_src = (repo_root / "backend" / "app" / "core" / "config.py").read_text(encoding="utf-8")
    assert "_DEV_DEFAULT_SECRET" not in config_src
    assert "secrets.token_urlsafe" in config_src

    gitignore = (repo_root / ".gitignore").read_text(encoding="utf-8")
    for pattern in (".env", "backend/.env", "backend/*.db", "*.sqlite", "*.bak", "*.key", "*.pem", "backend/uploads"):
        assert pattern in gitignore

    assert _mask_email("alice@loqui.app") == "a***@loqui.app"
