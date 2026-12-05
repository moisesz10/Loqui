# Loqui — Escalabilidade de Voz (WebRTC P2P → SFU / LiveKit)

## 1. Arquitetura Atual (Beta Público): WebRTC P2P + Coturn
- **Como funciona:** Cada cliente estabelece `RTCPeerConnection` (Opus 48kHz) diretamente com os demais pares da sala de voz. O backend FastAPI atua apenas na sinalização autenticada via WebSocket (`/ws`) e na emissão de credenciais TURN efêmeras HMAC-SHA1 (`/api/v1/voice/ice-servers`).
- **Vantagens para o Beta:** Latência mínima (ponto a ponto), custo quase zero de servidor e excelente qualidade de áudio para squads de **2 a 6 jogadores**.
- **Limitações de P2P (Malha Completa):**
  - Em uma sala com $N$ participantes, cada cliente faz upload de $N - 1$ fluxos de áudio.
  - A partir de **8–10 participantes simultâneos**, o upload de áudio e o consumo de CPU/encode no cliente crescem linearmente, podendo degradar conexões residenciais/4G.

## 2. Evolução Planejada (Pós-Beta): SFU com LiveKit
Quando salas maiores (> 8 participantes) ou compartilhamento de tela em alta resolução se tornarem prioridade:
1. **Deploy de SFU (LiveKit Server):** cada cliente envia **apenas 1 fluxo de áudio** para o SFU, que encaminha seletivamente para os demais participantes (com supressão de silêncio / DTX).
2. **Integração limpa sem quebrar o frontend:**
   - Adicionar endpoint autenticado `POST /api/v1/voice/rooms/{channel_id}/token` que valida `_ensure_channel_access()` e emite um token JWT LiveKit de curta duração.
   - Criar `LiveKitVoiceAdapter` implementando a mesma interface pública de `WebRTCVoiceService` (`joinChannel`, `leaveChannel`, `setMute`, `setDeafen`, `getStats`), alternando via feature flag `VITE_VOICE_ENGINE=p2p|livekit`.
3. **Sem complexidade prematura:** manter P2P + Coturn durante o Beta Público e migrar para LiveKit guiado por telemetria real de tamanho médio das salas.
