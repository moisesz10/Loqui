"""Router dedicado para o Sistema Completo de Mensagens Diretas (DM) do Loqui.

Cobre:
- Conversas 1:1 sem duplicidade (pair_key canônico), busca, ordenação por atividade, arquivar, silenciar e excluir localmente
- Mensagens paginadas por cursor, reply, edição, exclusão (soft-delete), reações e recibos (sent/delivered/read)
- Anexos multimídia seguros (imagens, vídeos, documentos) fora do banco, com validação de MIME/magic bytes/tamanho e download autorizado
- Bloqueio/desbloqueio, denúncia com log de segurança e configurações de privacidade de DMs
- Broadcast em tempo real via WebSocket (dm:message-created, dm:message-updated, dm:message-deleted, dm:reaction-updated, dm:read-receipt, dm:block-updated)
"""

import logging
import secrets
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated, Literal

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    Query,
    Request,
    Response,
    UploadFile,
    status,
)
from fastapi import (
    Path as FastAPIPath,
)
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import func, or_
from sqlalchemy.orm import Session, joinedload, selectinload

from app.core.config import settings
from app.core.database import get_db
from app.core.rate_limit import rate_limiter
from app.core.storage import StorageBackend, validate_stored_filename
from app.models import (
    ConversationModel,
    ConversationParticipantModel,
    ConversationSettingsModel,
    DirectMessageModel,
    FriendshipModel,
    MessageAttachmentModel,
    MessageReactionModel,
    MessageReceiptModel,
    UserBlockModel,
    UserModel,
    UserPresenceModel,
    UserReportModel,
)
from app.realtime import hub

logger = logging.getLogger("loqui.dm.security")

SafeDmId = Annotated[str, FastAPIPath(min_length=1, max_length=80, pattern=r"^[A-Za-z0-9_-]+$")]

# Allowlist rigorosa de anexos DM: extensão -> (MIME permitido, categoria)
_ALLOWED_DM_ATTACHMENTS: dict[str, tuple[set[str], str]] = {
    ".png": ({"image/png"}, "image"),
    ".jpg": ({"image/jpeg"}, "image"),
    ".jpeg": ({"image/jpeg"}, "image"),
    ".webp": ({"image/webp"}, "image"),
    ".gif": ({"image/gif"}, "image"),
    ".mp4": ({"video/mp4"}, "video"),
    ".webm": ({"video/webm", "audio/webm"}, "video"),
    ".pdf": ({"application/pdf"}, "document"),
    ".txt": ({"text/plain"}, "document"),
    ".csv": ({"text/csv", "text/plain", "application/vnd.ms-excel"}, "document"),
    ".json": ({"application/json", "text/plain"}, "document"),
    ".zip": ({"application/zip", "application/x-zip-compressed"}, "document"),
    ".docx": (
        {"application/vnd.openxmlformats-officedocument.wordprocessingml.document"},
        "document",
    ),
}

_EXT_TO_RESPONSE_MIME: dict[str, str] = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
    ".mp4": "video/mp4",
    ".webm": "video/webm",
    ".pdf": "application/pdf",
    ".txt": "text/plain; charset=utf-8",
    ".csv": "text/csv; charset=utf-8",
    ".json": "application/json",
    ".zip": "application/zip",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}


def _now() -> datetime:
    return datetime.now(UTC)


def _pair_key(user_a: str, user_b: str) -> str:
    low, high = sorted([user_a, user_b])
    return f"{low}:{high}"


def _validate_attachment_magic(header: bytes, ext: str) -> bool:
    if ext == ".png":
        return header.startswith(b"\x89PNG\r\n\x1a\n")
    if ext in {".jpg", ".jpeg"}:
        return header.startswith(b"\xff\xd8\xff")
    if ext == ".gif":
        return header.startswith((b"GIF87a", b"GIF89a"))
    if ext == ".webp":
        return len(header) >= 12 and header[:4] == b"RIFF" and header[8:12] == b"WEBP"
    if ext == ".pdf":
        return header.startswith(b"%PDF-")
    if ext in {".zip", ".docx"}:
        return header.startswith((b"PK\x03\x04", b"PK\x05\x06"))
    if ext == ".mp4":
        return len(header) >= 12 and b"ftyp" in header[:16]
    if ext == ".webm":
        return header.startswith(b"\x1a\x45\xdf\xa3")
    if ext in {".txt", ".csv", ".json"}:
        return b"\x00" not in header
    return False


# --- Schemas Pydantic ---
class _SafeDmModel(BaseModel):
    @field_validator("*", mode="before")
    @classmethod
    def _reject_nulls(cls, value):
        if isinstance(value, str) and "\x00" in value:
            raise ValueError("Caracteres nulos não são permitidos.")
        return value


class DmConversationCreateRequest(_SafeDmModel):
    targetUserId: str | None = Field(default=None, min_length=1, max_length=64)
    username: str | None = Field(default=None, min_length=2, max_length=64)


class DmConversationSettingsPatchRequest(_SafeDmModel):
    archived: bool | None = None
    muted: bool | None = None


class DmMessageCreateRequest(_SafeDmModel):
    content: str = Field(default="", max_length=4000)
    replyToId: str | None = Field(default=None, max_length=64)
    attachmentIds: list[str] = Field(default_factory=list, max_length=5)
    clientMessageId: str | None = Field(default=None, min_length=4, max_length=64)


