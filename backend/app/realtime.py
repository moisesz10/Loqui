"""Hub WebSocket em tempo real do Loqui.

Gerencia:
- Presença online/offline de usuários
- Broadcast autorizado de mensagens de chat, edições, exclusões e tópicos da Comunidade
- Event IDs únicos para idempotência/deduplicação no cliente
- Encerramento imediato de sockets ativos quando uma sessão é revogada
- Sinalização WebRTC (voice:join, voice:leave, voice:offer, voice:answer, voice:ice)
"""

import asyncio
import json
import logging
from uuid import uuid4

from fastapi import WebSocket

logger = logging.getLogger("loqui.realtime")
REDIS_REALTIME_CHANNEL = "loqui:realtime:events"


def _with_event_id(event: dict) -> dict:
    if "eventId" in event:
        return event
    return {**event, "eventId": uuid4().hex}


class RealtimeHub:
    def __init__(self) -> None:
        # Identificador único desta instância para evitar loop de eco no Redis Pub/Sub
        self.instance_id: str = uuid4().hex
        # user_id -> set de WebSockets ativos (suporta múltiplas abas/dispositivos)
        self.user_sockets: dict[str, set[WebSocket]] = {}
        # voice_channel_id -> { user_id: { userId, displayName, avatarUrl } }
        self.voice_rooms: dict[str, dict[str, dict]] = {}
        self._redis_url: str | None = None
        self._redis_pub = None
        self._redis_sub = None
        self._pubsub_task: asyncio.Task | None = None

    async def start_redis_bridge(self, redis_url: str | None) -> None:
        """Ativa distribuição multi-instância via Redis Pub/Sub com clientes separados (pub/sub) e reconexão."""
        if not redis_url or self._pubsub_task is not None:
            return
        self._redis_url = redis_url
        try:
            import redis.asyncio as aioredis

            self._redis_pub = aioredis.from_url(
                redis_url,
                decode_responses=True,
                socket_connect_timeout=2,
                socket_timeout=3,
                health_check_interval=30,
            )
            await self._redis_pub.ping()
            self._pubsub_task = asyncio.create_task(self._listen_redis_loop())
            logger.info("[LOQUI REALTIME] Redis Pub/Sub ativo (instance=%s)", self.instance_id[:8])
        except Exception as exc:
            logger.warning("[LOQUI REALTIME] Redis Pub/Sub indisponível (%s); mantendo entrega local.", type(exc).__name__)
            self._redis_pub = None

    async def stop_redis_bridge(self) -> None:
        if self._pubsub_task:
            self._pubsub_task.cancel()
            try:
                await self._pubsub_task
            except asyncio.CancelledError:
                pass
            self._pubsub_task = None
        for client_attr in ("_redis_sub", "_redis_pub"):
            client = getattr(self, client_attr, None)
            if client:
                try:
                    await client.aclose()
                except Exception:
                    pass
                setattr(self, client_attr, None)

    async def _publish_cluster(
        self,
        *,
        scope: str,
        event: dict,
        target_user_ids: set[str] | None = None,
        exclude_user: str | None = None,
    ) -> None:
        if not self._redis_pub:
            return
        envelope = {
            "origin": self.instance_id,
            "scope": scope,
            "targetUserIds": sorted(target_user_ids) if target_user_ids is not None else None,
            "excludeUser": exclude_user,
            "event": event,
        }
        try:
            await self._redis_pub.publish(REDIS_REALTIME_CHANNEL, json.dumps(envelope))
        except Exception as exc:
            logger.warning("[LOQUI REALTIME] Falha ao publicar no Redis Pub/Sub (%s).", type(exc).__name__)

    async def _listen_redis_loop(self) -> None:
        if not self._redis_url:
            return
        import redis.asyncio as aioredis

        while True:
            pubsub = None
            try:
                # Cliente dedicado para Pub/Sub SEM socket_timeout (listen fica bloqueado aguardando eventos)
                self._redis_sub = aioredis.from_url(
                    self._redis_url,
                    decode_responses=True,
                    socket_connect_timeout=3,
                    socket_timeout=None,
                    health_check_interval=30,
                )
                pubsub = self._redis_sub.pubsub()
                await pubsub.subscribe(REDIS_REALTIME_CHANNEL)
                async for message in pubsub.listen():
                    if message.get("type") != "message":
                        continue
                    try:
                        envelope = json.loads(message["data"])
                    except Exception:
                        continue
                    if not isinstance(envelope, dict) or envelope.get("origin") == self.instance_id:
                        continue
                    event = envelope.get("event")
                    if not isinstance(event, dict):
                        continue
                    scope = envelope.get("scope")
                    exclude_user = envelope.get("excludeUser")
                    if scope == "broadcast":
                        await self._deliver_local_broadcast(event, exclude_user=exclude_user)
                    elif scope == "users":
                        targets = set(envelope.get("targetUserIds") or [])
                        await self._deliver_local_users(targets, event, exclude_user=exclude_user)
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                logger.warning(
                    "[LOQUI REALTIME] Loop Redis Pub/Sub interrompido (%s); reconectando em 2s.",
                    type(exc).__name__,
                )
                await asyncio.sleep(2)
            finally:
                if pubsub is not None:
                    try:
                        await pubsub.unsubscribe(REDIS_REALTIME_CHANNEL)
                        await pubsub.aclose()
                    except Exception:
                        pass
                if self._redis_sub is not None:
                    try:
                        await self._redis_sub.aclose()
                    except Exception:
                        pass
                    self._redis_sub = None

    async def connect(self, user_id: str, ws: WebSocket) -> None:
        await ws.accept()
        self.user_sockets.setdefault(user_id, set()).add(ws)
        await self.broadcast({"type": "presence:update", "userId": user_id, "status": "online"})

    async def disconnect(self, user_id: str, ws: WebSocket) -> None:
        sockets = self.user_sockets.get(user_id)
        if sockets:
            sockets.discard(ws)
            if not sockets:
                self.user_sockets.pop(user_id, None)
                # Remove de qualquer sala de voz ativa e notifica apenas os pares daquela sala
                for ch_id in list(self.voice_rooms.keys()):
                    room = self.voice_rooms[ch_id]
                    if user_id in room:
                        room.pop(user_id, None)
                        if not room:
                            self.voice_rooms.pop(ch_id, None)
                        else:
                            await self.send_to_users(
                                set(room.keys()),
                                {"type": "voice:user-left", "channelId": ch_id, "userId": user_id},
                            )
                await self.broadcast({"type": "presence:update", "userId": user_id, "status": "offline"})

    async def disconnect_user(self, user_id: str, code: int = 4401, reason: str = "Session revoked") -> int:
        """Fecha imediatamente todos os WebSockets ativos de um usuário (ex.: após logout/revogação)."""
        sockets = list(self.user_sockets.get(user_id, set()))
        closed = 0
        for ws in sockets:
            try:
                await ws.close(code=code, reason=reason)
                closed += 1
            except Exception:
                pass
            await self.disconnect(user_id, ws)
        return closed

    async def _deliver_local_broadcast(self, payload: dict, exclude_user: str | None = None) -> None:
        dead: list[tuple[str, WebSocket]] = []
        for uid, sockets in list(self.user_sockets.items()):
            if exclude_user and uid == exclude_user:
                continue
            for ws in list(sockets):
                try:
                    await ws.send_json(payload)
                except Exception:
                    dead.append((uid, ws))
        for uid, ws in dead:
            await self.disconnect(uid, ws)

    async def broadcast(self, event: dict, exclude_user: str | None = None) -> None:
        payload = _with_event_id(event)
        await self._deliver_local_broadcast(payload, exclude_user=exclude_user)
        await self._publish_cluster(scope="broadcast", event=payload, exclude_user=exclude_user)

    async def _deliver_local_user(self, target_user_id: str, payload: dict) -> None:
        sockets = self.user_sockets.get(target_user_id)
        if not sockets:
            return
        dead: list[WebSocket] = []
        for ws in list(sockets):
            try:
                await ws.send_json(payload)
            except Exception:
                dead.append(ws)
        for ws in dead:
            await self.disconnect(target_user_id, ws)

    async def send_to_user(self, target_user_id: str, event: dict) -> None:
        payload = _with_event_id(event)
        await self._deliver_local_user(target_user_id, payload)
        await self._publish_cluster(scope="users", event=payload, target_user_ids={target_user_id})

    async def _deliver_local_users(
        self, target_user_ids: set[str], payload: dict, exclude_user: str | None = None
    ) -> None:
        for uid in target_user_ids:
            if exclude_user and uid == exclude_user:
                continue
            await self._deliver_local_user(uid, payload)

    async def send_to_users(self, target_user_ids: set[str], event: dict, exclude_user: str | None = None) -> None:
        """Envia evento apenas para os usuários autorizados (local + outras réplicas via Redis Pub/Sub)."""
        payload = _with_event_id(event)
        await self._deliver_local_users(target_user_ids, payload, exclude_user=exclude_user)
        await self._publish_cluster(
            scope="users", event=payload, target_user_ids=target_user_ids, exclude_user=exclude_user
        )

    async def handle_voice_signal(
        self, user_id: str, data: dict, allowed_users: set[str] | None = None
    ) -> None:
        msg_type = data.get("type")
        channel_id = data.get("channelId")

        if msg_type == "voice:join" and channel_id:
            peer_info = {
                "userId": user_id,
                "displayName": str(data.get("displayName", "Usuário"))[:100],
                "avatarUrl": str(data.get("avatarUrl", "/loqui-logo.svg"))[:200],
            }
            room = self.voice_rooms.setdefault(channel_id, {})
            existing_peers = [p for uid, p in room.items() if uid != user_id]
            room[user_id] = peer_info

            await self.send_to_user(
                user_id,
                {"type": "voice:room-peers", "channelId": channel_id, "peers": existing_peers},
            )
            recipients = allowed_users if allowed_users is not None else set(room.keys())
            await self.send_to_users(
                recipients,
                {"type": "voice:user-joined", "channelId": channel_id, "peer": peer_info},
                exclude_user=user_id,
            )
            await self.send_to_users(
                recipients,
                {"type": "voice:room-state", "channelId": channel_id, "peers": list(room.values())},
            )

        elif msg_type == "voice:leave" and channel_id:
            room = self.voice_rooms.get(channel_id)
            if room and user_id in room:
                room.pop(user_id, None)
                remaining = list(room.values())
                if not room:
                    self.voice_rooms.pop(channel_id, None)
                recipients = allowed_users if allowed_users is not None else set(room.keys())
                await self.send_to_users(
                    recipients,
                    {"type": "voice:user-left", "channelId": channel_id, "userId": user_id},
                    exclude_user=user_id,
                )
                await self.send_to_users(
                    recipients,
                    {"type": "voice:room-state", "channelId": channel_id, "peers": remaining},
                )

        elif msg_type in ("voice:offer", "voice:answer", "voice:ice"):
            target_id = data.get("targetUserId")
            room = self.voice_rooms.get(channel_id or "", {})
            # Só encaminha sinal WebRTC se ambos os pares estiverem na mesma sala de voz
            if target_id and user_id in room and target_id in room:
                await self.send_to_user(
                    target_id,
                    {
                        "type": msg_type,
                        "channelId": channel_id,
                        "fromUserId": user_id,
                        "payload": data.get("payload"),
                    },
                )

    def get_stats(self) -> dict[str, int]:
        return {
            "onlineUsers": len(self.user_sockets),
            "activeSockets": sum(len(s) for s in self.user_sockets.values()),
            "activeVoiceRooms": len(self.voice_rooms),
        }


hub = RealtimeHub()
