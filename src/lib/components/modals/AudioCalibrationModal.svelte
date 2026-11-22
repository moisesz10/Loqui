<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import { soundService } from '../../services/sound-service';
  import { persistenceService } from '../../services/persistence-service';
  import LoquiLogo from '../common/LoquiLogo.svelte';

  let currentVolume = $state(0);
  let isTestingMic = $state(false);
  let audioContext: AudioContext | null = null;
  let micStream: MediaStream | null = null;
  let loopbackNode: MediaStreamAudioDestinationNode | null = null;
  let loopbackAudio: HTMLAudioElement | null = null;
  let animFrameId: number | null = null;
  let isRecordingKey = $state(false);

  let sensitivityThreshold = $state(appState.audioSettings.inputSensitivity || 25);
  let inputMode = $state<'voice-activity' | 'push-to-talk'>(appState.audioSettings.inputMode || 'voice-activity');
  let pushToTalkKey = $state(appState.audioSettings.pushToTalkKey || 'KeyV');
  let echoCancellation = $state(appState.audioSettings.echoCancellationEnabled);
  let noiseSuppression = $state(appState.audioSettings.noiseSuppressionEnabled);

  let isSpeaking = $derived(currentVolume >= sensitivityThreshold);

  async function startMicTest() {
    try {
      micStream = await navigator.mediaDevices.getUserMedia({
        audio: {
          echoCancellation,
          noiseSuppression,
          autoGainControl: true,
        },
        video: false,
      });

      audioContext = new AudioContext();
      const source = audioContext.createMediaStreamSource(micStream);
      const analyser = audioContext.createAnalyser();
      analyser.fftSize = 256;
      source.connect(analyser);

      // Loopback opcional
      if (isTestingMic) {
        source.connect(audioContext.destination);
      }

      const bufferLength = analyser.frequencyBinCount;
      const dataArray = new Uint8Array(bufferLength);

      const check = () => {
        analyser.getByteFrequencyData(dataArray);
        let sum = 0;
        for (let i = 0; i < bufferLength; i++) {
          sum += dataArray[i];
        }
        const avg = sum / bufferLength;
        // Mapear volume de 0 a 100
        currentVolume = Math.min(100, Math.round((avg / 128) * 100));
        animFrameId = requestAnimationFrame(check);
      };

      check();
    } catch {
      currentVolume = 0;
    }
  }

  function stopMicTest() {
    if (animFrameId) {
      cancelAnimationFrame(animFrameId);
      animFrameId = null;
    }
    if (micStream) {
      micStream.getTracks().forEach((t) => t.stop());
      micStream = null;
    }
    if (audioContext) {
      audioContext.close();
      audioContext = null;
    }
    currentVolume = 0;
  }

  function toggleLoopback() {
    isTestingMic = !isTestingMic;
    stopMicTest();
    startMicTest();
    if (isTestingMic) {
      soundService.playUnmute();
    }
  }

  function handleKeyDown(e: KeyboardEvent) {
    if (isRecordingKey) {
      e.preventDefault();
      pushToTalkKey = e.code;
      isRecordingKey = false;
      soundService.playMessage();
    }
  }

  function handleSaveAndClose() {
    stopMicTest();
    appState.updateAudioSettings({
      inputSensitivity: sensitivityThreshold,
      inputMode,
      pushToTalkKey,
      echoCancellationEnabled: echoCancellation,
      noiseSuppressionEnabled: noiseSuppression,
    });
    persistenceService.setAudioCalibrated(true);
    appState.isAudioCalibrationOpen = false;
    soundService.playJoinVoice();
  }

  $effect(() => {
    if (appState.isAudioCalibrationOpen) {
      startMicTest();
    } else {
      stopMicTest();
    }
    return () => stopMicTest();
  });
</script>

<svelte:window onkeydown={handleKeyDown} />

