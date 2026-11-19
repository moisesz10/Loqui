<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import type { InputMode } from '../../domain/models/audio-settings';

  let searchQuery = $state('');
  let isRecordingKey = $state(false);
  let isTestingMic = $state(false);
  let micVolumeMeter = $state(0);
  let testIntervalId: number | null = null;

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

  function toggleMicTest() {
    isTestingMic = !isTestingMic;
    if (isTestingMic) {
      testIntervalId = window.setInterval(() => {
        // Simula medidor de áudio ativo
        micVolumeMeter = Math.min(100, Math.floor(Math.random() * 60) + 20);
      }, 100);
    } else {
      if (testIntervalId) clearInterval(testIntervalId);
      micVolumeMeter = 0;
    }
  }
</script>

<svelte:window onkeydown={handleKeyCapture} />

{#if appState.isSettingsOpen}
  <div
    class="settings-overlay"
    role="dialog"
    aria-modal="true"
    aria-label="Configurações do Usuário"
  >
    <!-- Sidebar de Navegação das Configurações (Estilo Discord) -->
    <aside class="settings-sidebar">
      <div class="sidebar-inner">
        <!-- Campo de Pesquisa -->
        <div class="search-box">
          <svg
            width="14"
            height="14"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2.5"
          >
            <circle cx="11" cy="11" r="8" />
            <line x1="21" y1="21" x2="16.65" y2="16.65" />
          </svg>
          <input type="text" placeholder="Pesquisar" bind:value={searchQuery} />
        </div>

        <nav class="settings-nav">
          <!-- Grupo: Configurações de Usuário -->
          <div class="nav-section">
            <span class="section-title">Configurações de Usuário</span>

            <button
              class="nav-item"
              class:active={appState.activeSettingsTab === 'account'}
              onclick={() => appState.setSettingsTab('account')}
            >
              <svg
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2" />
                <circle cx="12" cy="7" r="4" />
              </svg>
              <span>Minha Conta</span>
            </button>

            <button
              class="nav-item sub-item"
              class:active={appState.activeSettingsTab === 'account'}
              onclick={() => appState.setSettingsTab('account')}
            >
              <span class="sub-line"></span>
              <span>Informações da Conta</span>
            </button>

            <button class="nav-item sub-item">
              <span class="sub-line"></span>
              <span>Senha & Segurança</span>
            </button>

            <button class="nav-item">
              <svg
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" />
              </svg>
              <span>Privacidade & Dados</span>
              <span class="new-pill">NOVO</span>
            </button>

            <button
              class="nav-item"
              class:active={appState.activeSettingsTab === 'notifications'}
              onclick={() => appState.setSettingsTab('notifications')}
            >
              <svg
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9" />
                <path d="M13.73 21a2 2 0 0 1-3.46 0" />
              </svg>
              <span>Notificações</span>
            </button>
          </div>

          <div class="section-divider"></div>

          <!-- Grupo: Experiência & Aplicativo -->
          <div class="nav-section">
            <span class="section-title">Experiência</span>

            <button
              class="nav-item"
              class:active={appState.activeSettingsTab === 'voice'}
              onclick={() => appState.setSettingsTab('voice')}
            >
              <svg
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z" />
                <path d="M19 10v2a7 7 0 0 1-14 0v-2" />
                <line x1="12" y1="19" x2="12" y2="22" />
              </svg>
              <span>Voz & Vídeo</span>
            </button>

            <button
              class="nav-item"
              class:active={appState.activeSettingsTab === 'appearance'}
              onclick={() => appState.setSettingsTab('appearance')}
            >
              <svg
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <circle cx="12" cy="12" r="10" />
                <path d="M12 2a14.5 14.5 0 0 0 0 20 10 10 0 0 0 0-20" />
              </svg>
              <span>Aparência</span>
            </button>

            <button
              class="nav-item"
              class:active={appState.activeSettingsTab === 'keybinds'}
              onclick={() => appState.setSettingsTab('keybinds')}
            >
              <svg
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <rect x="2" y="4" width="20" height="16" rx="2" />
                <path
                  d="M6 8h.01M10 8h.01M14 8h.01M18 8h.01M6 12h.01M10 12h.01M14 12h.01M18 12h.01M7 16h10"
                />
              </svg>
              <span>Atalhos de Teclado</span>
            </button>

            <button
              class="nav-item"
              class:active={appState.activeSettingsTab === 'performance'}
              onclick={() => appState.setSettingsTab('performance')}
            >
              <svg
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2" />
              </svg>
              <span>Jogos & Desempenho</span>
            </button>
          </div>

          <div class="section-divider"></div>

          <!-- Grupo: Sistema e Sair -->
          <div class="nav-section">
            <button class="nav-item logout-btn" onclick={() => appState.closeSettings()}>
              <svg
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
                <polyline points="16 17 21 12 16 7" />
                <line x1="21" y1="12" x2="9" y2="12" />
              </svg>
              <span>Sair da Conta</span>
            </button>
          </div>
        </nav>

        <!-- Rodapé da Sidebar -->
        <footer class="sidebar-footer">
          <div class="build-info">stable 1.0.0 (x64) • Loqui Core</div>
          <div class="build-links">Privacidade • Termos de Uso</div>
        </footer>
      </div>
    </aside>

    <!-- Conteúdo Principal da Aba Selecionada -->
    <main class="settings-content">
      <div class="content-wrapper">
        <!-- Botão de Fechar Estilo Discord (ESC) -->
        <div class="esc-wrapper">
          <button
            class="esc-btn"
            onclick={() => appState.closeSettings()}
            aria-label="Fechar configurações"
          >
            <svg
              width="18"
              height="18"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2.5"
            >
              <line x1="18" y1="6" x2="6" y2="18" />
              <line x1="6" y1="6" x2="18" y2="18" />
            </svg>
          </button>
          <span class="esc-text">ESC</span>
        </div>

        {#if appState.activeSettingsTab === 'voice'}
          <!-- ABA: VOZ & VÍDEO -->
          <section class="tab-pane">
            <h1 class="page-title">Configurações de Voz</h1>

            <!-- Seleção de Dispositivos e Volumes -->
            <div class="grid-2-cols">
              <div class="field-item">
                <label for="input-device-select" class="field-title">Dispositivo de Entrada</label>
                <select id="input-device-select" class="custom-select">
                  <option>Microfone Padrão do Sistema</option>
                  <option>Headset Gamer (USB Audio)</option>
                  <option>Microfone Condensador Realtek</option>
                </select>

                <div class="volume-slider-group">
                  <span class="slider-label">Volume de Entrada</span>
                  <input type="range" min="0" max="100" value="100" class="custom-range" />
                </div>
              </div>

              <div class="field-item">
                <label for="output-device-select" class="field-title">Dispositivo de Saída</label>
                <select id="output-device-select" class="custom-select">
                  <option>Alto-falantes / Fone de Ouvido Padrão</option>
                  <option>Fones de Ouvido USB</option>
                  <option>Áudio Digital HDMI</option>
                </select>

                <div class="volume-slider-group">
                  <span class="slider-label">Volume de Saída</span>
                  <input type="range" min="0" max="100" value="85" class="custom-range" />
                </div>
              </div>
            </div>

            <!-- Teste de Microfone -->
            <div class="setting-box test-mic-box">
              <span class="field-title">Teste de Microfone</span>
              <p class="box-desc">
                Está tendo problemas? Faça um teste para ver se o seu microfone está captando com
                clareza.
              </p>
              <div class="mic-test-row">
                <button class="test-btn" class:testing={isTestingMic} onclick={toggleMicTest}>
                  {isTestingMic ? 'Parar Teste' : 'Verificar Microfone'}
                </button>
                <div class="meter-bar-track">
                  <div
                    class="meter-bar-fill"
                    style={`width: ${isTestingMic ? micVolumeMeter : 0}%`}
                  ></div>
                </div>
              </div>
            </div>

            <div class="content-divider"></div>

            <!-- Modo de Entrada: Push-to-Talk vs Detecção de Voz -->
            <div class="setting-box">
              <span class="field-title">Modo de Entrada</span>
              <div class="radio-cards-row">
                <button
                  class="radio-card"
                  class:selected={appState.audioSettings.inputMode === 'push-to-talk'}
                  onclick={() => handleModeChange('push-to-talk')}
                >
                  <div class="radio-circle"></div>
                  <div class="card-texts">
                    <span class="card-main">Push-to-Talk (Recomendado para Jogadores)</span>
                    <span class="card-sub">
                      Transmite áudio exclusivamente ao segurar a tecla configurada.
                    </span>
                  </div>
                </button>

                <button
                  class="radio-card"
                  class:selected={appState.audioSettings.inputMode === 'voice-activity'}
                  onclick={() => handleModeChange('voice-activity')}
                >
                  <div class="radio-circle"></div>
                  <div class="card-texts">
                    <span class="card-main">Detecção de Voz (Automático)</span>
                    <span class="card-sub">
                      Abre o microfone automaticamente sempre que você falar.
                    </span>
                  </div>
                </button>
              </div>
            </div>

            <!-- Configuração de Tecla de Push-to-Talk -->
            {#if appState.audioSettings.inputMode === 'push-to-talk'}
              <div class="setting-box keybind-section">
                <span class="field-title">Atalho de Teclado (Push-to-Talk)</span>
                <div class="keybind-row">
                  <div class="key-badge">
                    {isRecordingKey ? 'Pressione a tecla...' : appState.audioSettings.pushToTalkKey}
                  </div>
                  <button
                    class="record-btn"
                    class:recording={isRecordingKey}
                    onclick={() => (isRecordingKey = true)}
                  >
                    {isRecordingKey ? 'Aguardando...' : 'Gravar Atalho'}
                  </button>
                </div>
                <span class="box-desc">
                  Este atalho funciona globalmente mesmo com CS2, Valorant, LoL ou qualquer jogo em
                  tela cheia.
                </span>
              </div>
            {/if}

            <div class="content-divider"></div>

            <!-- Cancelamento e Processamento de Áudio -->
            <div class="setting-box">
              <span class="field-title">Processamento de Voz Avançado</span>

              <div class="switch-row">
                <div class="switch-info">
                  <span class="switch-title">Supressão de Ruído de Fundo (Ultra-leve)</span>
                  <span class="switch-desc">
                    Elimina ruídos de cliques de teclado mecânico e ventoinha com menos de 0.2% de
                    CPU.
                  </span>
                </div>
                <button
                  class="toggle-switch"
                  class:active={appState.audioSettings.noiseSuppressionEnabled}
                  onclick={toggleNoiseSuppression}
                  role="switch"
                  aria-label="Ativar supressão de ruído"
                  aria-checked={appState.audioSettings.noiseSuppressionEnabled}
                >
                  <span class="toggle-knob"></span>
                </button>
              </div>

              <div class="switch-row">
                <div class="switch-info">
                  <span class="switch-title">Cancelamento de Eco</span>
                  <span class="switch-desc">
                    Evita retorno de áudio para seus amigos caso você use caixas de som ou volume
                    alto.
                  </span>
                </div>
                <button
                  class="toggle-switch"
                  class:active={appState.audioSettings.echoCancellationEnabled}
                  onclick={toggleEchoCancellation}
                  role="switch"
                  aria-label="Ativar cancelamento de eco"
                  aria-checked={appState.audioSettings.echoCancellationEnabled}
                >
                  <span class="toggle-knob"></span>
                </button>
              </div>
            </div>
          </section>
        {:else if appState.activeSettingsTab === 'account'}
          <!-- ABA: MINHA CONTA -->
          <section class="tab-pane">
            <h1 class="page-title">Minha Conta</h1>

            <div class="profile-card">
              <div class="profile-banner"></div>
              <div class="profile-body">
                <div class="profile-avatar-row">
                  <img src={appState.currentUser.avatarUrl} alt="Avatar" class="profile-avatar" />
                  <button class="edit-profile-btn">Editar Perfil do Usuário</button>
                </div>
                <div class="profile-details-box">
                  <div class="detail-row">
                    <div>
                      <span class="detail-label">Nome de Exibição</span>
                      <span class="detail-val">{appState.currentUser.displayName}</span>
                    </div>
                    <button class="small-edit-btn">Editar</button>
                  </div>
                  <div class="detail-row">
                    <div>
                      <span class="detail-label">Nome de Usuário</span>
                      <span class="detail-val">@{appState.currentUser.username}</span>
                    </div>
                    <button class="small-edit-btn">Editar</button>
                  </div>
                  <div class="detail-row">
                    <div>
                      <span class="detail-label">E-mail</span>
                      <span class="detail-val">player@loqui.gg</span>
                    </div>
                    <button class="small-edit-btn">Revelar</button>
                  </div>
                </div>
              </div>
            </div>
          </section>
        {:else if appState.activeSettingsTab === 'performance'}
          <!-- ABA: JOGOS & DESEMPENHO -->
          <section class="tab-pane">
            <h1 class="page-title">Jogos & Desempenho</h1>

            <div class="perf-stats-card">
              <div class="perf-metric">
                <span class="metric-num">~38 MB</span>
                <span class="metric-label">Consumo Atual de RAM</span>
              </div>
              <div class="perf-metric">
                <span class="metric-num">0.1%</span>
                <span class="metric-label">Impacto de CPU</span>
              </div>
              <div class="perf-metric highlight">
                <span class="metric-num">0 FPS</span>
                <span class="metric-label">Perda em Jogos</span>
              </div>
            </div>

            <div class="setting-box">
              <span class="field-title">Otimizações Nativas de Jogos</span>
              <div class="switch-row">
                <div class="switch-info">
                  <span class="switch-title">Modo Gamer de Baixa Latência</span>
                  <span class="switch-desc">
                    Desativa animações e suspende renderizações pesadas sempre que um jogo for
                    detectado em tela cheia.
                  </span>
                </div>
                <button
                  class="toggle-switch active"
                  role="switch"
                  aria-label="Ativar Modo Gamer"
                  aria-checked="true"
                >
                  <span class="toggle-knob"></span>
                </button>
              </div>

              <div class="switch-row">
                <div class="switch-info">
                  <span class="switch-title">Minimizar para a Bandeja (System Tray)</span>
                  <span class="switch-desc">
                    Ao fechar a janela, mantém o áudio funcionando em segundo plano sem gastar
                    recursos visuais.
                  </span>
                </div>
                <button
                  class="toggle-switch active"
                  role="switch"
                  aria-label="Ativar minimizar na bandeja"
                  aria-checked="true"
                >
                  <span class="toggle-knob"></span>
                </button>
              </div>
            </div>
          </section>
        {:else if appState.activeSettingsTab === 'appearance'}
          <!-- ABA: APARÊNCIA & TEMAS (CONFORME SOLICITADO) -->
          <section class="tab-pane">
            <h1 class="page-title">Tema</h1>

            <!-- Opção: Same as Device Theme -->
            <div class="theme-toggle-row">
              <div class="theme-toggle-info">
                <span class="theme-toggle-title">Usar Tema do Dispositivo</span>
                <span class="theme-toggle-desc">
                  Sincroniza com o modo claro ou escuro do seu sistema operacional.
                </span>
              </div>
              <button
                class="toggle-switch"
                class:active={appState.sameAsDeviceTheme}
                onclick={() => appState.toggleSameAsDeviceTheme()}
                role="switch"
                aria-label="Sincronizar tema com o dispositivo"
                aria-checked={appState.sameAsDeviceTheme}
              >
                <span class="toggle-knob"></span>
              </button>
            </div>

            <div class="content-divider"></div>

            <!-- Seção: Default Themes -->
            <div class="theme-swatches-section">
              <span class="field-title">Temas Padrão</span>

              <div class="swatches-grid">
                <!-- 1. Light -->
                <div class="swatch-container">
                  <button
                    class="swatch-btn swatch-light"
                    class:selected={!appState.sameAsDeviceTheme &&
                      appState.currentTheme === 'light'}
                    onclick={() => {
                      if (appState.sameAsDeviceTheme) appState.toggleSameAsDeviceTheme();
                      appState.setTheme('light');
                    }}
                    aria-label="Tema Claro (Light)"
                  >
                    {#if !appState.sameAsDeviceTheme && appState.currentTheme === 'light'}
                      <div class="check-badge">
                        <svg
                          width="12"
                          height="12"
                          viewBox="0 0 24 24"
                          fill="none"
                          stroke="#ffffff"
                          stroke-width="3"
                        >
                          <polyline points="20 6 9 17 4 12" />
                        </svg>
                      </div>
                    {/if}
                  </button>
                  <span class="swatch-tooltip">Light</span>
                </div>

                <!-- 2. Ash -->
                <div class="swatch-container">
                  <button
                    class="swatch-btn swatch-ash"
                    class:selected={!appState.sameAsDeviceTheme && appState.currentTheme === 'ash'}
                    onclick={() => {
                      if (appState.sameAsDeviceTheme) appState.toggleSameAsDeviceTheme();
                      appState.setTheme('ash');
                    }}
                    aria-label="Tema Ash"
                  >
                    {#if !appState.sameAsDeviceTheme && appState.currentTheme === 'ash'}
                      <div class="check-badge">
                        <svg
                          width="12"
                          height="12"
                          viewBox="0 0 24 24"
                          fill="none"
                          stroke="#ffffff"
                          stroke-width="3"
                        >
                          <polyline points="20 6 9 17 4 12" />
                        </svg>
                      </div>
                    {/if}
                  </button>
                  <span class="swatch-tooltip">Ash</span>
                </div>

                <!-- 3. Dark -->
                <div class="swatch-container">
                  <button
                    class="swatch-btn swatch-dark"
                    class:selected={!appState.sameAsDeviceTheme && appState.currentTheme === 'dark'}
                    onclick={() => {
                      if (appState.sameAsDeviceTheme) appState.toggleSameAsDeviceTheme();
                      appState.setTheme('dark');
                    }}
                    aria-label="Tema Escuro (Dark)"
                  >
                    {#if !appState.sameAsDeviceTheme && appState.currentTheme === 'dark'}
                      <div class="check-badge">
                        <svg
                          width="12"
                          height="12"
                          viewBox="0 0 24 24"
                          fill="none"
                          stroke="#ffffff"
                          stroke-width="3"
                        >
                          <polyline points="20 6 9 17 4 12" />
                        </svg>
                      </div>
                    {/if}
                  </button>
                  <span class="swatch-tooltip">Dark</span>
                </div>

                <!-- 4. Midnight (Onyx / AMOLED) -->
                <div class="swatch-container">
                  <button
                    class="swatch-btn swatch-midnight"
                    class:selected={!appState.sameAsDeviceTheme &&
                      appState.currentTheme === 'midnight'}
                    onclick={() => {
                      if (appState.sameAsDeviceTheme) appState.toggleSameAsDeviceTheme();
                      appState.setTheme('midnight');
                    }}
                    aria-label="Tema Midnight (AMOLED)"
                  >
                    {#if !appState.sameAsDeviceTheme && appState.currentTheme === 'midnight'}
                      <div class="check-badge">
                        <svg
                          width="12"
                          height="12"
                          viewBox="0 0 24 24"
                          fill="none"
                          stroke="#ffffff"
                          stroke-width="3"
                        >
                          <polyline points="20 6 9 17 4 12" />
                        </svg>
                      </div>
                    {/if}
                  </button>
                  <span class="swatch-tooltip">Midnight</span>
                </div>

                <!-- 5. Automatic / Sync -->
                <div class="swatch-container">
                  <button
                    class="swatch-btn swatch-sync"
                    class:selected={appState.sameAsDeviceTheme}
                    onclick={() => {
                      if (!appState.sameAsDeviceTheme) appState.toggleSameAsDeviceTheme();
                    }}
                    aria-label="Sincronizar com Computador"
                  >
                    <svg
                      width="22"
                      height="22"
                      viewBox="0 0 24 24"
                      fill="none"
                      stroke="#2b2d31"
                      stroke-width="2.5"
                    >
                      <polyline points="23 4 23 10 17 10" />
                      <polyline points="1 20 1 14 7 14" />
                      <path
                        d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"
                      />
                    </svg>
                    {#if appState.sameAsDeviceTheme}
                      <div class="check-badge">
                        <svg
                          width="12"
                          height="12"
                          viewBox="0 0 24 24"
                          fill="none"
                          stroke="#ffffff"
                          stroke-width="3"
                        >
                          <polyline points="20 6 9 17 4 12" />
                        </svg>
                      </div>
                    {/if}
                  </button>
                  <span class="swatch-tooltip">Automático</span>
                </div>
              </div>
            </div>
          </section>
        {:else}
          <!-- OUTRAS ABAS -->
          <section class="tab-pane">
            <h1 class="page-title">Notificações</h1>
            <p class="box-desc">Configurações de som e alertas em tempo real.</p>
          </section>
        {/if}
      </div>
    </main>
  </div>
{/if}

<style>
  .settings-overlay {
    position: fixed;
    inset: 0;
    z-index: 9999;
    display: flex;
    background-color: var(--bg-settings-content, #313338);
    color: var(--text-primary, #dbdee1);
    font-family: inherit;
    overflow: hidden;
    transition:
      background-color 0.2s ease,
      color 0.2s ease;
  }

  /* SIDEBAR ESQUERDA (ESTILO DISCORD) */
  .settings-sidebar {
    width: 240px;
    background-color: var(--bg-settings-sidebar, #2b2d31);
    display: flex;
    justify-content: flex-end;
    flex-shrink: 0;
    border-right: 1px solid var(--border-subtle, #1f2023);
    transition: background-color 0.2s ease;
  }

  .sidebar-inner {
    width: 218px;
    padding: 60px 6px 40px 16px;
    display: flex;
    flex-direction: column;
    overflow-y: auto;
  }

  .search-box {
    display: flex;
    align-items: center;
    gap: 8px;
    background-color: #1e1f22;
    padding: 6px 10px;
    border-radius: 4px;
    margin-bottom: 12px;
    color: #949ba4;
  }

  .search-box input {
    background: transparent;
    border: none;
    color: #dbdee1;
    font-size: 13px;
    outline: none;
    width: 100%;
  }

  .search-box input::placeholder {
    color: #949ba4;
  }

  .settings-nav {
    display: flex;
    flex-direction: column;
    gap: 4px;
    flex: 1;
  }

  .nav-section {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .section-title {
    font-size: 11px;
    font-weight: 700;
    color: #949ba4;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    padding: 6px 10px;
  }

  .nav-item {
    display: flex;
    align-items: center;
    gap: 10px;
    width: 100%;
    padding: 7px 10px;
    border-radius: 4px;
    border: none;
    background: transparent;
    color: #b5bac1;
    font-size: 14px;
    font-weight: 500;
    cursor: pointer;
    text-align: left;
    transition: all 0.15s ease;
  }

  .nav-item:hover {
    background-color: #35373c;
    color: #dbdee1;
  }

  .nav-item.active {
    background-color: #404249;
    color: #ffffff;
    font-weight: 600;
  }

  .nav-item.sub-item {
    padding-left: 28px;
    font-size: 13px;
    position: relative;
  }

  .sub-line {
    position: absolute;
    left: 18px;
    top: 0;
    bottom: 0;
    width: 2px;
    background-color: #3f4147;
  }

  .nav-item.active .sub-line {
    background-color: #ffffff;
  }

  .new-pill {
    background-color: #5865f2;
    color: #ffffff;
    font-size: 9px;
    font-weight: 700;
    padding: 1px 5px;
    border-radius: 8px;
    margin-left: auto;
  }

  .section-divider {
    height: 1px;
    background-color: #3f4147;
    margin: 8px 10px;
  }

  .logout-btn {
    color: #f23f43;
  }

  .logout-btn:hover {
    background-color: rgba(242, 63, 67, 0.1);
    color: #f23f43;
  }

  .sidebar-footer {
    padding: 16px 10px 0 10px;
    font-size: 11px;
    color: #949ba4;
    line-height: 1.5;
  }

  .build-links {
    color: #00a8fc;
    cursor: pointer;
  }

  /* CONTEÚDO PRINCIPAL (DIREITA) */
  .settings-content {
    flex: 1;
    background-color: var(--bg-settings-content, #313338);
    overflow-y: auto;
    position: relative;
    padding: 60px 40px 60px 40px;
    transition: background-color 0.2s ease;
  }

  .content-wrapper {
    max-width: 660px;
    position: relative;
  }

  /* BOTÃO ESC */
  .esc-wrapper {
    position: fixed;
    top: 50px;
    right: max(40px, calc(100vw - 940px));
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;
    user-select: none;
    z-index: 10;
  }

  .esc-btn {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    border: 2px solid #b5bac1;
    background: transparent;
    color: #b5bac1;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .esc-btn:hover {
    background-color: rgba(255, 255, 255, 0.1);
    color: #ffffff;
    border-color: #ffffff;
  }

  .esc-text {
    font-size: 11px;
    font-weight: 700;
    color: #b5bac1;
    letter-spacing: 0.05em;
  }

  /* PÁGINAS / ABAS */
  .page-title {
    font-size: 20px;
    font-weight: 700;
    color: #f2f3f5;
    margin: 0 0 24px 0;
  }

  .field-title {
    display: block;
    font-size: 12px;
    font-weight: 700;
    color: #b5bac1;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 8px;
  }

  .grid-2-cols {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 20px;
    margin-bottom: 24px;
  }

  .custom-select {
    width: 100%;
    background-color: #1e1f22;
    border: 1px solid #1e1f22;
    border-radius: 4px;
    color: #dbdee1;
    padding: 10px 12px;
    font-size: 14px;
    outline: none;
    cursor: pointer;
  }

  .volume-slider-group {
    margin-top: 14px;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .slider-label {
    font-size: 12px;
    color: #949ba4;
  }

  .custom-range {
    width: 100%;
    accent-color: #10b981;
    cursor: pointer;
  }

  .setting-box {
    margin-bottom: 24px;
  }

  .box-desc {
    font-size: 13px;
    color: #949ba4;
    line-height: 1.4;
    margin: 4px 0 12px 0;
  }

  /* TESTE DE MIC */
  .test-mic-box {
    background-color: #2b2d31;
    border: 1px solid #232428;
    border-radius: 8px;
    padding: 16px;
  }

  .mic-test-row {
    display: flex;
    align-items: center;
    gap: 16px;
    margin-top: 10px;
  }

  .test-btn {
    background-color: #10b981;
    color: #ffffff;
    border: none;
    border-radius: 4px;
    padding: 8px 16px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    transition: background-color 0.15s;
    white-space: nowrap;
  }

  .test-btn.testing {
    background-color: #ef4444;
  }

  .meter-bar-track {
    flex: 1;
    height: 12px;
    background-color: #1e1f22;
    border-radius: 6px;
    overflow: hidden;
  }

  .meter-bar-fill {
    height: 100%;
    background: linear-gradient(90deg, #10b981, #f59e0b, #ef4444);
    border-radius: 6px;
    transition: width 0.1s ease;
  }

  .content-divider {
    height: 1px;
    background-color: #3f4147;
    margin: 24px 0;
  }

  /* RADIO CARDS */
  .radio-cards-row {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
  }

  .radio-card {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    background-color: #2b2d31;
    border: 2px solid #2b2d31;
    border-radius: 6px;
    padding: 14px;
    cursor: pointer;
    text-align: left;
    transition: all 0.15s ease;
  }

  .radio-card:hover {
    background-color: #35373c;
  }

  .radio-card.selected {
    border-color: #10b981;
    background-color: rgba(16, 185, 129, 0.08);
  }

  .radio-circle {
    width: 18px;
    height: 18px;
    border-radius: 50%;
    border: 2px solid #949ba4;
    margin-top: 2px;
    flex-shrink: 0;
  }

  .radio-card.selected .radio-circle {
    border-color: #10b981;
    background-color: #10b981;
    box-shadow: inset 0 0 0 3px #2b2d31;
  }

  .card-texts {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .card-main {
    font-size: 14px;
    font-weight: 600;
    color: #f2f3f5;
  }

  .card-sub {
    font-size: 12px;
    color: #949ba4;
    line-height: 1.35;
  }

  /* KEYBIND SECTION */
  .keybind-row {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 8px;
  }

  .key-badge {
    background-color: #1e1f22;
    border: 1px solid #3f4147;
    color: #10b981;
    font-family: monospace;
    font-weight: 700;
    font-size: 14px;
    padding: 8px 16px;
    border-radius: 6px;
  }

  .record-btn {
    background-color: #4e5058;
    color: #ffffff;
    border: none;
    padding: 8px 16px;
    border-radius: 4px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
  }

  .record-btn.recording {
    background-color: #ef4444;
  }

  /* SWITCH ROWS */
  .switch-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 14px 0;
    border-bottom: 1px solid #3f4147;
  }

  .switch-row:last-child {
    border-bottom: none;
  }

  .switch-info {
    display: flex;
    flex-direction: column;
    gap: 3px;
    max-width: 500px;
  }

  .switch-title {
    font-size: 14px;
    font-weight: 600;
    color: #f2f3f5;
  }

  .switch-desc {
    font-size: 12px;
    color: #949ba4;
    line-height: 1.35;
  }

  .toggle-switch {
    width: 42px;
    height: 24px;
    background-color: #80848e;
    border-radius: 12px;
    border: none;
    position: relative;
    cursor: pointer;
    transition: background-color 0.2s;
    flex-shrink: 0;
  }

  .toggle-switch.active {
    background-color: #10b981;
  }

  .toggle-knob {
    width: 18px;
    height: 18px;
    background-color: #ffffff;
    border-radius: 50%;
    position: absolute;
    top: 3px;
    left: 3px;
    transition: transform 0.2s;
  }

  .toggle-switch.active .toggle-knob {
    transform: translateX(18px);
  }

  /* PROFILE CARD */
  .profile-card {
    background-color: #1e1f22;
    border-radius: 8px;
    overflow: hidden;
  }

  .profile-banner {
    height: 100px;
    background: linear-gradient(135deg, #10b981, #059669);
  }

  .profile-body {
    padding: 16px;
  }

  .profile-avatar-row {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    margin-top: -50px;
    margin-bottom: 16px;
  }

  .profile-avatar {
    width: 80px;
    height: 80px;
    border-radius: 50%;
    border: 6px solid #1e1f22;
    background-color: #2b2d31;
  }

  .edit-profile-btn {
    background-color: #5865f2;
    color: #ffffff;
    border: none;
    padding: 8px 16px;
    border-radius: 4px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
  }

  .profile-details-box {
    background-color: #2b2d31;
    border-radius: 8px;
    padding: 12px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .detail-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .detail-label {
    display: block;
    font-size: 11px;
    font-weight: 700;
    color: #b5bac1;
    text-transform: uppercase;
  }

  .detail-val {
    font-size: 14px;
    color: #f2f3f5;
  }

  .small-edit-btn {
    background-color: #4e5058;
    color: #ffffff;
    border: none;
    padding: 5px 12px;
    border-radius: 4px;
    font-size: 12px;
    cursor: pointer;
  }

  /* PERF STATS CARD */
  .perf-stats-card {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 14px;
    background-color: #2b2d31;
    border: 1px solid #1e1f22;
    border-radius: 8px;
    padding: 20px;
    margin-bottom: 24px;
  }

  .perf-metric {
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    gap: 4px;
  }

  .metric-num {
    font-size: 24px;
    font-weight: 800;
    color: #ffffff;
  }

  .perf-metric.highlight .metric-num {
    color: #10b981;
  }

  .metric-label {
    font-size: 12px;
    color: #949ba4;
  }

  /* ESTILOS DOS TEMAS (EXATAMENTE COMO NA IMAGEM) */
  .theme-toggle-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 0;
  }

  .theme-toggle-info {
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .theme-toggle-title {
    font-size: 15px;
    font-weight: 600;
    color: #f2f3f5;
  }

  .theme-toggle-desc {
    font-size: 13px;
    color: #949ba4;
  }

  .theme-swatches-section {
    margin-top: 10px;
  }

  .swatches-grid {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-top: 12px;
  }

  .swatch-container {
    position: relative;
    display: flex;
    flex-direction: column;
    align-items: center;
  }

  .swatch-btn {
    width: 60px;
    height: 60px;
    border-radius: 10px;
    cursor: pointer;
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    transition:
      transform 0.15s ease,
      border-color 0.15s ease,
      box-shadow 0.15s ease;
    border: 2px solid transparent;
  }

  .swatch-btn:hover {
    transform: translateY(-2px);
  }

  .swatch-btn.selected {
    border: 2.5px solid #5865f2;
    box-shadow: 0 0 0 1px #5865f2;
  }

  .swatch-light {
    background-color: #ffffff;
    border: 1px solid #d5d8dc;
  }

  .swatch-ash {
    background-color: #383a40;
    border: 1px solid #484b52;
  }

  .swatch-dark {
    background-color: #232428;
    border: 1px solid #2e3035;
  }

  .swatch-midnight {
    background-color: #000000;
    border: 1px solid #1a1b1e;
  }

  .swatch-sync {
    background-color: #ffffff;
    border: 1px solid #d5d8dc;
  }

  .check-badge {
    position: absolute;
    top: -6px;
    right: -6px;
    width: 20px;
    height: 20px;
    background-color: #5865f2;
    border: 2px solid #1e1f22;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  /* TOOLTIP ESTILO DISCORD COM SETINHA */
  .swatch-tooltip {
    position: absolute;
    bottom: calc(100% + 10px);
    background-color: #111214;
    color: #f2f3f5;
    font-size: 13px;
    font-weight: 600;
    padding: 6px 12px;
    border-radius: 5px;
    white-space: nowrap;
    opacity: 0;
    pointer-events: none;
    transform: translateY(4px);
    transition:
      opacity 0.15s ease,
      transform 0.15s ease;
    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.4);
    z-index: 20;
  }

  .swatch-tooltip::after {
    content: '';
    position: absolute;
    top: 100%;
    left: 50%;
    transform: translateX(-50%);
    border-width: 5px;
    border-style: solid;
    border-color: #111214 transparent transparent transparent;
  }

  .swatch-container:hover .swatch-tooltip {
    opacity: 1;
    transform: translateY(0);
  }
</style>
