<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import type { InputMode } from '../../domain/models/audio-settings';

  let isRecordingKey = $state(false);

  function handleKeyCapture(event: KeyboardEvent) {
    if (event.key === 'Escape') {
      appState.closeSettings();
      return;
    }
    if (!isRecordingKey) return;
    event.preventDefault();
    appState.updateAudioSettings({ pushToTalkKey: event.code });
    isRecordingKey = false;
  }

  function handleModeChange(mode: InputMode) {
    appState.updateAudioSettings({ inputMode: mode });
  }

  function toggleNoiseSuppression() {
    appState.updateAudioSettings({
      noiseSuppressionEnabled: !appState.audioSettings.noiseSuppressionEnabled,
    });
  }
</script>

<svelte:window onkeydown={handleKeyCapture} />

{#if appState.isSettingsOpen}
  <div
    class="modal-backdrop"
    onclick={() => appState.closeSettings()}
    onkeydown={(e) => e.key === 'Escape' && appState.closeSettings()}
    role="button"
    tabindex="0"
    aria-label="Fechar modal de configurações"
  >
    <div
      class="modal-card"
      onclick={(e) => e.stopPropagation()}
      onkeydown={(e) => e.stopPropagation()}
      role="dialog"
      aria-modal="true"
      aria-labelledby="settings-title"
      tabindex="-1"
    >
      <header class="modal-header">
        <h2 id="settings-title">Configurações de Voz e Áudio</h2>
        <button class="close-btn" onclick={() => appState.closeSettings()} aria-label="Fechar">
          ✕
        </button>
      </header>

      <div class="modal-body">
        <!-- Modo de Entrada -->
        <section class="setting-group">
          <span class="setting-title">Modo de Entrada de Voz</span>
          <div class="radio-row">
            <button
              class="choice-btn"
              class:selected={appState.audioSettings.inputMode === 'push-to-talk'}
              onclick={() => handleModeChange('push-to-talk')}
            >
              <span class="choice-title">Push-to-Talk (Recomendado para Jogos)</span>
              <span class="choice-desc">
                Transmite áudio apenas quando a tecla configurada for pressionada.
              </span>
            </button>

            <button
              class="choice-btn"
              class:selected={appState.audioSettings.inputMode === 'voice-activity'}
              onclick={() => handleModeChange('voice-activity')}
            >
              <span class="choice-title">Detecção de Voz (Automático)</span>
              <span class="choice-desc">Ativa o microfone automaticamente quando você fala.</span>
            </button>
          </div>
        </section>

        <!-- Tecla de Push-to-Talk -->
        {#if appState.audioSettings.inputMode === 'push-to-talk'}
          <section class="setting-group">
            <span class="setting-title">Tecla de Push-to-Talk (Atalho Global no Jogo)</span>
            <div class="keybind-box">
              <span class="keybind-value">
                {isRecordingKey
                  ? 'Pressione qualquer tecla...'
                  : appState.audioSettings.pushToTalkKey}
              </span>
              <button class="keybind-btn" onclick={() => (isRecordingKey = true)}>
                {isRecordingKey ? 'Aguardando tecla...' : 'Mudar Atalho'}
              </button>
            </div>
            <span class="tip-text">
              Dica: Teclas como <code>CapsLock</code>, <code>KeyV</code> ou botões laterais do mouse funcionam
              mesmo com jogos em tela cheia.
            </span>
          </section>
        {/if}

        <!-- Processamento de Áudio de Baixo Impacto -->
        <section class="setting-group">
          <span class="setting-title">Processamento & Cancelamento de Ruído</span>
          <div class="toggle-row">
            <div>
              <span class="toggle-label">Supressão de Ruído de Fundo (Ultra-leve)</span>
              <span class="choice-desc">
                Elimina ruído de teclado mecânico e ventoinha com menos de 0.2% de CPU.
              </span>
            </div>
            <button
              class="switch"
              class:checked={appState.audioSettings.noiseSuppressionEnabled}
              onclick={toggleNoiseSuppression}
              role="switch"
              aria-label="Ativar supressão de ruído"
              aria-checked={appState.audioSettings.noiseSuppressionEnabled}
            >
              <span class="switch-handle"></span>
            </button>
          </div>
        </section>
      </div>

      <footer class="modal-footer">
        <button class="done-btn" onclick={() => appState.closeSettings()}> Pronto </button>
      </footer>
    </div>
  </div>
{/if}

<style>
  .modal-backdrop {
    position: fixed;
    inset: 0;
    background-color: rgba(0, 0, 0, 0.7);
    backdrop-filter: blur(4px);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 1000;
  }

  .modal-card {
    width: 540px;
    background-color: #1a1c23;
    border: 1px solid #2e3340;
    border-radius: 12px;
    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.5);
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }

  .modal-header {
    padding: 16px 20px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1px solid #282d38;
  }

  .modal-header h2 {
    font-size: 16px;
    font-weight: 700;
    color: #f3f4f6;
    margin: 0;
  }

  .close-btn {
    background: transparent;
    border: none;
    color: #9ca3af;
    font-size: 18px;
    cursor: pointer;
    padding: 4px;
    border-radius: 4px;
  }

  .close-btn:hover {
    color: #ffffff;
    background-color: #2b303c;
  }

  .modal-body {
    padding: 20px;
    display: flex;
    flex-direction: column;
    gap: 20px;
  }

  .setting-group {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .setting-title {
    font-size: 12px;
    font-weight: 700;
    color: #9ca3af;
    text-transform: uppercase;
    letter-spacing: 0.05em;
  }

  .radio-row {
    display: flex;
    gap: 10px;
  }

  .choice-btn {
    flex: 1;
    background-color: #22252e;
    border: 2px solid #2b303c;
    border-radius: 8px;
    padding: 12px;
    display: flex;
    flex-direction: column;
    gap: 4px;
    text-align: left;
    cursor: pointer;
    transition: all 0.15s;
  }

  .choice-btn:hover {
    border-color: #3f4657;
  }

  .choice-btn.selected {
    border-color: #10b981;
    background-color: rgba(16, 185, 129, 0.08);
  }

  .choice-title {
    font-size: 13px;
    font-weight: 600;
    color: #f9fafb;
  }

  .choice-desc {
    font-size: 11px;
    color: #9ca3af;
    line-height: 1.4;
  }

  .keybind-box {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background-color: #22252e;
    padding: 10px 14px;
    border-radius: 8px;
    border: 1px solid #2f3442;
  }

  .keybind-value {
    font-family: monospace;
    font-size: 14px;
    font-weight: 700;
    color: #10b981;
  }

  .keybind-btn {
    background-color: #2e3340;
    border: none;
    color: #ffffff;
    font-size: 12px;
    font-weight: 600;
    padding: 6px 12px;
    border-radius: 6px;
    cursor: pointer;
  }

  .keybind-btn:hover {
    background-color: #3b4252;
  }

  .tip-text {
    font-size: 11px;
    color: #9ca3af;
  }

  .tip-text code {
    color: #10b981;
    background-color: #22252e;
    padding: 2px 4px;
    border-radius: 4px;
  }

  .toggle-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background-color: #22252e;
    padding: 12px 14px;
    border-radius: 8px;
  }

  .toggle-label {
    display: block;
    font-size: 13px;
    font-weight: 600;
    color: #f9fafb;
  }

  .switch {
    width: 44px;
    height: 24px;
    background-color: #374151;
    border-radius: 12px;
    border: none;
    cursor: pointer;
    position: relative;
    transition: background-color 0.2s;
  }

  .switch.checked {
    background-color: #10b981;
  }

  .switch-handle {
    width: 18px;
    height: 18px;
    background-color: #ffffff;
    border-radius: 50%;
    position: absolute;
    top: 3px;
    left: 3px;
    transition: transform 0.2s;
  }

  .switch.checked .switch-handle {
    transform: translateX(20px);
  }

  .modal-footer {
    padding: 12px 20px;
    background-color: #16181e;
    border-top: 1px solid #282d38;
    display: flex;
    justify-content: flex-end;
  }

  .done-btn {
    background-color: #10b981;
    color: #ffffff;
    border: none;
    font-size: 13px;
    font-weight: 600;
    padding: 8px 18px;
    border-radius: 6px;
    cursor: pointer;
  }

  .done-btn:hover {
    background-color: #059669;
  }
</style>
