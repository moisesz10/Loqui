"""Camada de abstração de armazenamento de arquivos do Loqui.

- LocalStorageBackend: adaptador seguro para desenvolvimento e testes (diretório 0700, arquivos 0600).
- S3StorageBackend: adaptador para Cloudflare R2 / AWS S3 (objetos privados, URLs assinadas s3v4).
"""

import logging
import os
import re
import tempfile
from pathlib import Path
from typing import Protocol

from app.core.config import settings

_SAFE_STORED_FILENAME_RE = re.compile(
    r"^[a-f0-9]{32}\.(png|jpg|jpeg|webp|gif|mp4|webm|pdf|txt|zip|csv|json|docx)$"
)


def validate_stored_filename(filename: str) -> str:
    """Impede path traversal e aceita apenas nomes canônicos UUID hex + extensão de imagem."""
    safe = Path(filename).name
    if safe != filename or ".." in filename or not _SAFE_STORED_FILENAME_RE.match(safe):
        raise ValueError("Nome de arquivo inválido.")
    return safe


class StorageBackend(Protocol):
    def save(self, filename: str, data: bytes, content_type: str) -> None: ...
    def read(self, filename: str) -> bytes | None: ...
    def delete(self, filename: str) -> bool: ...
    def presigned_url(self, filename: str, expires_in: int = 300) -> str | None: ...


class LocalStorageBackend:
    def __init__(self, base_dir: Path) -> None:
        self.base_dir = self._ensure_writable_dir(base_dir)

    @staticmethod
    def _ensure_writable_dir(preferred: Path) -> Path:
        candidates = [preferred, Path(tempfile.gettempdir()) / "loqui_uploads"]
        for candidate in candidates:
            try:
                candidate.mkdir(parents=True, exist_ok=True)
                try:
                    # Diretório exige bit de busca (+x) apenas para o dono (0o700); arquivos salvos usam 0o600
                    os.chmod(candidate, 0o700)  # nosemgrep: python.lang.security.audit.insecure-file-permissions.insecure-file-permissions
                except OSError:
                    pass
                probe = candidate / ".write_probe"
                probe.write_bytes(b"ok")
                probe.unlink(missing_ok=True)
                if candidate != preferred:
                    logging.warning(
                        "[LOQUI STORAGE] Diretório %s sem permissão de escrita (volume montado como root?); "
                        "usando fallback %s. Defina RAILWAY_RUN_UID=0 ou configure S3/R2 para persistência.",
                        preferred,
                        candidate,
                    )
                return candidate
            except OSError:
                continue
        return preferred

    def _resolve_safe(self, filename: str) -> Path:
        safe = validate_stored_filename(filename)
        target = (self.base_dir / safe).resolve()
        if not target.is_relative_to(self.base_dir.resolve()):
            raise ValueError("Path traversal detectado.")
        return target

    def save(self, filename: str, data: bytes, _content_type: str) -> None:
        target = self._resolve_safe(filename)
        target.write_bytes(data)
        try:
            os.chmod(target, 0o600)
        except OSError:
            pass

    def read(self, filename: str) -> bytes | None:
        try:
            target = self._resolve_safe(filename)
        except ValueError:
            return None
        if not target.is_file():
            return None
        return target.read_bytes()

    def delete(self, filename: str) -> bool:
        try:
            target = self._resolve_safe(filename)
        except ValueError:
            return False
        if target.is_file():
            target.unlink(missing_ok=True)
            return True
        return False

    def presigned_url(self, filename: str, expires_in: int = 300) -> str | None:
        return None


class S3StorageBackend:
    """Adaptador compatível com Cloudflare R2 e Amazon S3 (objetos privados + URL assinada s3v4)."""

    def __init__(
        self,
        bucket: str,
        endpoint_url: str,
        access_key_id: str,
        secret_access_key: str,
        region: str = "auto",
        client=None,
    ) -> None:
        self.bucket = bucket
        self.endpoint_url = endpoint_url
        self.region = region
        if client is not None:
            self._client = client
        else:
            import boto3
            from botocore.config import Config

            self._client = boto3.client(
                "s3",
                endpoint_url=endpoint_url.rstrip("/") or None,
                aws_access_key_id=access_key_id,
                aws_secret_access_key=secret_access_key,
                region_name=region or "auto",
                config=Config(
                    signature_version="s3v4",
                    retries={"max_attempts": 2},
                    # Cloudflare R2 rejeita checksums CRC32/trailer habilitados por padrão no boto3 >= 1.36
                    request_checksum_calculation="when_required",
                    response_checksum_validation="when_required",
                ),
            )

    def _key(self, filename: str) -> str:
        safe = validate_stored_filename(filename)
        return f"uploads/{safe}"

    def save(self, filename: str, data: bytes, content_type: str) -> None:
        try:
            self._client.put_object(
                Bucket=self.bucket,
                Key=self._key(filename),
                Body=data,
                ContentType=content_type or "application/octet-stream",
                CacheControl="private, max-age=3600",
            )
        except Exception as exc:
            logging.error(
                "[LOQUI STORAGE:S3] Falha ao salvar %s no bucket %s (%s: %s)",
                filename,
                self.bucket,
                type(exc).__name__,
                exc,
            )
            raise

    def read(self, filename: str) -> bytes | None:
        try:
            resp = self._client.get_object(Bucket=self.bucket, Key=self._key(filename))
            return resp["Body"].read()
        except Exception as exc:
            logging.warning("[LOQUI STORAGE:S3] Falha ao ler %s (%s)", filename, type(exc).__name__)
            return None

    def delete(self, filename: str) -> bool:
        try:
            self._client.delete_object(Bucket=self.bucket, Key=self._key(filename))
            return True
        except Exception as exc:
            logging.warning("[LOQUI STORAGE:S3] Falha ao remover %s (%s)", filename, type(exc).__name__)
            return False

    def presigned_url(self, filename: str, expires_in: int = 300) -> str | None:
        try:
            return self._client.generate_presigned_url(
                "get_object",
                Params={"Bucket": self.bucket, "Key": self._key(filename)},
                ExpiresIn=min(max(30, expires_in), 900),
            )
        except Exception as exc:
            logging.warning("[LOQUI STORAGE:S3] Falha ao assinar URL %s (%s)", filename, type(exc).__name__)
            return None


def build_storage_backend(local_dir: Path) -> StorageBackend:
    if settings.STORAGE_PROVIDER == "s3" and settings.S3_BUCKET:
        return S3StorageBackend(
            bucket=settings.S3_BUCKET,
            endpoint_url=settings.S3_ENDPOINT_URL,
            access_key_id=settings.S3_ACCESS_KEY_ID,
            secret_access_key=settings.S3_SECRET_ACCESS_KEY,
            region=settings.S3_REGION,
        )
    return LocalStorageBackend(local_dir)
