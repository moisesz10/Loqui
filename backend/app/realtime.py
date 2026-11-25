"""Hub WebSocket em tempo real do Loqui.

Gerencia:
- Presença online/offline de usuários
- Broadcast de mensagens de chat, edições, exclusões e tópicos da Comunidade
- Sinalização WebRTC (voice-join, voice-leave, webrtc-offer, webrtc-answer, webrtc-ice)
  entre clientes em máquinas diferentes.
"""


from fastapi import WebSocket


class RealtimeHub:
    def __init__(self) -> None:
        # user_id -> set de WebSockets ativos (suporta múltiplas abas/dispositivos)
        self.user_sockets: dict[str, set[WebSocket]] = {}
        # voice_channel_id -> { user_id: { userId, displayName, avatarUrl } }
        self.voice_rooms: dict[str, dict[str, dict]] = {}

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
                        await self.send_to_users(
                            set(room.keys()),
                            {"type": "voice:user-left", "channelId": ch_id, "userId": user_id},
                        )
                await self.broadcast({"type": "presence:update", "userId": user_id, "status": "offline"})

    async def broadcast(self, event: dict, exclude_user: str | None = None) -> None:
        dead: list[tuple[str, WebSocket]] = []
        for uid, sockets in list(self.user_sockets.items()):
            if exclude_user and uid == exclude_user:
                continue
            for ws in list(sockets):
                try:
                    await ws.send_json(event)
                except Exception:
                    dead.append((uid, ws))
        for uid, ws in dead:
            await self.disconnect(uid, ws)

    async def send_to_user(self, target_user_id: str, event: dict) -> None:
        sockets = self.user_sockets.get(target_user_id)
        if not sockets:
            return
        dead: list[WebSocket] = []
        for ws in list(sockets):
            try:
                await ws.send_json(event)
            except Exception:
                dead.append(ws)
        for ws in dead:
            await self.disconnect(target_user_id, ws)

    async def send_to_users(self, target_user_ids: set[str], event: dict, exclude_user: str | None = None) -> None:
        """Envia evento apenas para os usuários autorizados (membros do servidor ou participantes da DM)."""
        for uid in target_user_ids:
            if exclude_user and uid == exclude_user:
                continue
            await self.send_to_user(uid, event)

    async def handle_voice_signal(
        self, user_id: str, data: dict, allowed_users: set[str] | None = None
    ) -> None:
        msg_type = data.get("type")
        channel_id = data.get("channelId")

        if msg_type == "voice:join" and channel_id:
            peer_info = {
                "userId": user_id,
                "displayName": data.get("displayName", "Usuário"),
                "avatarUrl": data.get("avatarUrl", "/loqui-logo.svg"),
            }
            room = self.voice_rooms.setdefault(channel_id, {})
            existing_peers = list(room.values())
            room[user_id] = peer_info

            # Envia lista atual da sala para quem entrou
            await self.send_to_user(
                user_id,
                {"type": "voice:room-peers", "channelId": channel_id, "peers": existing_peers},
            )
            # Notifica apenas os membros autorizados da sala/servidor
            recipients = allowed_users if allowed_users is not None else set(room.keys())
            await self.send_to_users(
                recipients,
                {"type": "voice:user-joined", "channelId": channel_id, "peer": peer_info},
                exclude_user=user_id,
            )

        elif msg_type == "voice:leave" and channel_id:
            room = self.voice_rooms.get(channel_id)
            if room and user_id in room:
                room.pop(user_id, None)
                recipients = allowed_users if allowed_users is not None else set(room.keys())
                await self.send_to_users(
                    recipients,
                    {"type": "voice:user-left", "channelId": channel_id, "userId": user_id},
                    exclude_user=user_id,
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


hub = RealtimeHub()