{#if appState.isAudioCalibrationOpen}
  <div class="calib-backdrop" role="presentation" onclick={() => handleSaveAndClose()}>
    <!-- svelte-ignore a11y_click_events_have_key_events -->
    <div
      class="calib-modal"
      role="dialog"
      aria-modal="true"
      aria-label="Calibração de Áudio Loqui"
      onclick={(e) => e.stopPropagation()}
      tabindex="-1"
    >
      <!-- Cabeçalho -->
      <header class="calib-header">
        <div class="calib-title-wrap">
          <LoquiLogo size={24} glow={true} />
          <div>
            <h2 class="calib-title">Calibração de Voz & Microfone</h2>
            <p class="calib-subtitle">Configure seu áudio para baixa latência e máxima nitidez no jogo</p>
          </div>
        </div>
        <button class="close-btn" onclick={() => handleSaveAndClose()} aria-label="Fechar">
          ✕
        </button>
      </header>

      <!-- Conteúdo Principal -->
      <div class="calib-body">
        <!-- Medidor VU Meter em Tempo Real -->
        <section class="calib-section vu-section">
          <div class="section-label-row">
            <span class="section-label">NÍVEL DE ENTRADA DO MICROFONE</span>
            <span class="status-indicator-pill" class:speaking={isSpeaking}>
              {isSpeaking ? '● TRANSMITINDO VOZ' : '○ SILENCIOSO'}
            </span>
          </div>

          <!-- Barra de Decibéis com Marcador de Limiar -->
          <div class="vu-meter-track">
            <!-- Barra de volume preenchida -->
            <div
              class="vu-meter-bar"
              class:above-threshold={isSpeaking}
              style="width: {currentVolume}%;"
            ></div>

            <!-- Linha indicadora do Threshold -->
            <div
              class="vu-threshold-marker"
              style="left: {sensitivityThreshold}%;"
              title="Limiar de Ativação: {sensitivityThreshold}%"
            >
              <span class="marker-flag">{sensitivityThreshold}%</span>
            </div>
          </div>

          <div class="vu-meta-row">
            <span class="vu-tip">Fale normalmente no seu microfone para ajustar a barra verde acima do marcador.</span>
            <button
              type="button"
              class="loopback-btn"
              class:active={isTestingMic}
              onclick={toggleLoopback}
            >
              {isTestingMic ? '⏹ Parar Teste de Eco' : '🎧 Ouvir Minha Voz (Eco)'}
            </button>
          </div>
        </section>

        <!-- Slider de Sensibilidade -->
        <section class="calib-section">
          <div class="section-label-row">
            <span class="section-label">SENSIBILIDADE DE ENTRADA (THRESHOLD)</span>
            <span class="slider-value">{sensitivityThreshold}%</span>
          </div>
          <input
            type="range"
            min="5"
            max="80"
            step="1"
            class="calib-slider"
            bind:value={sensitivityThreshold}
          />
          <div class="slider-labels">
            <span>Mais Sensível (Capta sussurros)</span>
            <span>Menos Sensível (Corta ruídos)</span>
          </div>
        </section>

        <!-- Modo de Entrada: Voz vs Push-to-Talk -->
        <section class="calib-section">
          <span class="section-label">MODO DE TRANSMISSÃO</span>
          <div class="modes-grid">
            <button
              type="button"
              class="mode-card"
              class:selected={inputMode === 'voice-activity'}
              onclick={() => {
                inputMode = 'voice-activity';
                soundService.playUnmute();
              }}
            >
              <div class="mode-icon">🎙️</div>
              <div class="mode-info">
                <span class="mode-name">Ativação por Voz</span>
                <span class="mode-desc">Abre o microfone automaticamente quando você fala</span>
              </div>
              <span class="radio-circle"></span>
            </button>

            <button
              type="button"
              class="mode-card"
              class:selected={inputMode === 'push-to-talk'}
              onclick={() => {
                inputMode = 'push-to-talk';
                soundService.playMute();
              }}
            >
              <div class="mode-icon">⌨️</div>
              <div class="mode-info">
                <span class="mode-name">Pressionar para Falar (Push-to-Talk)</span>
                <span class="mode-desc">Só transmite quando a tecla for mantida pressionada</span>
              </div>
              <span class="radio-circle"></span>
            </button>
          </div>

          {#if inputMode === 'push-to-talk'}
            <div class="ptt-config-box">
              <span class="ptt-label">TECLA DE ATALHO PUSH-TO-TALK:</span>
              <button
                type="button"
                class="ptt-record-btn"
                class:recording={isRecordingKey}
                onclick={() => (isRecordingKey = true)}
              >
                {isRecordingKey ? 'Pressione qualquer tecla...' : pushToTalkKey}
              </button>
              <span class="ptt-tip">Dica: No cliente desktop Tauri, este atalho funciona mesmo com o jogo em tela cheia.</span>
            </div>
          {/if}
        </section>

        <!-- Filtros de Ruído Loqui Studio -->
        <section class="calib-section">
          <span class="section-label">PROCESSAMENTO DIGITAL DE ÁUDIO</span>
          <div class="filters-row">
            <label class="filter-toggle-card">
              <input type="checkbox" bind:checked={noiseSuppression} />
              <div class="toggle-content">
                <span class="toggle-title">Supressão de Ruído de Fundo</span>
                <span class="toggle-sub">Filtra teclado mecânico, cliques e barulhos externos</span>
              </div>
            </label>

            <label class="filter-toggle-card">
              <input type="checkbox" bind:checked={echoCancellation} />
              <div class="toggle-content">
                <span class="toggle-title">Cancelamento de Eco</span>
                <span class="toggle-sub">Evita que o som dos fones vaze para a chamada</span>
              </div>
            </label>
          </div>
        </section>
      </div>

      <!-- Rodapé -->
      <footer class="calib-footer">
        <div class="footer-left">
          <span class="engine-tag">⚡ Loqui Ultra-Low Latency Engine (12ms / Opus 384k)</span>
        </div>
        <div class="footer-actions">
          <button class="primary-confirm-btn" onclick={handleSaveAndClose}>
            Concluir Calibração ✓
          </button>
        </div>
      </footer>
    </div>
  </div>
{/if}

<style>
  .calib-backdrop {
    position: fixed;
    inset: 0;
    z-index: 10001;
    background: rgba(0, 0, 0, 0.85);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px;
    backdrop-filter: blur(8px);
  }

  .calib-modal {
    width: 100%;
    max-width: 680px;
    background: #111215;
    border-radius: 14px;
    border: 1px solid rgba(255, 255, 255, 0.08);
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.9), 0 0 30px rgba(172, 145, 255, 0.1);
    overflow: hidden;
    display: flex;
    flex-direction: column;
  }

  .calib-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 18px 24px;
    background: #0d0e11;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
  }

  .calib-title-wrap {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .calib-title {
    font-size: 16px;
    font-weight: 800;
    color: #ededed;
    margin: 0;
  }

  .calib-subtitle {
    font-size: 12px;
    color: #8b929a;
    margin: 2px 0 0 0;
  }

  .close-btn {
    background: transparent;
    border: none;
    color: #8b929a;
    font-size: 16px;
    cursor: pointer;
    width: 32px;
    height: 32px;
    border-radius: 6px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.15s ease;
  }

  .close-btn:hover {
    color: #ffffff;
    background: rgba(255, 255, 255, 0.08);
  }

  .calib-body {
    padding: 20px 24px;
    display: flex;
    flex-direction: column;
    gap: 20px;
    max-height: 70vh;
    overflow-y: auto;
  }

  .calib-section {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .section-label-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .section-label {
    font-size: 11px;
    font-weight: 800;
    color: #8b929a;
    letter-spacing: 0.05em;
  }

  .status-indicator-pill {
    font-size: 10px;
    font-weight: 800;
    padding: 3px 8px;
    border-radius: 12px;
    background: rgba(255, 255, 255, 0.06);
    color: #8b929a;
    transition: all 0.15s ease;
  }

  .status-indicator-pill.speaking {
    background: rgba(172, 145, 255, 0.18);
    color: #8E6FFF;
    box-shadow: 0 0 10px rgba(172, 145, 255, 0.4);
  }

  /* VU Meter */
  .vu-meter-track {
    position: relative;
    height: 24px;
    background: #18191f;
    border-radius: 6px;
    overflow: hidden;
    border: 1px solid rgba(255, 255, 255, 0.08);
  }

  .vu-meter-bar {
    height: 100%;
    background: linear-gradient(90deg, #38bdf8 0%, #8E6FFF 70%, #22c55e 100%);
    transition: width 0.06s ease;
    border-radius: 5px;
  }

  .vu-meter-bar.above-threshold {
    box-shadow: 0 0 12px rgba(172, 145, 255, 0.7);
  }

  .vu-threshold-marker {
    position: absolute;
    top: 0;
    bottom: 0;
    width: 2px;
    background: #ffffff;
    box-shadow: 0 0 6px #ffffff;
    pointer-events: none;
  }

  .marker-flag {
    position: absolute;
    top: -18px;
    left: -12px;
    background: #000000;
    color: #ffffff;
    font-size: 9px;
    font-weight: 800;
    padding: 1px 4px;
    border-radius: 3px;
    border: 1px solid rgba(255, 255, 255, 0.2);
  }

  .vu-meta-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    margin-top: 4px;
  }

  .vu-tip {
    font-size: 11px;
    color: #8b929a;
    flex: 1;
  }

  .loopback-btn {
    background: #1a1c22;
    border: 1px solid rgba(255, 255, 255, 0.1);
    color: #e2e8f0;
    font-size: 11px;
    font-weight: 700;
    padding: 6px 12px;
    border-radius: 6px;
    cursor: pointer;
    transition: all 0.15s ease;
    white-space: nowrap;
  }

  .loopback-btn:hover {
    border-color: #8E6FFF;
    color: #8E6FFF;
  }

  .loopback-btn.active {
    background: rgba(239, 68, 68, 0.15);
    border-color: #ef4444;
    color: #ef4444;
  }

  /* Slider */
  .calib-slider {
    width: 100%;
    accent-color: #8E6FFF;
    cursor: pointer;
    height: 6px;
    border-radius: 3px;
  }

  .slider-labels {
    display: flex;
    justify-content: space-between;
    font-size: 10px;
    color: #9999a7;
  }

  .slider-value {
    font-size: 12px;
    font-weight: 800;
    color: #8E6FFF;
  }

  /* Modos */
  .modes-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
  }

  .mode-card {
    background: #16181d;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 8px;
    padding: 12px;
    display: flex;
    align-items: center;
    gap: 10px;
    cursor: pointer;
    text-align: left;
    transition: all 0.15s ease;
    position: relative;
  }

  .mode-card:hover {
    background: #1d2027;
    border-color: rgba(255, 255, 255, 0.15);
  }

  .mode-card.selected {
    background: rgba(172, 145, 255, 0.08);
    border-color: #8E6FFF;
  }

  .mode-icon {
    font-size: 20px;
  }

  .mode-info {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .mode-name {
    font-size: 12px;
    font-weight: 800;
    color: #ededed;
  }

  .mode-desc {
    font-size: 10px;
    color: #8b929a;
    line-height: 1.3;
  }

  .radio-circle {
    width: 14px;
    height: 14px;
    border-radius: 50%;
    border: 2px solid #8b929a;
  }

  .mode-card.selected .radio-circle {
    border-color: #8E6FFF;
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
  }

  /* PTT */
  .ptt-config-box {
    background: #16181d;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 8px;
    padding: 12px;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .ptt-label {
    font-size: 10px;
    font-weight: 800;
    color: #8b929a;
  }

  .ptt-record-btn {
    background: #111215;
    border: 1px solid rgba(255, 255, 255, 0.15);
    color: #8E6FFF;
    font-size: 13px;
    font-weight: 800;
    padding: 8px 14px;
    border-radius: 6px;
    cursor: pointer;
    text-align: center;
    transition: all 0.15s ease;
  }

  .ptt-record-btn.recording {
    border-color: #f59e0b;
    color: #f59e0b;
    background: rgba(245, 158, 11, 0.1);
    animation: pulse 1s infinite;
  }

  .ptt-tip {
    font-size: 10px;
    color: #9999a7;
  }

  /* Filtros */
  .filters-row {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
  }

  .filter-toggle-card {
    background: #16181d;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 8px;
    padding: 10px 12px;
    display: flex;
    align-items: flex-start;
    gap: 10px;
    cursor: pointer;
    transition: background 0.15s ease;
  }

  .filter-toggle-card:hover {
    background: #1d2027;
  }

  .filter-toggle-card input[type='checkbox'] {
    accent-color: #8E6FFF;
    margin-top: 2px;
  }

  .toggle-content {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .toggle-title {
    font-size: 11px;
    font-weight: 800;
    color: #ededed;
  }

  .toggle-sub {
    font-size: 10px;
    color: #8b929a;
    line-height: 1.3;
  }

  /* Rodapé */
  .calib-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 14px 24px;
    background: #0d0e11;
    border-top: 1px solid rgba(255, 255, 255, 0.06);
  }

  .engine-tag {
    font-size: 11px;
    font-weight: 700;
    color: #8E6FFF;
  }

  .primary-confirm-btn {
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #000000;
    border: none;
    border-radius: 6px;
    padding: 8px 20px;
    font-size: 13px;
    font-weight: 800;
    cursor: pointer;
    box-shadow: 0 0 14px rgba(172, 145, 255, 0.3);
    transition: all 0.15s ease;
  }

  .primary-confirm-btn:hover {
    background: #ac91ff;
    box-shadow: 0 0 20px rgba(172, 145, 255, 0.5);
  }

  @keyframes pulse {
    0%,
    100% {
      opacity: 1;
    }
    50% {
      opacity: 0.6;
    }
  }
</style>