class DmMessageEditRequest(_SafeDmModel):
    content: str = Field(min_length=1, max_length=4000)


class DmReactionToggleRequest(_SafeDmModel):
    emoji: str = Field(min_length=1, max_length=16)


class DmReadRequest(_SafeDmModel):
    lastMessageId: str | None = Field(default=None, max_length=64)


class DmReportRequest(_SafeDmModel):
    reportedUserId: str = Field(min_length=1, max_length=64)
    conversationId: str | None = Field(default=None, max_length=64)
    reason: str = Field(min_length=5, max_length=500)


class DmPrivacyPatchRequest(_SafeDmModel):
    allowDmsFrom: Literal["everyone", "friends_only", "none"] | None = None
    readReceiptsEnabled: bool | None = None


# --- Helpers de serialização e autorização ---
def _resolve_presence(db: Session, user: UserModel) -> tuple[str, str | None]:
    if user.id in hub.user_sockets:
        effective = "idle" if user.status == "idle" else "online"
        return effective, None
    presence = db.query(UserPresenceModel).filter(UserPresenceModel.user_id == user.id).first()
    if presence and presence.last_seen_at:
        return "offline", presence.last_seen_at.isoformat()
    return "offline", None


def _is_blocked_between(db: Session, user_a: str, user_b: str) -> tuple[bool, bool]:
    rows = (
        db.query(UserBlockModel)
        .filter(
            or_(
                (UserBlockModel.blocker_id == user_a) & (UserBlockModel.blocked_id == user_b),
                (UserBlockModel.blocker_id == user_b) & (UserBlockModel.blocked_id == user_a),
            )
        )
        .all()
    )
    blocked_by_me = any(r.blocker_id == user_a for r in rows)
    blocked_by_partner = any(r.blocker_id == user_b for r in rows)
    return blocked_by_me, blocked_by_partner


def _are_mutual_friends(db: Session, user_a: str, user_b: str) -> bool:
    ab = (
        db.query(FriendshipModel.id)
        .filter(FriendshipModel.user_id == user_a, FriendshipModel.friend_id == user_b)
        .first()
    )
    if not ab:
        return False
    ba = (
        db.query(FriendshipModel.id)
        .filter(FriendshipModel.user_id == user_b, FriendshipModel.friend_id == user_a)
        .first()
    )
    return bool(ba)


def _check_dm_privacy(db: Session, sender_id: str, target_id: str) -> None:
    cfg = db.query(ConversationSettingsModel).filter(ConversationSettingsModel.user_id == target_id).first()
    policy = cfg.allow_dms_from if cfg else "everyone"
    if policy == "none":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Este usuário desativou o recebimento de mensagens diretas.",
        )
    if policy == "friends_only" and not _are_mutual_friends(db, sender_id, target_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Este usuário aceita mensagens diretas apenas de amigos.",
        )


def _serialize_dm_user(db: Session, u: UserModel) -> dict:
    status_val, last_seen = _resolve_presence(db, u)
    return {
        "id": u.id,
        "username": u.username,
        "displayName": u.display_name,
        "avatarUrl": u.avatar_url or "/loqui-logo.svg",
        "status": status_val,
        "lastSeenAt": last_seen,
        "customStatus": u.custom_status or "",
        "bio": u.bio or "",
        "bannerColor": u.banner_color or "#24113d",
    }


def _serialize_dm_attachment(att: MessageAttachmentModel) -> dict:
    return {
        "id": att.id,
        "filename": att.filename,
        "originalName": att.original_name,
        "mimeType": att.mime_type,
        "fileSize": att.file_size,
        "kind": att.kind,
        "url": att.url,
    }


def _serialize_dm_message(db: Session, m: DirectMessageModel, partner_id: str | None = None) -> dict:
    reply_preview = None
    if m.reply_to is not None:
        reply_preview = {
            "id": m.reply_to.id,
            "senderId": m.reply_to.sender_id,
            "senderName": m.reply_to.sender.display_name if m.reply_to.sender else "Usuário",
            "content": "Mensagem excluída" if m.reply_to.deleted else (m.reply_to.content[:140] or "Anexo"),
            "deleted": bool(m.reply_to.deleted),
        }

    # Agrupa reações por emoji
    grouped_reactions: dict[str, list[str]] = {}
    for r in m.reactions:
        grouped_reactions.setdefault(r.emoji, []).append(r.user_id)
    reactions_list = [
        {"emoji": emoji, "count": len(users), "userIds": users}
        for emoji, users in grouped_reactions.items()
    ]

    # Status de entrega/leitura
    receipt_status = "sent"
    if m.receipts:
        target_receipts = [r for r in m.receipts if (not partner_id or r.user_id == partner_id)]
        if any(r.status == "read" for r in target_receipts):
            receipt_status = "read"
        elif any(r.status == "delivered" for r in target_receipts):
            receipt_status = "delivered"

    return {
        "id": m.id,
        "conversationId": m.conversation_id,
        "senderId": m.sender_id,
        "sender": _serialize_dm_user(db, m.sender) if m.sender else None,
        "content": "" if m.deleted else m.content,
        "deleted": bool(m.deleted),
        "edited": bool(m.edited),
        "editedAt": m.edited_at.isoformat() if m.edited_at else None,
        "replyToId": m.reply_to_id,
        "replyTo": reply_preview,
        "attachments": [] if m.deleted else [_serialize_dm_attachment(a) for a in m.attachments],
        "reactions": [] if m.deleted else reactions_list,
        "receiptStatus": receipt_status,
        "createdAt": m.created_at.isoformat(),
    }


