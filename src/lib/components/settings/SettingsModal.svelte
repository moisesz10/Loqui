<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import type { InputMode } from '../../domain/models/audio-settings';
  import LoquiLogo from '../common/LoquiLogo.svelte';
  import { APP_ICONS } from '../../domain/models/app-icons';

  let isRecordingKey = $state(false);
  let isTestingMic = $state(false);
  let micVolumeMeter = $state(0);
  let testIntervalId: number | null = null;

  let desktopNotifications = $state(true);
  let voiceJoinLeaveSounds = $state(true);
  let messageAlerts = $state(true);

  const navTabs = [
    { id: 'account', label: 'Minha Conta' },
    { id: 'voice', label: 'Voz & Áudio' },
    { id: 'appearance', label: 'Aparência' },
    { id: 'keybinds', label: 'Atalhos' },
    { id: 'notifications', label: 'Notificações' },
  ] as const;

  let currentTab = $derived(
    navTabs.some((t) => t.id === appState.activeSettingsTab) ? appState.activeSettingsTab : 'voice',
  );

  function handleKeyCapture(event: KeyboardEvent) {
    if (event.key === 'Escape') {
      if (isRecordingKey) {
        isRecordingKey = false;
        return;
      }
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

  function toggleEchoCancellation() {
    appState.updateAudioSettings({
      echoCancellationEnabled: !appState.audioSettings.echoCancellationEnabled,
    });
  }

  function toggleAutomaticGainControl() {
    appState.updateAudioSettings({
      automaticGainControl: !appState.audioSettings.automaticGainControl,
    });
  }

  function toggleMicTest() {
    isTestingMic = !isTestingMic;
    if (isTestingMic) {
      testIntervalId = window.setInterval(() => {
        micVolumeMeter = Math.min(100, Math.floor(Math.random() * 55) + 25);
      }, 110);
    } else {
      if (testIntervalId) clearInterval(testIntervalId);
      micVolumeMeter = 0;
    }
  }
</script>

<svelte:window onkeydown={handleKeyCapture} />

{#if appState.isSettingsOpen}
  <div class="settings-backdrop" onclick={() => appState.closeSettings()} role="presentation">
    <!-- svelte-ignore a11y_click_events_have_key_events -->
    <div
      class="settings-studio-shell border_component"
      onclick={(e) => e.stopPropagation()}
      role="dialog"
      tabindex="-1"
      aria-modal="true"
      aria-label="Configurações"
    >
      <!-- COLUNA ESQUERDA: NAVEGAÇÃO LIMPA -->
      <aside class="settings-nav-pane">
        <span class="nav-eyebrow">CONFIGURAÇÕES</span>

        <nav class="nav-list">
          {#each navTabs as tab (tab.id)}
            <button
              type="button"
              class="nav-btn"
              class:active={currentTab === tab.id}
              onclick={() => appState.setSettingsTab(tab.id)}
            >
              <span>{tab.label}</span>
            </button>
          {/each}
        </nav>

        <div class="nav-bottom">
          <button
            type="button"
            class="logout-btn"
            onclick={() => {
              appState.closeSettings();
              appState.logout();
            }}
          >
            Sair da Conta
          </button>
        </div>
      </aside>

      <!-- COLUNA DIREITA: CONTEÚDO LIMPO (PADRÃO LOGIN & PERFIL) -->
      <main class="settings-content-pane">
        <header class="pane-header">
          <div>
            {#if currentTab === 'account'}
              <h2 class="pane-title">Minha Conta</h2>
              <p class="pane-subtitle">Gerencie suas informações de acesso e perfil no Loqui.</p>
            {:else if currentTab === 'voice'}
              <h2 class="pane-title">Voz & Áudio</h2>
              <p class="pane-subtitle">Calibre seu microfone, saída de áudio e isolamento vocal.</p>
            {:else if currentTab === 'appearance'}
              <h2 class="pane-title">Aparência</h2>
              <p class="pane-subtitle">Personalize o tema visual e o ícone do aplicativo.</p>
            {:else if currentTab === 'keybinds'}
              <h2 class="pane-title">Atalhos de Teclado</h2>
              <p class="pane-subtitle">Configure teclas rápidas para comunicação durante o jogo.</p>
            {:else}
              <h2 class="pane-title">Notificações</h2>
              <p class="pane-subtitle">Controle alertas sonoros e avisos de mensagens.</p>
            {/if}
          </div>

          <button
            type="button"
            class="close-btn"
            onclick={() => appState.closeSettings()}
            aria-label="Fechar configurações"
          >
            ✕
          </button>
        </header>

        <div class="pane-scroll-body">
          {#if currentTab === 'account'}
            <!-- ABA: MINHA CONTA -->
            <div class="clean-card border_component account-summary-card">
              <div class="account-user-row">
                <img
                  src={appState.currentUser.avatarUrl}
                  alt={appState.currentUser.displayName}
                  class="account-avatar"
                />
                <div class="account-meta">
                  <h3 class="account-display-name">{appState.currentUser.displayName}</h3>
                  <span class="account-handle">@{appState.currentUser.username}</span>
                </div>
                <button
                  type="button"
                  class="btn-primary-orchid"
                  onclick={() => {
                    appState.closeSettings();
                    appState.openProfileEditor();
                  }}
                >
                  Editar Perfil
                </button>
              </div>

              <div class="account-fields-grid">
                <div class="info-item">
                  <span class="info-label">USUÁRIO</span>
                  <span class="info-value">@{appState.currentUser.username}</span>
                </div>
                <div class="info-item">
                  <span class="info-label">NOME DE EXIBIÇÃO</span>
                  <span class="info-value">{appState.currentUser.displayName}</span>
                </div>
                <div class="info-item">
                  <span class="info-label">STATUS ATUAL</span>
                  <span class="info-value">{appState.currentUser.customStatus || 'Online'}</span>
                </div>
              </div>
            </div>
          {:else if currentTab === 'voice'}
            <!-- ABA: VOZ & ÁUDIO -->
            <div class="form-grid-row">
              <div class="field-group">
                <label class="field-label" for="input-device">DISPOSITIVO DE ENTRADA</label>
                <div class="input-box">
                  <select id="input-device" class="clean-select">
                    <option value="default">Padrão do Sistema (Microfone Principal)</option>
                  </select>
                </div>
              </div>

              <div class="field-group">
                <label class="field-label" for="output-device">DISPOSITIVO DE SAÍDA</label>
                <div class="input-box">
                  <select id="output-device" class="clean-select">
                    <option value="default">Padrão do Sistema (Headset / Áudio)</option>
                  </select>
                </div>
              </div>
            </div>

            <div class="form-grid-row">
              <div class="field-group">
                <div class="label-row">
                  <label class="field-label" for="input-vol">VOLUME DO MICROFONE</label>
                  <span class="val-tag">{appState.audioSettings.inputVolume}%</span>
                </div>
                <input
                  id="input-vol"
                  type="range"
                  min="0"
                  max="100"
                  class="orchid-slider"
                  value={appState.audioSettings.inputVolume}
                  oninput={(e) =>
                    appState.updateAudioSettings({
                      inputVolume: Number((e.target as HTMLInputElement).value),
                    })}
                />
              </div>

              <div class="field-group">
                <div class="label-row">
                  <label class="field-label" for="output-vol">VOLUME DE SAÍDA</label>
                  <span class="val-tag">{appState.audioSettings.outputVolume}%</span>
                </div>
                <input
                  id="output-vol"
                  type="range"
                  min="0"
                  max="200"
                  class="orchid-slider"
                  value={appState.audioSettings.outputVolume}
                  oninput={(e) =>
                    appState.updateAudioSettings({
                      outputVolume: Number((e.target as HTMLInputElement).value),
                    })}
                />
              </div>
            </div>

            <!-- Teste de Microfone -->
            <div class="clean-card border_component mic-test-card">
              <div class="mic-test-top">
                <div>
                  <h4 class="card-heading">Teste de Microfone</h4>
                  <p class="card-sub">Verifique o nível de captura da sua voz.</p>
                </div>
                <button type="button" class="btn-ghost" onclick={toggleMicTest}>
                  {isTestingMic ? 'Parar Teste' : 'Testar Microfone'}
                </button>
              </div>
              <div class="meter-track">
                <div class="meter-fill" style="width: {micVolumeMeter}%;"></div>
              </div>
            </div>

            <!-- Modo de Captura -->
            <div class="field-group">
              <span class="field-label">MODO DE CAPTURA DE VOZ</span>
              <div class="mode-pills-grid">
                <button
                  type="button"
                  class="mode-choice-btn"
                  class:active={appState.audioSettings.inputMode === 'voice-activity'}
                  onclick={() => handleModeChange('voice-activity')}
                >
                  Detecção de Voz Automática
                </button>
                <button
                  type="button"
                  class="mode-choice-btn"
                  class:active={appState.audioSettings.inputMode === 'push-to-talk'}
                  onclick={() => handleModeChange('push-to-talk')}
                >
                  Push-to-Talk ({appState.audioSettings.pushToTalkKey})
                </button>
              </div>
            </div>

            <!-- Toggles de Processamento de Áudio -->
            <div class="toggles-stack">
              <div class="toggle-row">
                <div>
                  <span class="toggle-title">Supressão de Ruído</span>
                  <span class="toggle-desc">
                    Remove ruídos de teclado e ventiladores da sua voz.
                  </span>
                </div>
                <button
                  type="button"
                  class="orchid-switch"
                  class:active={appState.audioSettings.noiseSuppressionEnabled}
                  onclick={toggleNoiseSuppression}
                  role="switch"
                  aria-checked={appState.audioSettings.noiseSuppressionEnabled}
                  aria-label="Supressão de Ruído"
                >
                  <span class="switch-dot"></span>
                </button>
              </div>

              <div class="toggle-row">
                <div>
                  <span class="toggle-title">Cancelamento de Eco</span>
                  <span class="toggle-desc">
                    Evita retorno de áudio em caixas de som ou headsets abertos.
                  </span>
                </div>
                <button
                  type="button"
                  class="orchid-switch"
                  class:active={appState.audioSettings.echoCancellationEnabled}
                  onclick={toggleEchoCancellation}
                  role="switch"
                  aria-checked={appState.audioSettings.echoCancellationEnabled}
                  aria-label="Cancelamento de Eco"
                >
                  <span class="switch-dot"></span>
                </button>
              </div>

              <div class="toggle-row">
                <div>
                  <span class="toggle-title">Controle Automático de Ganho</span>
                  <span class="toggle-desc">Equilibra automaticamente o volume da sua voz.</span>
                </div>
                <button
                  type="button"
                  class="orchid-switch"
                  class:active={appState.audioSettings.automaticGainControl}
                  onclick={toggleAutomaticGainControl}
                  role="switch"
                  aria-checked={appState.audioSettings.automaticGainControl}
                  aria-label="Controle Automático de Ganho"
                >
                  <span class="switch-dot"></span>
                </button>
              </div>
            </div>
          {:else if currentTab === 'appearance'}
            <!-- ABA: APARÊNCIA -->
            <div class="field-group">
              <span class="field-label">TEMA DO LOQUI</span>
              <div class="theme-cards-grid">
                <button
                  type="button"
                  class="theme-choice-card"
                  class:active={appState.currentTheme === 'dark' ||
                    appState.currentTheme === 'midnight'}
                  onclick={() => appState.setTheme('midnight')}
                >
                  <span class="theme-preview-circle orchid-dark"></span>
                  <span class="theme-name">Orchid Dark</span>
                </button>

                <button
                  type="button"
                  class="theme-choice-card"
                  class:active={appState.currentTheme === 'ash'}
                  onclick={() => appState.setTheme('ash')}
                >
                  <span class="theme-preview-circle ash-indigo"></span>
                  <span class="theme-name">Indigo Soft</span>
                </button>

                <button
                  type="button"
                  class="theme-choice-card"
                  class:active={appState.currentTheme === 'light'}
                  onclick={() => appState.setTheme('light')}
                >
                  <span class="theme-preview-circle orchid-light"></span>
                  <span class="theme-name">Claro</span>
                </button>
              </div>
            </div>

            <div class="field-group">
              <div class="label-row">
                <span class="field-label">ÍCONE DO APLICATIVO</span>
                <span class="val-tag">
                  {APP_ICONS.find((i) => i.id === appState.selectedAppIconId)?.name || 'Padrão'}
                </span>
              </div>
              <div class="icons-grid">
                {#each APP_ICONS as icon (icon.id)}
                  <button
                    type="button"
                    class="icon-choice-btn"
                    class:active={appState.selectedAppIconId === icon.id}
                    onclick={() => appState.setAppIcon(icon.id)}
                  >
                    <div
                      class="icon-squircle-preview {icon.extraClass || ''}"
                      style={icon.bgStyle}
                    >
                      <LoquiLogo
                        size={26}
                        color={icon.logoColor || '#ffffff'}
                        glow={icon.glow ?? false}
                      />
                    </div>
                    <span class="icon-name">{icon.name}</span>
                  </button>
                {/each}
              </div>
            </div>
          {:else if currentTab === 'keybinds'}
            <!-- ABA: ATALHOS -->
            <div class="clean-card border_component">
              <div class="keybind-row">
                <div>
                  <span class="toggle-title">Tecla de Push-to-Talk</span>
                  <span class="toggle-desc">
                    Pressione para transmitir sua voz quando o modo Push-to-Talk estiver ativo.
                  </span>
                </div>
                <button
                  type="button"
                  class="keybind-record-btn"
                  class:recording={isRecordingKey}
                  onclick={() => (isRecordingKey = !isRecordingKey)}
                >
                  {isRecordingKey ? 'Pressione uma tecla...' : appState.audioSettings.pushToTalkKey}
                </button>
              </div>

              <div class="keybind-row">
                <div>
                  <span class="toggle-title">Mutar / Desmutar Microfone</span>
                  <span class="toggle-desc">Atalho rápido global durante chamadas de voz.</span>
                </div>
                <kbd class="kbd-badge">Ctrl + Shift + M</kbd>
              </div>

              <div class="keybind-row">
                <div>
                  <span class="toggle-title">Ensurdecer Áudio</span>
                  <span class="toggle-desc">
                    Desativa temporariamente a entrada e saída de voz.
                  </span>
                </div>
                <kbd class="kbd-badge">Ctrl + Shift + D</kbd>
              </div>

              <div class="keybind-row">
                <div>
                  <span class="toggle-title">Busca Rápida de Canais</span>
                  <span class="toggle-desc">
                    Abre o localizador instantâneo de conversas e salas.
                  </span>
                </div>
                <kbd class="kbd-badge">Ctrl + K</kbd>
              </div>
            </div>
          {:else}
            <!-- ABA: NOTIFICAÇÕES -->
            <div class="toggles-stack">
              <div class="toggle-row">
                <div>
                  <span class="toggle-title">Notificações na Área de Trabalho</span>
                  <span class="toggle-desc">
                    Exibe avisos quando você receber novas mensagens diretas.
                  </span>
                </div>
                <button
                  type="button"
                  class="orchid-switch"
                  class:active={desktopNotifications}
                  onclick={() => (desktopNotifications = !desktopNotifications)}
                  role="switch"
                  aria-checked={desktopNotifications}
                  aria-label="Notificações na Área de Trabalho"
                >
                  <span class="switch-dot"></span>
                </button>
              </div>

              <div class="toggle-row">
                <div>
                  <span class="toggle-title">Alertas de Mensagens nos Canais</span>
                  <span class="toggle-desc">Destaca canais com novas mensagens não lidas.</span>
                </div>
                <button
                  type="button"
                  class="orchid-switch"
                  class:active={messageAlerts}
                  onclick={() => (messageAlerts = !messageAlerts)}
                  role="switch"
                  aria-checked={messageAlerts}
                  aria-label="Alertas de Mensagens"
                >
                  <span class="switch-dot"></span>
                </button>
              </div>

              <div class="toggle-row">
                <div>
                  <span class="toggle-title">Avisos de Sala de Voz</span>
                  <span class="toggle-desc">
                    Indica quando participantes entram ou saem da sua sala de voz.
                  </span>
                </div>
                <button
                  type="button"
                  class="orchid-switch"
                  class:active={voiceJoinLeaveSounds}
                  onclick={() => (voiceJoinLeaveSounds = !voiceJoinLeaveSounds)}
                  role="switch"
                  aria-checked={voiceJoinLeaveSounds}
                  aria-label="Avisos de Sala de Voz"
                >
                  <span class="switch-dot"></span>
                </button>
              </div>
            </div>
          {/if}
        </div>
      </main>
    </div>
  </div>
{/if}

<style>
  .settings-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(5, 0, 18, 0.78);
    backdrop-filter: blur(10px);
    z-index: 2000;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 24px;
  }

  .border_component {
    position: relative;
  }

  .border_component::before {
    content: '';
    position: absolute;
    inset: 0;
    border-radius: inherit;
    padding: 1px;
    background: linear-gradient(
      180deg,
      rgba(172, 145, 255, 0.32) 0%,
      rgba(172, 145, 255, 0.08) 100%
    );
    -webkit-mask:
      linear-gradient(#fff 0 0) content-box,
      linear-gradient(#fff 0 0);
    mask:
      linear-gradient(#fff 0 0) content-box,
      linear-gradient(#fff 0 0);
    -webkit-mask-composite: xor;
    mask-composite: exclude;
    pointer-events: none;
  }

  .settings-studio-shell {
    width: 100%;
    max-width: 900px;
    height: 600px;
    max-height: 88vh;
    display: grid;
    grid-template-columns: 230px 1fr;
    background: rgba(13, 10, 33, 0.96);
    border-radius: 20px;
    box-shadow:
      0 32px 80px rgba(0, 0, 0, 0.8),
      0 0 60px rgba(94, 48, 255, 0.14);
    overflow: hidden;
  }

  /* COLUNA ESQUERDA: NAVEGAÇÃO */
  .settings-nav-pane {
    padding: 30px 18px;
    background: linear-gradient(165deg, rgba(94, 48, 255, 0.14) 0%, rgba(8, 0, 35, 0.9) 100%);
    border-right: 1px solid rgba(172, 145, 255, 0.14);
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .nav-eyebrow {
    font-family: 'Inconsolata', monospace;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: #babcd8;
    padding: 0 10px;
  }

  .nav-list {
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .nav-btn {
    width: 100%;
    text-align: left;
    padding: 10px 12px;
    border-radius: 10px;
    border: 1px solid transparent;
    background: transparent;
    color: #babcd8;
    font-size: 0.9rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .nav-btn:hover {
    color: #ededed;
    background: rgba(172, 145, 255, 0.08);
  }

  .nav-btn.active {
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #ededed;
    border-color: rgba(172, 145, 255, 0.35);
    box-shadow: 0 4px 14px rgba(94, 48, 255, 0.3);
  }

  .nav-bottom {
    margin-top: auto;
    padding-top: 12px;
    border-top: 1px solid rgba(172, 145, 255, 0.12);
  }

  .logout-btn {
    width: 100%;
    text-align: left;
    padding: 10px 12px;
    border-radius: 10px;
    border: 1px solid rgba(239, 68, 68, 0.25);
    background: rgba(239, 68, 68, 0.08);
    color: #f87171;
    font-size: 0.86rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .logout-btn:hover {
    background: rgba(239, 68, 68, 0.18);
    color: #ffffff;
  }

  /* COLUNA DIREITA: CONTEÚDO */
  .settings-content-pane {
    padding: 30px 36px;
    background: #0d0a21;
    display: flex;
    flex-direction: column;
    gap: 22px;
    min-height: 0;
  }

  .pane-header {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 16px;
    flex-shrink: 0;
  }

  .pane-title {
    font-size: 1.45rem;
    font-weight: 600;
    color: #ededed;
    letter-spacing: -0.025em;
    margin: 0 0 4px;
  }

  .pane-subtitle {
    font-size: 0.86rem;
    color: #9999a7;
    margin: 0;
  }

  .close-btn {
    width: 32px;
    height: 32px;
    border-radius: 8px;
    border: 1px solid rgba(172, 145, 255, 0.18);
    background: rgba(237, 237, 237, 0.04);
    color: #babcd8;
    font-size: 0.9rem;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.15s ease;
  }

  .close-btn:hover {
    background: rgba(172, 145, 255, 0.14);
    color: #ededed;
  }

  .pane-scroll-body {
    flex: 1;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: 18px;
    padding-right: 4px;
  }

  .clean-card {
    background: #080023;
    border-radius: 14px;
    padding: 18px 20px;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .account-user-row {
    display: flex;
    align-items: center;
    gap: 14px;
  }

  .account-avatar {
    width: 56px;
    height: 56px;
    border-radius: 50%;
    object-fit: cover;
    border: 2px solid rgba(172, 145, 255, 0.35);
  }

  .account-meta {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .account-display-name {
    font-size: 1.1rem;
    font-weight: 700;
    color: #ededed;
    margin: 0;
  }

  .account-handle {
    font-family: 'Inconsolata', monospace;
    font-size: 0.84rem;
    color: #9999a7;
  }

  .account-fields-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
    padding-top: 14px;
    border-top: 1px solid rgba(172, 145, 255, 0.12);
  }

  .info-item {
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .info-label {
    font-family: 'Inconsolata', monospace;
    font-size: 0.7rem;
    font-weight: 700;
    color: #9999a7;
    letter-spacing: 0.06em;
  }

  .info-value {
    font-size: 0.88rem;
    font-weight: 600;
    color: #ededed;
  }

  .form-grid-row {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 14px;
  }

  .field-group {
    display: flex;
    flex-direction: column;
    gap: 7px;
  }

  .label-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .field-label {
    font-family: 'Inconsolata', monospace;
    font-size: 0.74rem;
    font-weight: 700;
    color: #babcd8;
    letter-spacing: 0.06em;
  }

  .val-tag {
    font-family: 'Inconsolata', monospace;
    font-size: 0.78rem;
    font-weight: 700;
    color: #ac91ff;
  }

  .input-box {
    display: flex;
    align-items: center;
    background: rgba(237, 237, 237, 0.06);
    border: 1px solid rgba(172, 145, 255, 0.18);
    border-radius: 10px;
    padding: 0 12px;
    height: 42px;
  }

  .clean-select {
    width: 100%;
    background: transparent;
    border: none;
    outline: none;
    color: #ededed;
    font-size: 0.86rem;
    font-family: inherit;
    cursor: pointer;
  }

  .clean-select option {
    background: #0d0a21;
    color: #ededed;
  }

  .orchid-slider {
    width: 100%;
    accent-color: #8e6fff;
    cursor: pointer;
  }

  .mic-test-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }

  .card-heading {
    font-size: 0.95rem;
    font-weight: 600;
    color: #ededed;
    margin: 0 0 2px;
  }

  .card-sub {
    font-size: 0.8rem;
    color: #9999a7;
    margin: 0;
  }

  .meter-track {
    width: 100%;
    height: 8px;
    border-radius: 999px;
    background: rgba(237, 237, 237, 0.08);
    overflow: hidden;
  }

  .meter-fill {
    height: 100%;
    background: linear-gradient(90deg, #8e6fff, #ddff6f);
    border-radius: 999px;
    transition: width 0.1s ease;
  }

  .mode-pills-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
  }

  .mode-choice-btn {
    height: 40px;
    border-radius: 10px;
    background: rgba(237, 237, 237, 0.05);
    border: 1px solid rgba(172, 145, 255, 0.16);
    color: #babcd8;
    font-size: 0.84rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .mode-choice-btn.active {
    background: rgba(142, 111, 255, 0.16);
    border-color: #ac91ff;
    color: #ededed;
  }

  .toggles-stack {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .toggle-row,
  .keybind-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    padding: 12px 14px;
    border-radius: 12px;
    background: rgba(8, 0, 35, 0.55);
    border: 1px solid rgba(172, 145, 255, 0.12);
  }

  .toggle-title {
    display: block;
    font-size: 0.9rem;
    font-weight: 600;
    color: #ededed;
    margin-bottom: 2px;
  }

  .toggle-desc {
    display: block;
    font-size: 0.78rem;
    color: #9999a7;
  }

  .orchid-switch {
    width: 44px;
    height: 24px;
    border-radius: 999px;
    background: rgba(237, 237, 237, 0.14);
    border: 1px solid rgba(172, 145, 255, 0.25);
    padding: 2px;
    cursor: pointer;
    display: flex;
    align-items: center;
    transition: all 0.18s ease;
    flex-shrink: 0;
  }

  .orchid-switch.active {
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    border-color: #ac91ff;
  }

  .switch-dot {
    width: 18px;
    height: 18px;
    border-radius: 50%;
    background: #ededed;
    transition: transform 0.18s ease;
  }

  .orchid-switch.active .switch-dot {
    transform: translateX(20px);
  }

  /* Temas & Ícones */
  .theme-cards-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
  }

  .theme-choice-card {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 12px 14px;
    border-radius: 12px;
    background: rgba(8, 0, 35, 0.6);
    border: 1px solid rgba(172, 145, 255, 0.16);
    color: #babcd8;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .theme-choice-card.active {
    border-color: #ac91ff;
    background: rgba(142, 111, 255, 0.16);
    color: #ededed;
  }

  .theme-preview-circle {
    width: 22px;
    height: 22px;
    border-radius: 50%;
    border: 2px solid rgba(172, 145, 255, 0.4);
  }

  .theme-preview-circle.orchid-dark {
    background: #080023;
  }

  .theme-preview-circle.ash-indigo {
    background: #161036;
  }

  .theme-preview-circle.orchid-light {
    background: #f5f0ff;
  }

  .theme-name {
    font-size: 0.86rem;
    font-weight: 600;
  }

  .icons-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
  }

  .icon-choice-btn {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8px;
    padding: 12px 8px;
    border-radius: 12px;
    background: rgba(8, 0, 35, 0.55);
    border: 1px solid rgba(172, 145, 255, 0.14);
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .icon-choice-btn:hover {
    border-color: rgba(172, 145, 255, 0.4);
    background: rgba(142, 111, 255, 0.1);
  }

  .icon-choice-btn.active {
    border-color: #ddff6f;
    background: rgba(142, 111, 255, 0.18);
    box-shadow: 0 0 0 2px rgba(221, 255, 111, 0.2);
  }

  .icon-squircle-preview {
    width: 46px;
    height: 46px;
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.35);
    flex-shrink: 0;
  }

  .icon-name {
    font-size: 0.74rem;
    color: #ededed;
    font-weight: 600;
    text-align: center;
    line-height: 1.2;
  }

  /* Atalhos */
  .keybind-record-btn {
    height: 36px;
    padding: 0 14px;
    border-radius: 8px;
    background: rgba(142, 111, 255, 0.14);
    border: 1px solid rgba(172, 145, 255, 0.35);
    color: #ededed;
    font-family: 'Inconsolata', monospace;
    font-size: 0.82rem;
    font-weight: 700;
    cursor: pointer;
  }

  .keybind-record-btn.recording {
    border-color: #ddff6f;
    color: #ddff6f;
  }

  .kbd-badge {
    font-family: 'Inconsolata', monospace;
    font-size: 0.8rem;
    font-weight: 700;
    color: #babcd8;
    background: rgba(237, 237, 237, 0.06);
    border: 1px solid rgba(172, 145, 255, 0.2);
    padding: 6px 12px;
    border-radius: 8px;
  }

  .btn-ghost {
    height: 38px;
    padding: 0 16px;
    border-radius: 999px;
    background: transparent;
    border: 1px solid rgba(172, 145, 255, 0.25);
    color: #babcd8;
    font-size: 0.82rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .btn-ghost:hover {
    background: rgba(172, 145, 255, 0.12);
    color: #ededed;
  }

  .btn-primary-orchid {
    height: 38px;
    padding: 0 20px;
    border-radius: 999px;
    border: 1px solid rgba(172, 145, 255, 0.45);
    background-image: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #ededed;
    font-size: 0.84rem;
    font-weight: 600;
    cursor: pointer;
    box-shadow: 0 6px 20px rgba(94, 48, 255, 0.35);
    transition: all 0.18s ease;
  }

  .btn-primary-orchid:hover {
    transform: translateY(-1px);
    filter: brightness(1.06);
  }
</style>
