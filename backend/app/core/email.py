"""Camada de abstração de e-mail transacional do Loqui.

Suporta Resend (preferencial em produção), SMTP (compatível com SES/Postmark/SMTP padrão)
e LogEmailProvider (seguro para dev/test, sem jamais registrar tokens em texto puro).
Inclui timeout, controle de tentativas (retry), deduplicação e templates HTML + texto simples.
"""

import hashlib
import logging
import smtplib
import threading
import time
from email.message import EmailMessage
from typing import Protocol
from urllib.parse import quote

import httpx

from app.core.config import settings


def mask_email_for_log(email: str) -> str:
    parts = email.split("@", 1)
    if len(parts) != 2 or not parts[0]:
        return "***"
    return f"{parts[0][0]}***@{parts[1]}"


def render_password_reset_email(reset_url: str, ttl_minutes: int) -> tuple[str, str, str]:
    """Retorna (subject, html_body, text_body) com identidade visual do Loqui."""
    subject = "Loqui — Recuperação de senha"
    text_body = (
        "Recebemos uma solicitação para redefinir a senha da sua conta Loqui.\n\n"
        f"Acesse o link abaixo para definir uma nova senha (válido por {ttl_minutes} minutos):\n"
        f"{reset_url}\n\n"
        "Se você não solicitou esta alteração, ignore este e-mail com segurança — "
        "sua senha atual permanecerá intacta.\n\n"
        "— Equipe Loqui"
    )
    html_body = f"""<!doctype html>
<html lang="pt-BR">
<body style="margin:0;padding:24px;background:#080023;color:#ededed;font-family:'Plus Jakarta Sans',system-ui,-apple-system,sans-serif;">
  <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="max-width:520px;margin:0 auto;background:#110831;border:1px solid #2e1d63;border-radius:16px;padding:32px;">
    <tr>
      <td>
        <div style="font-size:20px;font-weight:800;letter-spacing:0.08em;color:#ffffff;margin-bottom:16px;">LOQUI</div>
        <h1 style="font-size:22px;margin:0 0 12px;color:#ffffff;">Redefinição de senha</h1>
        <p style="font-size:14px;line-height:1.6;color:#c9c3e6;margin:0 0 24px;">
          Recebemos uma solicitação para redefinir a senha da sua conta. Este link é de uso único e expira em <strong>{ttl_minutes} minutos</strong>.
        </p>
        <p style="margin:0 0 24px;">
          <a href="{reset_url}" style="display:inline-block;padding:12px 24px;background:#8b5cf6;color:#ffffff;text-decoration:none;font-weight:700;border-radius:10px;">
            Redefinir minha senha
          </a>
        </p>
        <p style="font-size:12px;line-height:1.5;color:#8e86b3;margin:0;">
          Se você não solicitou esta recuperação, pode ignorar este e-mail com segurança. Nenhuma alteração foi feita na sua conta.
        </p>
      </td>
    </tr>
  </table>
</body>
</html>"""
    return subject, html_body, text_body


class EmailProvider(Protocol):
    def send(self, to_email: str, subject: str, html_body: str, text_body: str) -> bool: ...


class LogEmailProvider:
    """Adaptador seguro para desenvolvimento e testes (nunca loga o token ou corpo)."""

    def send(self, to_email: str, subject: str, _html_body: str, _text_body: str) -> bool:
        logging.info("[LOQUI EMAIL:LOG] E-mail '%s' preparado para %s", subject, mask_email_for_log(to_email))
        return True