def _count_unread(db: Session, conv_id: str, participant: ConversationParticipantModel) -> int:
    q = db.query(func.count(DirectMessageModel.id)).filter(
        DirectMessageModel.conversation_id == conv_id,
        DirectMessageModel.sender_id != participant.user_id,
        DirectMessageModel.deleted.is_(False),
    )
    if participant.last_read_at is not None:
        q = q.filter(DirectMessageModel.created_at > participant.last_read_at)
    if participant.hidden_at is not None:
        q = q.filter(DirectMessageModel.created_at > participant.hidden_at)
    return int(q.scalar() or 0)


def _serialize_conversation(
    db: Session,
    conv: ConversationModel,
    me_part: ConversationParticipantModel,
    partner_user: UserModel,
) -> dict:
    blocked_by_me, blocked_by_partner = _is_blocked_between(db, me_part.user_id, partner_user.id)
    return {
        "id": conv.id,
        "partner": _serialize_dm_user(db, partner_user),
        "lastMessageAt": conv.last_message_at.isoformat() if conv.last_message_at else conv.created_at.isoformat(),
        "lastMessagePreview": conv.last_message_preview or "",
        "unreadCount": _count_unread(db, conv.id, me_part),
        "archived": bool(me_part.archived),
        "muted": bool(me_part.muted),
        "blockedByMe": blocked_by_me,
        "blockedByPartner": blocked_by_partner,
        "lastReadMessageId": me_part.last_read_message_id,
    }


def _get_participant_or_403(
    db: Session, conversation_id: str, user_id: str
) -> tuple[ConversationModel, ConversationParticipantModel, ConversationParticipantModel]:
    conv = (
        db.query(ConversationModel)
        .options(selectinload(ConversationModel.participants).joinedload(ConversationParticipantModel.user))
        .filter(ConversationModel.id == conversation_id)
        .first()
    )
    if not conv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversa não encontrada.")

    me_part = next((p for p in conv.participants if p.user_id == user_id), None)
    if not me_part:
        logger.warning("[DM SECURITY] Tentativa de acesso IDOR à conversa=%s por user=%s", conversation_id, user_id)
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Você não participa desta conversa.")

    partner_part = next((p for p in conv.participants if p.user_id != user_id), None)
    if not partner_part or not partner_part.user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Participante da conversa não encontrado.")
    return conv, me_part, partner_part


def create_dm_router(
    get_current_user: Callable,
    get_client_ip: Callable[[Request], str],
    storage_backend: StorageBackend,
) -> APIRouter:
    router = APIRouter(prefix=f"{settings.API_V1_STR}/dm", tags=["Direct Messages"])

    @router.get("/conversations")
    def list_conversations(
        q: str = Query(default="", max_length=80),
        archived: bool = Query(default=False),
        current_user: UserModel = Depends(get_current_user),
        db: Session = Depends(get_db),
    ):
        my_parts = (
            db.query(ConversationParticipantModel)
            .options(
                joinedload(ConversationParticipantModel.conversation)
                .selectinload(ConversationModel.participants)
                .joinedload(ConversationParticipantModel.user)
            )
            .filter(
                ConversationParticipantModel.user_id == current_user.id,
                ConversationParticipantModel.archived.is_(archived),
            )
            .all()
        )
        term = q.strip().lower().lstrip("@")
        items: list[dict] = []
        for part in my_parts:
            conv = part.conversation
            if not conv:
                continue
            # Se o usuário ocultou a conversa e nenhuma mensagem mais nova chegou, não lista
            if part.hidden_at is not None and conv.last_message_at <= part.hidden_at:
                continue
            partner_part = next((p for p in conv.participants if p.user_id != current_user.id), None)
            if not partner_part or not partner_part.user:
                continue
            if term:
                u = partner_part.user
                if term not in u.username.lower() and term not in u.display_name.lower():
                    continue
            items.append(_serialize_conversation(db, conv, part, partner_part.user))

        items.sort(key=lambda item: item["lastMessageAt"], reverse=True)
        return items

    @router.post("/conversations", status_code=201)
    def get_or_create_conversation(
        req: DmConversationCreateRequest,
        request: Request,
        current_user: UserModel = Depends(get_current_user),
        db: Session = Depends(get_db),
    ):
        rate_limiter.check(
            f"dm_conv:{current_user.id}:{get_client_ip(request)}",
            settings.API_WRITE_RATE_LIMIT_MAX,
            settings.AUTH_RATE_LIMIT_WINDOW_SECONDS,
        )
        target: UserModel | None = None
        if req.targetUserId:
            target = db.query(UserModel).filter(UserModel.id == req.targetUserId.strip()).first()
        elif req.username:
            clean_u = req.username.strip().lower().lstrip("@")
            target = db.query(UserModel).filter(UserModel.username == clean_u).first()

        if not target or target.id == current_user.id:
            raise HTTPException(status_code=404, detail="Usuário de destino não encontrado.")

        blocked_by_me, blocked_by_partner = _is_blocked_between(db, current_user.id, target.id)
        if blocked_by_me or blocked_by_partner:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Não é possível iniciar conversa devido a bloqueio entre os usuários.",
            )

        key = _pair_key(current_user.id, target.id)
        conv = (
            db.query(ConversationModel)
            .options(selectinload(ConversationModel.participants).joinedload(ConversationParticipantModel.user))
            .filter(ConversationModel.pair_key == key)
            .first()
        )
        if not conv:
            _check_dm_privacy(db, current_user.id, target.id)
            now = _now()
            conv = ConversationModel(pair_key=key, last_message_at=now, last_message_preview="")
            db.add(conv)
            db.flush()
            me_part = ConversationParticipantModel(conversation_id=conv.id, user_id=current_user.id)
            partner_part = ConversationParticipantModel(conversation_id=conv.id, user_id=target.id)
            db.add_all([me_part, partner_part])
            db.commit()
            db.refresh(conv)
            db.refresh(me_part)
        else:
            me_part = next((p for p in conv.participants if p.user_id == current_user.id), None)
            if not me_part:
                me_part = ConversationParticipantModel(conversation_id=conv.id, user_id=current_user.id)
                db.add(me_part)
            # Reexibe conversa caso o usuário tenha excluído localmente antes
            if me_part.hidden_at is not None or me_part.archived:
                me_part.hidden_at = None
                me_part.archived = False
            db.commit()

        return _serialize_conversation(db, conv, me_part, target)

    @router.patch("/conversations/{conversation_id}/settings")
    def update_conversation_settings(
        conversation_id: SafeDmId,
        req: DmConversationSettingsPatchRequest,
        current_user: UserModel = Depends(get_current_user),
        db: Session = Depends(get_db),
    ):
        conv, me_part, partner_part = _get_participant_or_403(db, conversation_id, current_user.id)
        if req.archived is not None:
            me_part.archived = req.archived
        if req.muted is not None:
            me_part.muted = req.muted
        db.commit()
        return _serialize_conversation(db, conv, me_part, partner_part.user)

    @router.delete("/conversations/{conversation_id}")
    def hide_conversation_for_self(
        conversation_id: SafeDmId,
        current_user: UserModel = Depends(get_current_user),
        db: Session = Depends(get_db),
    ):
        """Remove a conversa apenas da lista do usuário atual sem apagar o histórico do outro participante."""
        _conv, me_part, _partner = _get_participant_or_403(db, conversation_id, current_user.id)
        me_part.hidden_at = _now()
        me_part.archived = False
        db.commit()
        return {"hidden": True, "conversationId": conversation_id}

    @router.get("/conversations/{conversation_id}/messages")
    def list_conversation_messages(
        conversation_id: SafeDmId,
        before: str | None = Query(default=None, max_length=64),
        limit: int = Query(default=30, ge=1, le=100),
        current_user: UserModel = Depends(get_current_user),
        db: Session = Depends(get_db),
    ):
        _conv, me_part, partner_part = _get_participant_or_403(db, conversation_id, current_user.id)

        q = (
            db.query(DirectMessageModel)
            .options(
                joinedload(DirectMessageModel.sender),
                joinedload(DirectMessageModel.reply_to).joinedload(DirectMessageModel.sender),
                selectinload(DirectMessageModel.attachments),
                selectinload(DirectMessageModel.reactions),
                selectinload(DirectMessageModel.receipts),
            )
            .filter(DirectMessageModel.conversation_id == conversation_id)
        )
        if me_part.hidden_at is not None:
            q = q.filter(DirectMessageModel.created_at > me_part.hidden_at)

        if before:
            cursor_msg = (
                db.query(DirectMessageModel)
                .filter(DirectMessageModel.id == before, DirectMessageModel.conversation_id == conversation_id)
                .first()
            )
            if cursor_msg:
                q = q.filter(DirectMessageModel.created_at < cursor_msg.created_at)

        rows = q.order_by(DirectMessageModel.created_at.desc()).limit(limit + 1).all()
        has_more = len(rows) > limit
        page_rows = list(reversed(rows[:limit]))
        next_cursor = page_rows[0].id if has_more and page_rows else None

        return {
            "messages": [_serialize_dm_message(db, m, partner_part.user_id) for m in page_rows],
            "hasMore": has_more,
            "nextCursor": next_cursor,
        }

    @router.post("/conversations/{conversation_id}/messages", status_code=201)
    async def send_dm_message(
        conversation_id: SafeDmId,
        req: DmMessageCreateRequest,
        request: Request,
        current_user: UserModel = Depends(get_current_user),
        db: Session = Depends(get_db),
    ):
        rate_limiter.check(
            f"dm_msg:{current_user.id}:{get_client_ip(request)}",
            settings.API_WRITE_RATE_LIMIT_MAX,
            settings.AUTH_RATE_LIMIT_WINDOW_SECONDS,
        )
        conv, me_part, partner_part = _get_participant_or_403(db, conversation_id, current_user.id)

        blocked_by_me, blocked_by_partner = _is_blocked_between(db, current_user.id, partner_part.user_id)
        if blocked_by_me:
            raise HTTPException(status_code=403, detail="Você bloqueou este usuário. Desbloqueie para enviar mensagens.")
        if blocked_by_partner:
            raise HTTPException(status_code=403, detail="Não é possível enviar mensagens para este usuário.")

        _check_dm_privacy(db, current_user.id, partner_part.user_id)

        clean_content = req.content.strip()
        if not clean_content and not req.attachmentIds:
            raise HTTPException(status_code=400, detail="A mensagem não pode estar vazia.")

        # Idempotência: se o mesmo clientMessageId (ou header Idempotency-Key) já foi persistido, retorna sem duplicar
        idempotency_key = (req.clientMessageId or request.headers.get("idempotency-key") or "").strip()[:64] or None
        if idempotency_key:
            existing_msg = (
                db.query(DirectMessageModel)
                .options(
                    joinedload(DirectMessageModel.sender),
                    joinedload(DirectMessageModel.reply_to).joinedload(DirectMessageModel.sender),
                    selectinload(DirectMessageModel.attachments),
                    selectinload(DirectMessageModel.reactions),
                    selectinload(DirectMessageModel.receipts),
                )
                .filter(
                    DirectMessageModel.conversation_id == conversation_id,
                    DirectMessageModel.sender_id == current_user.id,
                    DirectMessageModel.client_message_id == idempotency_key,
                )
                .first()
            )
            if existing_msg:
                return _serialize_dm_message(db, existing_msg, partner_part.user_id)

        reply_to_id: str | None = None
        if req.replyToId:
            ref = (
                db.query(DirectMessageModel)
                .filter(
                    DirectMessageModel.id == req.replyToId,
                    DirectMessageModel.conversation_id == conversation_id,
                )
                .first()
            )
            if not ref:
                raise HTTPException(status_code=404, detail="Mensagem respondida não encontrada nesta conversa.")
            reply_to_id = ref.id

        attachments: list[MessageAttachmentModel] = []
        if req.attachmentIds:
            attachments = (
                db.query(MessageAttachmentModel)
                .filter(
                    MessageAttachmentModel.id.in_(req.attachmentIds),
                    MessageAttachmentModel.uploader_id == current_user.id,
                    MessageAttachmentModel.message_id.is_(None),
                )
                .all()
            )
            if len(attachments) != len(set(req.attachmentIds)):
                raise HTTPException(status_code=400, detail="Um ou mais anexos são inválidos ou já foram utilizados.")

        now = _now()
        msg = DirectMessageModel(
            conversation_id=conversation_id,
            sender_id=current_user.id,
            client_message_id=idempotency_key,
            content=clean_content,
            reply_to_id=reply_to_id,
            created_at=now,
        )
        db.add(msg)
        db.flush()

        for att in attachments:
            att.message_id = msg.id

        # Recibo inicial 'delivered' se o destinatário estiver online no WebSocket
        if partner_part.user_id in hub.user_sockets:
            db.add(
                MessageReceiptModel(
                    message_id=msg.id,
                    user_id=partner_part.user_id,
                    status="delivered",
                    updated_at=now,
                )
            )

        preview_text = clean_content[:140] if clean_content else (
            f"📎 {attachments[0].original_name}" if attachments else ""
        )
        conv.last_message_at = now
        conv.last_message_preview = preview_text
        # Reexibe a conversa se qualquer participante a ocultou antes
        me_part.hidden_at = None
        me_part.last_read_message_id = msg.id
        me_part.last_read_at = now
        partner_part.hidden_at = None
        if partner_part.archived:
            partner_part.archived = False
        db.commit()

        loaded = (
            db.query(DirectMessageModel)
            .options(
                joinedload(DirectMessageModel.sender),
                joinedload(DirectMessageModel.reply_to).joinedload(DirectMessageModel.sender),
                selectinload(DirectMessageModel.attachments),
                selectinload(DirectMessageModel.reactions),
                selectinload(DirectMessageModel.receipts),
            )
            .filter(DirectMessageModel.id == msg.id)
            .first()
        )
        serialized = _serialize_dm_message(db, loaded, partner_part.user_id)

        await hub.send_to_users(
            {current_user.id, partner_part.user_id},
            {
                "type": "dm:message-created",
                "conversationId": conversation_id,
                "message": serialized,
            },
        )
        return serialized

    @router.patch("/messages/{message_id}")
    async def edit_dm_message(
        message_id: SafeDmId,
        req: DmMessageEditRequest,
        current_user: UserModel = Depends(get_current_user),
        db: Session = Depends(get_db),
    ):
        msg = (
            db.query(DirectMessageModel)
            .options(
                joinedload(DirectMessageModel.sender),
                joinedload(DirectMessageModel.reply_to).joinedload(DirectMessageModel.sender),
                selectinload(DirectMessageModel.attachments),
                selectinload(DirectMessageModel.reactions),
                selectinload(DirectMessageModel.receipts),
            )
            .filter(DirectMessageModel.id == message_id)
            .first()
        )
        if not msg:
            raise HTTPException(status_code=404, detail="Mensagem não encontrada.")
        if msg.sender_id != current_user.id:
            raise HTTPException(status_code=403, detail="Você só pode editar suas próprias mensagens.")
        if msg.deleted:
            raise HTTPException(status_code=400, detail="Não é possível editar uma mensagem excluída.")

        conv, _me, partner_part = _get_participant_or_403(db, msg.conversation_id, current_user.id)
        msg.content = req.content.strip()
        msg.edited = True
        msg.edited_at = _now()
        conv.last_message_preview = msg.content[:140]
        db.commit()
        db.refresh(msg)

        serialized = _serialize_dm_message(db, msg, partner_part.user_id)
        await hub.send_to_users(
            {current_user.id, partner_part.user_id},
            {"type": "dm:message-updated", "conversationId": msg.conversation_id, "message": serialized},
        )
        return serialized

    @router.delete("/messages/{message_id}")
    async def delete_dm_message(
        message_id: SafeDmId,
        current_user: UserModel = Depends(get_current_user),
        db: Session = Depends(get_db),
    ):
        msg = db.query(DirectMessageModel).filter(DirectMessageModel.id == message_id).first()
        if not msg:
            raise HTTPException(status_code=404, detail="Mensagem não encontrada.")
        if msg.sender_id != current_user.id:
            raise HTTPException(status_code=403, detail="Você só pode excluir suas próprias mensagens.")

        _conv, _me, partner_part = _get_participant_or_403(db, msg.conversation_id, current_user.id)
        msg.deleted = True
        msg.content = ""
        db.commit()

        await hub.send_to_users(
            {current_user.id, partner_part.user_id},
            {"type": "dm:message-deleted", "conversationId": msg.conversation_id, "messageId": message_id},
        )
        return {"deleted": True, "messageId": message_id}

    @router.post("/messages/{message_id}/reactions")
    async def toggle_dm_reaction(
        message_id: SafeDmId,
        req: DmReactionToggleRequest,
        current_user: UserModel = Depends(get_current_user),
        db: Session = Depends(get_db),
    ):
        msg = db.query(DirectMessageModel).filter(DirectMessageModel.id == message_id).first()
        if not msg or msg.deleted:
            raise HTTPException(status_code=404, detail="Mensagem não encontrada.")
        _conv, _me, partner_part = _get_participant_or_403(db, msg.conversation_id, current_user.id)

        emoji = req.emoji.strip()
        existing = (
            db.query(MessageReactionModel)
            .filter(
                MessageReactionModel.message_id == message_id,
                MessageReactionModel.user_id == current_user.id,
                MessageReactionModel.emoji == emoji,
            )
            .first()
        )
        if existing:
            db.delete(existing)
        else:
            db.add(MessageReactionModel(message_id=message_id, user_id=current_user.id, emoji=emoji))
        db.commit()

        all_reactions = db.query(MessageReactionModel).filter(MessageReactionModel.message_id == message_id).all()
        grouped: dict[str, list[str]] = {}
        for r in all_reactions:
            grouped.setdefault(r.emoji, []).append(r.user_id)
        reactions_payload = [{"emoji": e, "count": len(u), "userIds": u} for e, u in grouped.items()]

        await hub.send_to_users(
            {current_user.id, partner_part.user_id},
            {
                "type": "dm:reaction-updated",
                "conversationId": msg.conversation_id,
                "messageId": message_id,
                "reactions": reactions_payload,
            },
        )
        return {"messageId": message_id, "reactions": reactions_payload}

    @router.post("/conversations/{conversation_id}/read")
    async def mark_conversation_read(
        conversation_id: SafeDmId,
        req: DmReadRequest | None = None,
        current_user: UserModel = Depends(get_current_user),
        db: Session = Depends(get_db),
    ):
        _conv, me_part, partner_part = _get_participant_or_403(db, conversation_id, current_user.id)
        now = _now()

        unread_msgs = (
            db.query(DirectMessageModel)
            .filter(
                DirectMessageModel.conversation_id == conversation_id,
                DirectMessageModel.sender_id != current_user.id,
                DirectMessageModel.deleted.is_(False),
            )
            .order_by(DirectMessageModel.created_at.desc())
            .limit(100)
            .all()
        )

        last_id = (req.lastMessageId if req and req.lastMessageId else None) or (
            unread_msgs[0].id if unread_msgs else me_part.last_read_message_id
        )
        me_part.last_read_message_id = last_id
        me_part.last_read_at = now

        # Respeita configuração de recibo de leitura do usuário
        privacy = db.query(ConversationSettingsModel).filter(ConversationSettingsModel.user_id == current_user.id).first()
        send_receipts = privacy.read_receipts_enabled if privacy else True

        read_ids: list[str] = []
        if send_receipts and unread_msgs:
            msg_ids = [m.id for m in unread_msgs]
            existing_receipts = {
                r.message_id: r
                for r in db.query(MessageReceiptModel)
                .filter(MessageReceiptModel.message_id.in_(msg_ids), MessageReceiptModel.user_id == current_user.id)
                .all()
            }
            for m_id in msg_ids:
                rec = existing_receipts.get(m_id)
                if rec:
                    if rec.status != "read":
                        rec.status = "read"
                        rec.updated_at = now
                        read_ids.append(m_id)
                else:
                    db.add(MessageReceiptModel(message_id=m_id, user_id=current_user.id, status="read", updated_at=now))
                    read_ids.append(m_id)

        db.commit()

        if send_receipts and read_ids:
            await hub.send_to_user(
                partner_part.user_id,
                {
                    "type": "dm:read-receipt",
                    "conversationId": conversation_id,
                    "readerId": current_user.id,
                    "messageIds": read_ids,
                    "lastReadMessageId": last_id,
                    "readAt": now.isoformat(),
                },
            )
        return {"conversationId": conversation_id, "lastReadMessageId": last_id, "markedCount": len(read_ids)}

    @router.post("/attachments", status_code=201)
    async def upload_dm_attachment(
        request: Request,
        file: UploadFile = File(...),
        current_user: UserModel = Depends(get_current_user),
        db: Session = Depends(get_db),
    ):
        rate_limiter.check(
            f"dm_upload:{current_user.id}:{get_client_ip(request)}",
            settings.UPLOAD_RATE_LIMIT_MAX,
            settings.AUTH_RATE_LIMIT_WINDOW_SECONDS,
        )
        original_name = Path(file.filename or "arquivo").name[:200]
        ext = Path(original_name).suffix.lower()
        if ext not in _ALLOWED_DM_ATTACHMENTS:
            raise HTTPException(
                status_code=400,
                detail="Formato não suportado. Use PNG, JPG, WEBP, GIF, MP4, WEBM, PDF, TXT, CSV, JSON, ZIP ou DOCX.",
            )
        allowed_mimes, kind = _ALLOWED_DM_ATTACHMENTS[ext]
        content_type = (file.content_type or "").split(";")[0].strip().lower()
        if content_type and content_type not in allowed_mimes and content_type != "application/octet-stream":
            raise HTTPException(status_code=400, detail="Tipo MIME incompatível com a extensão do arquivo.")

        data = await file.read(settings.MAX_DM_ATTACHMENT_BYTES + 1)
        if not data:
            raise HTTPException(status_code=400, detail="Arquivo vazio.")
        if len(data) > settings.MAX_DM_ATTACHMENT_BYTES:
            limit_mb = settings.MAX_DM_ATTACHMENT_BYTES // (1024 * 1024)
            raise HTTPException(status_code=413, detail=f"Arquivo excede o limite máximo de {limit_mb} MB.")

        if not _validate_attachment_magic(data[:16], ext):
            raise HTTPException(status_code=400, detail="Conteúdo do arquivo não corresponde ao formato informado.")

        stored_name = f"{secrets.token_hex(16)}{ext}"
        response_mime = _EXT_TO_RESPONSE_MIME[ext]
        storage_backend.save(stored_name, data, response_mime)

        att = MessageAttachmentModel(
            uploader_id=current_user.id,
            filename=stored_name,
            original_name=original_name,
            mime_type=response_mime,
            file_size=len(data),
            kind=kind,
            url=f"{settings.API_V1_STR}/dm/attachments/{stored_name}",
        )
        db.add(att)
        db.commit()
        db.refresh(att)
        return _serialize_dm_attachment(att)

    @router.get("/attachments/{filename}")
    def get_dm_attachment(
        filename: str,
        current_user: UserModel = Depends(get_current_user),
        db: Session = Depends(get_db),
    ):
        try:
            safe_name = validate_stored_filename(filename)
        except ValueError:
            raise HTTPException(status_code=400, detail="Nome de arquivo inválido.") from None

        att = (
            db.query(MessageAttachmentModel)
            .options(joinedload(MessageAttachmentModel.message))
            .filter(MessageAttachmentModel.filename == safe_name)
            .first()
        )
        if not att:
            raise HTTPException(status_code=404, detail="Anexo não encontrado.")

        # Autorização estrita: apenas uploader ou participante da conversa da mensagem
        authorized = att.uploader_id == current_user.id
        if not authorized and att.message_id and att.message:
            part = (
                db.query(ConversationParticipantModel.id)
                .filter(
                    ConversationParticipantModel.conversation_id == att.message.conversation_id,
                    ConversationParticipantModel.user_id == current_user.id,
                )
                .first()
            )
            authorized = bool(part)

        if not authorized:
            logger.warning("[DM SECURITY] Acesso negado ao anexo=%s por user=%s", safe_name, current_user.id)
            raise HTTPException(status_code=403, detail="Você não tem permissão para acessar este anexo.")

        payload = storage_backend.read(safe_name)
        if payload is None:
            raise HTTPException(status_code=404, detail="Arquivo não encontrado no storage.")

        ext = Path(safe_name).suffix.lower()
        disposition = "inline" if att.kind in ("image", "video") else f'attachment; filename="{att.original_name}"'
        return Response(
            content=payload,
            media_type=_EXT_TO_RESPONSE_MIME.get(ext, "application/octet-stream"),
            headers={
                "Content-Disposition": disposition,
                "X-Content-Type-Options": "nosniff",
                "Content-Security-Policy": "default-src 'none'",
                "Cache-Control": "private, max-age=300",
            },
        )

    @router.get("/blocks")
    def list_blocks(current_user: UserModel = Depends(get_current_user), db: Session = Depends(get_db)):
        rows = db.query(UserBlockModel).filter(UserBlockModel.blocker_id == current_user.id).all()
        ids = [r.blocked_id for r in rows]
        users = db.query(UserModel).filter(UserModel.id.in_(ids)).all() if ids else []
        return [_serialize_dm_user(db, u) for u in users]

    @router.post("/blocks/{target_user_id}", status_code=201)
    async def block_user(
        target_user_id: SafeDmId,
        current_user: UserModel = Depends(get_current_user),
        db: Session = Depends(get_db),
    ):
        if target_user_id == current_user.id:
            raise HTTPException(status_code=400, detail="Você não pode bloquear a si mesmo.")
        target = db.query(UserModel).filter(UserModel.id == target_user_id).first()
        if not target:
            raise HTTPException(status_code=404, detail="Usuário não encontrado.")

        exists = (
            db.query(UserBlockModel)
            .filter(UserBlockModel.blocker_id == current_user.id, UserBlockModel.blocked_id == target_user_id)
            .first()
        )
        if not exists:
            db.add(UserBlockModel(blocker_id=current_user.id, blocked_id=target_user_id))
            db.commit()
            logger.info("[DM SECURITY] user=%s bloqueou user=%s", current_user.id, target_user_id)

        await hub.send_to_users(
            {current_user.id, target_user_id},
            {"type": "dm:block-updated", "blockerId": current_user.id, "blockedId": target_user_id, "blocked": True},
        )
        return {"blocked": True, "userId": target_user_id}

    @router.delete("/blocks/{target_user_id}")
    async def unblock_user(
        target_user_id: SafeDmId,
        current_user: UserModel = Depends(get_current_user),
        db: Session = Depends(get_db),
    ):
        db.query(UserBlockModel).filter(
            UserBlockModel.blocker_id == current_user.id, UserBlockModel.blocked_id == target_user_id
        ).delete()
        db.commit()
        logger.info("[DM SECURITY] user=%s desbloqueou user=%s", current_user.id, target_user_id)
        await hub.send_to_users(
            {current_user.id, target_user_id},
            {"type": "dm:block-updated", "blockerId": current_user.id, "blockedId": target_user_id, "blocked": False},
        )
        return {"blocked": False, "userId": target_user_id}

    @router.post("/reports", status_code=201)
    def report_user(
        req: DmReportRequest,
        request: Request,
        current_user: UserModel = Depends(get_current_user),
        db: Session = Depends(get_db),
    ):
        rate_limiter.check(
            f"dm_report:{current_user.id}:{get_client_ip(request)}",
            10,
            300,
        )
        if req.reportedUserId == current_user.id:
            raise HTTPException(status_code=400, detail="Não é possível denunciar a própria conta.")
        target = db.query(UserModel).filter(UserModel.id == req.reportedUserId).first()
        if not target:
            raise HTTPException(status_code=404, detail="Usuário não encontrado.")

        rep = UserReportModel(
            reporter_id=current_user.id,
            reported_user_id=target.id,
            conversation_id=req.conversationId,
            reason=req.reason.strip(),
        )
        db.add(rep)
        db.commit()
        logger.warning(
            "[DM SECURITY] Denúncia registrada id=%s reporter=%s reported=%s",
            rep.id,
            current_user.id,
            target.id,
        )
        return {"reported": True, "reportId": rep.id}

    @router.get("/privacy")
    def get_dm_privacy(current_user: UserModel = Depends(get_current_user), db: Session = Depends(get_db)):
        cfg = db.query(ConversationSettingsModel).filter(ConversationSettingsModel.user_id == current_user.id).first()
        return {
            "allowDmsFrom": cfg.allow_dms_from if cfg else "everyone",
            "readReceiptsEnabled": cfg.read_receipts_enabled if cfg else True,
        }

    @router.patch("/privacy")
    def update_dm_privacy(
        req: DmPrivacyPatchRequest,
        current_user: UserModel = Depends(get_current_user),
        db: Session = Depends(get_db),
    ):
        cfg = db.query(ConversationSettingsModel).filter(ConversationSettingsModel.user_id == current_user.id).first()
        if not cfg:
            cfg = ConversationSettingsModel(user_id=current_user.id)
            db.add(cfg)
        if req.allowDmsFrom is not None:
            cfg.allow_dms_from = req.allowDmsFrom
        if req.readReceiptsEnabled is not None:
            cfg.read_receipts_enabled = req.readReceiptsEnabled
        cfg.updated_at = _now()
        db.commit()
        return {
            "allowDmsFrom": cfg.allow_dms_from,
            "readReceiptsEnabled": cfg.read_receipts_enabled,
        }

    def _require_admin(user: UserModel) -> None:
        if user.role not in ("founder", "admin"):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Acesso restrito à equipe de moderação.",
            )

    @router.get("/admin/reports")
    def list_admin_reports(
        limit: int = Query(default=50, ge=1, le=200),
        current_user: UserModel = Depends(get_current_user),
        db: Session = Depends(get_db),
    ):
        _require_admin(current_user)
        reports = db.query(UserReportModel).order_by(UserReportModel.created_at.desc()).limit(limit).all()
        user_ids = {r.reporter_id for r in reports} | {r.reported_user_id for r in reports}
        users_map = (
            {u.id: u for u in db.query(UserModel).filter(UserModel.id.in_(user_ids)).all()} if user_ids else {}
        )
        items = []
        for rep in reports:
            reporter = users_map.get(rep.reporter_id)
            reported = users_map.get(rep.reported_user_id)
            items.append(
                {
                    "id": rep.id,
                    "conversationId": rep.conversation_id,
                    "reason": rep.reason,
                    "createdAt": rep.created_at.isoformat(),
                    "reporter": {
                        "id": rep.reporter_id,
                        "username": reporter.username if reporter else "desconhecido",
                        "displayName": reporter.display_name if reporter else "Usuário removido",
                    },
                    "reportedUser": {
                        "id": rep.reported_user_id,
                        "username": reported.username if reported else "desconhecido",
                        "displayName": reported.display_name if reported else "Usuário removido",
                    },
                }
            )
        return items

    @router.delete("/admin/reports/{report_id}")
    def resolve_admin_report(
        report_id: SafeDmId,
        current_user: UserModel = Depends(get_current_user),
        db: Session = Depends(get_db),
    ):
        _require_admin(current_user)
        rep = db.query(UserReportModel).filter(UserReportModel.id == report_id).first()
        if not rep:
            raise HTTPException(status_code=404, detail="Denúncia não encontrada.")
        db.delete(rep)
        db.commit()
        logger.info("[DM MODERATION] Denúncia %s resolvida por admin=%s", report_id, current_user.id)
        return {"resolved": True, "reportId": report_id}

    return router