class ResendEmailProvider:
    """Adaptador oficial para Resend API (HTTPS, timeout e retry controlado)."""

    API_URL = "https://api.resend.com/emails"

    def __init__(self, api_key: str, from_email: str, timeout_seconds: float = 8.0, max_retries: int = 2) -> None:
        self.api_key = api_key
        self.from_email = from_email
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries

    def send(self, to_email: str, subject: str, html_body: str, text_body: str) -> bool:
        if not self.api_key:
            logging.error("[LOQUI EMAIL:RESEND] RESEND_API_KEY não configurada.")
            return False

        payload = {
            "from": self.from_email,
            "to": [to_email],
            "subject": subject,
            "html": html_body,
            "text": text_body,
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        for attempt in range(1, self.max_retries + 1):
            try:
                resp = httpx.post(
                    self.API_URL,
                    json=payload,
                    headers=headers,
                    timeout=self.timeout_seconds,
                )
                if 200 <= resp.status_code < 300:
                    return True
                logging.warning(
                    "[LOQUI EMAIL:RESEND] Falha HTTP %s na tentativa %d/%d para %s",
                    resp.status_code,
                    attempt,
                    self.max_retries,
                    mask_email_for_log(to_email),
                )
            except httpx.HTTPError as exc:
                logging.warning(
                    "[LOQUI EMAIL:RESEND] Erro de rede (%s) na tentativa %d/%d para %s",
                    type(exc).__name__,
                    attempt,
                    self.max_retries,
                    mask_email_for_log(to_email),
                )
        return False


class SmtpEmailProvider:
    """Adaptador genérico SMTP/STARTTLS (compatível com Amazon SES, Postmark e servidores SMTP)."""

    def __init__(self, host: str, port: int, user: str, password: str, from_email: str) -> None:
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.from_email = from_email

    def send(self, to_email: str, subject: str, html_body: str, text_body: str) -> bool:
        if not self.host:
            logging.error("[LOQUI EMAIL:SMTP] SMTP_HOST não configurado.")
            return False
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = self.from_email
        msg["To"] = to_email
        msg.set_content(text_body)
        msg.add_alternative(html_body, subtype="html")
        try:
            with smtplib.SMTP(self.host, self.port, timeout=8) as smtp:
                smtp.starttls()
                if self.user and self.password:
                    smtp.login(self.user, self.password)
                smtp.send_message(msg)
            return True
        except Exception as exc:
            logging.warning("[LOQUI EMAIL:SMTP] Falha ao enviar para %s (%s)", mask_email_for_log(to_email), type(exc).__name__)
            return False


class TransactionalEmailService:
    """Orquestrador com deduplicação de curto prazo e resiliência a falhas do provedor."""

    def __init__(self, dedup_window_seconds: int = 30) -> None:
        self._dedup_window = dedup_window_seconds
        self._recent: dict[str, float] = {}
        self._lock = threading.Lock()
        self._custom_provider: EmailProvider | None = None

    def set_provider(self, provider: EmailProvider | None) -> None:
        self._custom_provider = provider

    def clear_dedup(self) -> None:
        with self._lock:
            self._recent.clear()

    def _resolve_provider(self) -> EmailProvider:
        if self._custom_provider is not None:
            return self._custom_provider
        if settings.EMAIL_PROVIDER == "resend":
            return ResendEmailProvider(settings.RESEND_API_KEY, settings.EMAIL_FROM)
        if settings.EMAIL_PROVIDER == "smtp":
            return SmtpEmailProvider(
                settings.SMTP_HOST,
                settings.SMTP_PORT,
                settings.SMTP_USER,
                settings.SMTP_PASSWORD,
                settings.EMAIL_FROM,
            )
        return LogEmailProvider()

    def _is_duplicate(self, key: str) -> bool:
        now = time.monotonic()
        with self._lock:
            # Limpa entradas expiradas
            expired = [k for k, ts in self._recent.items() if now - ts > self._dedup_window]
            for k in expired:
                self._recent.pop(k, None)
            if key in self._recent:
                return True
            self._recent[key] = now
            return False

    def send_password_reset(self, to_email: str, raw_token: str) -> bool:
        dedup_key = hashlib.sha256(f"reset:{to_email.lower()}:{raw_token[:8]}".encode()).hexdigest()
        if self._is_duplicate(dedup_key):
            return True

        base_url = settings.FRONTEND_URL.rstrip("/")
        if settings.is_prod and not base_url.startswith("https://"):
            base_url = "https://loqui.app"
        reset_url = f"{base_url}/?reset_token={quote(raw_token, safe='')}"
        subject, html_body, text_body = render_password_reset_email(
            reset_url, settings.PASSWORD_RESET_EXPIRE_MINUTES
        )
        try:
            return self._resolve_provider().send(to_email, subject, html_body, text_body)
        except Exception as exc:
            logging.error(
                "[LOQUI EMAIL] Exceção inesperada no envio para %s (%s)",
                mask_email_for_log(to_email),
                type(exc).__name__,
            )
            return False


email_service = TransactionalEmailService()
