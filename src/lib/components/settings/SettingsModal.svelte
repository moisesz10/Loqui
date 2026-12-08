<script lang="ts">
  import { untrack } from 'svelte';
  import QRCode from 'qrcode';
  import { appState } from '../../services/app-state.svelte';
  import { apiClient } from '../../services/api-client';
  import { dmService } from '../../services/dm-service.svelte';
  import type { InputMode } from '../../domain/models/audio-settings';
  import LoquiLogo from '../common/LoquiLogo.svelte';
  import LegalModal, { type LegalDocType } from '../modals/LegalModal.svelte';
  import { APP_ICONS } from '../../domain/models/app-icons';

  let activeLegalDoc = $state<LegalDocType | null>(null);
  let isLoadingReports = $state(false);

  let isRecordingKey = $state(false);
  let isTestingMic = $state(false);
  let micVolumeMeter = $state(0);
  let testIntervalId: number | null = null;
  let wasSettingsOpen = false;

  // Minha Conta
  let accUsername = $state(appState.currentUser.username || '');
  let accEmail = $state(appState.currentUser.email || '');
  let accPhone = $state('');
  let accountFeedback = $state('');

  // Senha & Segurança (integrado ao backend real /auth/password/change, /auth/mfa/* e /auth/account)
  let currentPassword = $state('');
  let newPassword = $state('');
  let confirmNewPassword = $state('');
  let twoFactorEnabled = $state(false);
  let mfaSetupSecret = $state('');
  let mfaOtpAuthUri = $state('');
  let mfaQrDataUrl = $state('');
  let mfaCodeInput = $state('');
  let mfaDisablePassword = $state('');
  let deleteAccountPassword = $state('');
  let isSecurityBusy = $state(false);
  let securityFeedback = $state('');

  // Privacidade & Dados
  let allowServerDMs = $state(true);
  let spamFilterEnabled = $state(true);
  let showOnlineActivity = $state(true);
  let friendRequestPolicy = $state<'all' | 'friends-of-friends' | 'server-members'>('all');

  // Notificações
  let desktopNotifications = $state(true);
  let voiceJoinLeaveSounds = $state(true);
  let messageAlerts = $state(true);
  let doNotDisturbFullscreen = $state(true);

  // Idioma & Sistema
  let appLanguage = $state<'pt-BR' | 'en-US' | 'es-ES'>('pt-BR');
  let timeFormat = $state<'24h' | '12h'>('24h');
  let hardwareAcceleration = $state(true);
  let startWithSystem = $state(false);

  const navSections = [
    {
      group: 'CONTA & PRIVACIDADE',
      items: [
        { id: 'account', label: 'Minha Conta' },
        { id: 'security', label: 'Senha & Segurança' },
        { id: 'privacy', label: 'Privacidade & Dados' },
      ],
    },
    {
      group: 'APLICATIVO',
      items: [
        { id: 'voice', label: 'Voz & Áudio' },
        { id: 'notifications', label: 'Notificações' },
        { id: 'appearance', label: 'Aparência' },
        { id: 'keybinds', label: 'Atalhos' },
        { id: 'language', label: 'Idioma & Sistema' },
      ],
    },
  ] as const;

  let visibleNavSections = $derived(
    appState.currentUser.isAdmin
      ? [
          ...navSections,
          {
            group: 'MODERAÇÃO',
            items: [{ id: 'moderation' as const, label: 'Denúncias' }],
          },
        ]
      : [...navSections],
  );

  let allTabIds = $derived(visibleNavSections.flatMap((g) => g.items.map((i) => i.id)));

  let currentTab = $derived(
    (allTabIds as readonly string[]).includes(appState.activeSettingsTab) ? appState.activeSettingsTab : 'account',
  );

  $effect(() => {
    const isOpen = appState.isSettingsOpen;
    if (isOpen && !wasSettingsOpen) {
      untrack(() => {
        accUsername = appState.currentUser.username || '';
        accEmail = appState.currentUser.email || '';
        accountFeedback = '';
        securityFeedback = '';
        if (appState.isAuthenticated) {
          void dmService.loadPrivacy();
          void dmService.loadBlocks();
          if (appState.currentUser.isAdmin) {
            isLoadingReports = true;
            void dmService.loadAdminReports().finally(() => {
              isLoadingReports = false;
            });
          }
          void apiClient
            .me()
            .then((meData) => {
              twoFactorEnabled = Boolean(meData.mfaEnabled);
              if (typeof meData.email === 'string') {
                accEmail = meData.email;
              }
            })
            .catch(() => {});
        }
      });
    }
    wasSettingsOpen = isOpen;
  });

  function handleSaveAccount(e: Event) {
    e.preventDefault();
    const cleanUser = accUsername.trim().toLowerCase().replace(/[^a-z0-9_]/g, '');
    if (!cleanUser) return;
    appState.updateProfile({
      username: cleanUser,
    });
    accUsername = cleanUser;
    accountFeedback = 'Dados da conta atualizados com sucesso.';
    setTimeout(() => {
      accountFeedback = '';
    }, 3000);
  }

  async function handleSavePassword(e: Event) {
    e.preventDefault();
    if (isSecurityBusy) return;
    if (!currentPassword || !newPassword) {
      securityFeedback = 'Preencha sua senha atual e a nova senha.';
      return;
    }
    if (newPassword.length < 8 || !/[a-zA-Z]/.test(newPassword) || !/[0-9]/.test(newPassword)) {
      securityFeedback = 'A nova senha deve ter pelo menos 8 caracteres, contendo letras e números.';
      return;
    }
    if (newPassword !== confirmNewPassword) {
      securityFeedback = 'A confirmação da nova senha não coincide.';
      return;
    }
    isSecurityBusy = true;
    try {
      const res = await apiClient.changePassword(currentPassword, newPassword);
      apiClient.setToken(res.accessToken);
      currentPassword = '';
      newPassword = '';
      confirmNewPassword = '';
      securityFeedback = 'Senha alterada com sucesso. Demais sessões foram revogadas.';
    } catch (err) {
      securityFeedback = err instanceof Error ? err.message : 'Não foi possível alterar a senha.';
    } finally {
      isSecurityBusy = false;
    }
  }

  async function handleStartMfaSetup() {
    if (isSecurityBusy) return;
    isSecurityBusy = true;
    securityFeedback = '';
    try {
      const res = await apiClient.mfaSetup();
      mfaSetupSecret = res.secret;
      mfaOtpAuthUri = res.otpauthUri;
      try {
        // Gera QR Code 100% localmente no cliente (nunca envia o segredo TOTP para APIs externas)
        mfaQrDataUrl = await QRCode.toDataURL(res.otpauthUri, {
          width: 176,
          margin: 1,
          color: { dark: '#080023', light: '#ffffff' },
        });
      } catch {
        mfaQrDataUrl = '';
      }
      securityFeedback = 'Escaneie o QR Code ou insira a chave no autenticador e confirme com o código de 6 dígitos.';
    } catch (err) {
      securityFeedback = err instanceof Error ? err.message : 'Erro ao iniciar configuração 2FA.';
    } finally {
      isSecurityBusy = false;
    }
  }

  async function handleEnableMfa() {
    if (isSecurityBusy) return;
    isSecurityBusy = true;
    securityFeedback = '';
    try {
      await apiClient.mfaEnable(mfaCodeInput.trim());
      twoFactorEnabled = true;
      mfaSetupSecret = '';
      mfaOtpAuthUri = '';
      mfaQrDataUrl = '';
      mfaCodeInput = '';
      securityFeedback = 'Autenticação em duas etapas (2FA) ativada com sucesso.';
    } catch (err) {
      securityFeedback = err instanceof Error ? err.message : 'Código 2FA inválido.';
    } finally {
      isSecurityBusy = false;
    }
  }

  async function handleDisableMfa() {
    if (isSecurityBusy) return;
    isSecurityBusy = true;
    securityFeedback = '';
    try {
      const res = await apiClient.mfaDisable(mfaDisablePassword, mfaCodeInput.trim());
      apiClient.setToken(res.accessToken);
      twoFactorEnabled = false;
      mfaDisablePassword = '';
      mfaCodeInput = '';
      securityFeedback = '2FA desativado com segurança.';
    } catch (err) {
      securityFeedback = err instanceof Error ? err.message : 'Senha ou código 2FA inválido.';
    } finally {
      isSecurityBusy = false;
    }
  }

  async function handleDeleteAccount() {
    if (isSecurityBusy || !deleteAccountPassword) {
      securityFeedback = 'Confirme sua senha atual para excluir definitivamente a conta.';
      return;
    }
    isSecurityBusy = true;
    try {
      await apiClient.deleteAccount(deleteAccountPassword);
      deleteAccountPassword = '';
      appState.closeSettings();
      appState.logout();
    } catch (err) {
      securityFeedback = err instanceof Error ? err.message : 'Não foi possível excluir a conta.';
    } finally {
      isSecurityBusy = false;
    }
  }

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
      <!-- COLUNA ESQUERDA: NAVEGAÇÃO PADRÃO LIMPA -->
      <aside class="settings-nav-pane">
        {#each visibleNavSections as section (section.group)}
          <div class="nav-group">
            <span class="nav-eyebrow">{section.group}</span>
            <nav class="nav-list">
              {#each section.items as tab (tab.id)}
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
          </div>
        {/each}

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
              <p class="pane-subtitle">Gerencie suas credenciais de identificação, e-mail e telefone.</p>
            {:else if currentTab === 'security'}
              <h2 class="pane-title">Senha & Segurança</h2>
              <p class="pane-subtitle">Atualize sua senha de acesso e proteção em duas etapas.</p>
            {:else if currentTab === 'privacy'}
              <h2 class="pane-title">Privacidade & Dados</h2>
              <p class="pane-subtitle">Controle quem pode enviar mensagens e solicitações para você.</p>
            {:else if currentTab === 'voice'}
              <h2 class="pane-title">Voz & Áudio</h2>
              <p class="pane-subtitle">Calibre seu microfone, saída de áudio e isolamento vocal.</p>
            {:else if currentTab === 'notifications'}
              <h2 class="pane-title">Notificações</h2>
              <p class="pane-subtitle">Controle alertas sonoros e avisos na área de trabalho.</p>
            {:else if currentTab === 'appearance'}
              <h2 class="pane-title">Aparência</h2>
              <p class="pane-subtitle">Personalize o tema visual e o ícone do aplicativo.</p>
            {:else if currentTab === 'keybinds'}
              <h2 class="pane-title">Atalhos de Teclado</h2>
              <p class="pane-subtitle">Configure teclas rápidas para comunicação durante o jogo.</p>
            {:else if currentTab === 'moderation'}
              <h2 class="pane-title">Moderação &amp; Denúncias</h2>
              <p class="pane-subtitle">Analise e resolva denúncias enviadas por membros da comunidade.</p>
            {:else}
              <h2 class="pane-title">Idioma & Sistema</h2>
              <p class="pane-subtitle">Preferências de idioma, formato de hora e desempenho do sistema.</p>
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
            <!-- ABA 1: MINHA CONTA (Sem botão Editar Perfil; dados padrão de conta) -->
            <form class="clean-form-stack" onsubmit={handleSaveAccount} autocomplete="off">
              <div class="form-grid-row">
                <div class="field-group">
                  <label class="field-label" for="acc-username">NOME DE USUÁRIO</label>
                  <div class="input-box">
                    <span class="input-prefix">@</span>
                    <input
                      id="acc-username"
                      type="text"
                      class="clean-input"
                      bind:value={accUsername}
                      required
                    />
                  </div>
                </div>

                <div class="field-group">
                  <label class="field-label" for="acc-email">E-MAIL DA CONTA</label>
                  <div class="input-box">
                    <input
                      id="acc-email"
                      type="email"
                      class="clean-input"
                      bind:value={accEmail}
                      required
                    />
                  </div>
                </div>
              </div>

              <div class="field-group">
                <label class="field-label" for="acc-phone">TELEFONE DE RECUPERAÇÃO (OPCIONAL)</label>
                <div class="input-box">
                  <input
                    id="acc-phone"
                    type="tel"
                    class="clean-input"
                    bind:value={accPhone}
                  />
                </div>
              </div>

              {#if accountFeedback}
                <div class="feedback-pill">{accountFeedback}</div>
              {/if}

              <div class="row-actions-end">
                <button type="submit" class="btn-primary-orchid">
                  Salvar Dados da Conta
                </button>
              </div>
            </form>

            <div class="clean-card border_component">
              <div class="card-split-row">
                <div>
                  <h4 class="card-heading">Encerrar Sessão Atual</h4>
                  <p class="card-sub">Desconecta sua conta deste dispositivo com segurança.</p>
                </div>
                <button
                  type="button"
                  class="btn-danger-outline"
                  onclick={() => {
                    appState.closeSettings();
                    appState.logout();
                  }}
                >
                  Desconectar
                </button>
              </div>
            </div>

          {:else if currentTab === 'security'}
            <!-- ABA 2: SENHA & SEGURANÇA -->
            <form class="clean-form-stack" onsubmit={handleSavePassword} autocomplete="off">
              <div class="field-group">
                <label class="field-label" for="sec-current-pass">SENHA ATUAL</label>
                <div class="input-box">
                  <input
                    id="sec-current-pass"
                    type="password"
                    class="clean-input"
                    bind:value={currentPassword}
                  />
                </div>
              </div>

              <div class="form-grid-row">
                <div class="field-group">
                  <label class="field-label" for="sec-new-pass">NOVA SENHA</label>
                  <div class="input-box">
                    <input
                      id="sec-new-pass"
                      type="password"
                      class="clean-input"
                      bind:value={newPassword}
                    />
                  </div>
                </div>

                <div class="field-group">
                  <label class="field-label" for="sec-confirm-pass">CONFIRMAR NOVA SENHA</label>
                  <div class="input-box">
                    <input
                      id="sec-confirm-pass"
                      type="password"
                      class="clean-input"
                      bind:value={confirmNewPassword}
                    />
                  </div>
                </div>
              </div>

              {#if securityFeedback}
                <div class="feedback-pill">{securityFeedback}</div>
              {/if}

              <div class="row-actions-end">
                <button type="submit" class="btn-primary-orchid">
                  Atualizar Senha
                </button>
              </div>
            </form>

            <div class="toggles-stack">
              <div class="toggle-row">
                <div>
                  <span class="toggle-title">Autenticação em Duas Etapas (2FA — TOTP)</span>
                  <span class="toggle-desc">
                    Status atual: {twoFactorEnabled ? 'Ativo' : 'Desativado'}. Protege sua conta com código de 6 dígitos.
                  </span>
                </div>
                {#if !twoFactorEnabled && !mfaSetupSecret}
                  <button type="button" class="btn-primary-orchid" onclick={handleStartMfaSetup} disabled={isSecurityBusy}>
                    Ativar 2FA
                  </button>
                {/if}
              </div>

              {#if mfaSetupSecret && !twoFactorEnabled}
                <div class="clean-form-stack">
                  {#if mfaQrDataUrl}
                    <div class="field-group">
                      <span class="field-label">QR CODE TOTP (GERADO LOCALMENTE)</span>
                      <img
                        src={mfaQrDataUrl}
                        alt="QR Code para autenticação em duas etapas"
                        width="176"
                        height="176"
                        style="border-radius: 12px; background: #ffffff; padding: 6px;"
                      />
                    </div>
                  {/if}
                  <div class="field-group">
                    <span class="field-label">CHAVE SECRETA TOTP (BASE32)</span>
                    <div class="feedback-pill">{mfaSetupSecret}</div>
                    <span class="toggle-desc">URI autenticador: {mfaOtpAuthUri}</span>
                  </div>
                  <div class="field-group">
                    <label class="field-label" for="mfa-confirm-code">CÓDIGO DE 6 DÍGITOS</label>
                    <div class="input-box">
                      <input id="mfa-confirm-code" type="text" maxlength="6" class="clean-input" bind:value={mfaCodeInput} />
                    </div>
                  </div>
                  <div class="row-actions-end">
                    <button type="button" class="btn-primary-orchid" onclick={handleEnableMfa} disabled={isSecurityBusy}>
                      Confirmar e Ativar 2FA
                    </button>
                  </div>
                </div>
              {/if}

              {#if twoFactorEnabled}
                <div class="clean-form-stack">
                  <div class="form-grid-row">
                    <div class="field-group">
                      <label class="field-label" for="mfa-dis-pwd">SENHA ATUAL</label>
                      <div class="input-box">
                        <input id="mfa-dis-pwd" type="password" class="clean-input" bind:value={mfaDisablePassword} />
                      </div>
                    </div>
                    <div class="field-group">
                      <label class="field-label" for="mfa-dis-code">CÓDIGO 2FA</label>
                      <div class="input-box">
                        <input id="mfa-dis-code" type="text" maxlength="6" class="clean-input" bind:value={mfaCodeInput} />
                      </div>
                    </div>
                  </div>
                  <div class="row-actions-end">
                    <button type="button" class="btn-primary-orchid" onclick={handleDisableMfa} disabled={isSecurityBusy}>
                      Desativar 2FA
                    </button>
                  </div>
                </div>
              {/if}

              <div class="clean-form-stack danger-zone-card">
                <div class="field-group">
                  <label class="field-label danger-label" for="lgpd-del-pwd">ZONA DE PERIGO — EXCLUSÃO DEFINITIVA DE CONTA (LGPD)</label>
                  <div class="input-box">
                    <input
                      id="lgpd-del-pwd"
                      type="password"
                      placeholder="Digite sua senha atual para confirmar exclusão"
                      class="clean-input"
                      bind:value={deleteAccountPassword}
                    />
                  </div>
                </div>
                <div class="row-actions-end">
                  <button type="button" class="btn-danger-orchid" onclick={handleDeleteAccount} disabled={isSecurityBusy}>
                    Excluir Minha Conta
                  </button>
                </div>
              </div>
            </div>

          {:else if currentTab === 'privacy'}
            <!-- ABA 3: PRIVACIDADE & DADOS (Integrada ao backend /api/v1/dm/privacy e /blocks) -->
            <div class="field-group">
              <span class="field-label">QUEM PODE ME ENVIAR MENSAGENS DIRETAS (DM)</span>
              <div class="theme-cards-grid">
                <button
                  type="button"
                  class="mode-choice-btn"
                  class:active={dmService.privacy.allowDmsFrom === 'everyone'}
                  onclick={() => void dmService.updatePrivacy({ allowDmsFrom: 'everyone' })}
                >
                  Todos
                </button>
                <button
                  type="button"
                  class="mode-choice-btn"
                  class:active={dmService.privacy.allowDmsFrom === 'friends_only'}
                  onclick={() => void dmService.updatePrivacy({ allowDmsFrom: 'friends_only' })}
                >
                  Apenas Amigos
                </button>
                <button
                  type="button"
                  class="mode-choice-btn"
                  class:active={dmService.privacy.allowDmsFrom === 'none'}
                  onclick={() => void dmService.updatePrivacy({ allowDmsFrom: 'none' })}
                >
                  Ninguém
                </button>
              </div>
            </div>

            <div class="toggles-stack">
              <div class="toggle-row">
                <div>
                  <span class="toggle-title">Confirmação de Leitura (Recibos ✓✓)</span>
                  <span class="toggle-desc">Permite que seus contatos vejam quando você visualizou uma mensagem direta.</span>
                </div>
                <button
                  type="button"
                  class="orchid-switch"
                  class:active={dmService.privacy.readReceiptsEnabled}
                  onclick={() =>
                    void dmService.updatePrivacy({ readReceiptsEnabled: !dmService.privacy.readReceiptsEnabled })}
                  role="switch"
                  aria-checked={dmService.privacy.readReceiptsEnabled}
                  aria-label="Confirmação de Leitura"
                >
                  <span class="switch-dot"></span>
                </button>
              </div>

              {#if dmService.blockedUsers.length > 0}
                <div class="field-group" style="margin-top: 8px;">
                  <span class="field-label">USUÁRIOS BLOQUEADOS ({dmService.blockedUsers.length})</span>
                  {#each dmService.blockedUsers as blocked (blocked.id)}
                    <div class="toggle-row" style="padding: 8px 12px;">
                      <div>
                        <span class="toggle-title">{blocked.displayName}</span>
                        <span class="toggle-desc">@{blocked.username}</span>
                      </div>
                      <button
                        type="button"
                        class="mode-choice-btn"
                        onclick={() => void dmService.unblockUser(blocked.id)}
                      >
                        Desbloquear
                      </button>
                    </div>
                  {/each}
                </div>
              {/if}

              <div class="toggle-row">
                <div>
                  <span class="toggle-title">Mensagens Diretas de Servidores</span>
                  <span class="toggle-desc">Permite que membros do mesmo servidor enviem mensagens diretas para você.</span>
                </div>
                <button
                  type="button"
                  class="orchid-switch"
                  class:active={allowServerDMs}
                  onclick={() => (allowServerDMs = !allowServerDMs)}
                  role="switch"
                  aria-checked={allowServerDMs}
                  aria-label="Mensagens Diretas de Servidores"
                >
                  <span class="switch-dot"></span>
                </button>
              </div>

              <div class="toggle-row">
                <div>
                  <span class="toggle-title">Filtro Automático de Spam</span>
                  <span class="toggle-desc">Filtra mensagens suspeitas ou links desconhecidos em conversas diretas.</span>
                </div>
                <button
                  type="button"
                  class="orchid-switch"
                  class:active={spamFilterEnabled}
                  onclick={() => (spamFilterEnabled = !spamFilterEnabled)}
                  role="switch"
                  aria-checked={spamFilterEnabled}
                  aria-label="Filtro Automático de Spam"
                >
                  <span class="switch-dot"></span>
                </button>
              </div>

              <div class="toggle-row">
                <div>
                  <span class="toggle-title">Exibir Status de Atividade</span>
                  <span class="toggle-desc">Mostra para seus amigos quando você está ativo em salas de voz.</span>
                </div>
                <button
                  type="button"
                  class="orchid-switch"
                  class:active={showOnlineActivity}
                  onclick={() => (showOnlineActivity = !showOnlineActivity)}
                  role="switch"
                  aria-checked={showOnlineActivity}
                  aria-label="Exibir Status de Atividade"
                >
                  <span class="switch-dot"></span>
                </button>
              </div>

              <div class="toggle-row">
                <div>
                  <span class="toggle-title">Documentos Legais &amp; LGPD</span>
                  <span class="toggle-desc">Consulte nossos termos de uso e como seus dados são protegidos.</span>
                </div>
                <div style="display:flex;gap:8px;flex-wrap:wrap;">
                  <button type="button" class="mode-choice-btn" onclick={() => (activeLegalDoc = 'terms')}>
                    Termos de Uso
                  </button>
                  <button type="button" class="mode-choice-btn" onclick={() => (activeLegalDoc = 'privacy')}>
                    Privacidade (LGPD)
                  </button>
                </div>
              </div>
            </div>

          {:else if currentTab === 'voice'}
            <!-- ABA 4: VOZ & ÁUDIO -->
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

            <div class="toggles-stack">
              <div class="toggle-row">
                <div>
                  <span class="toggle-title">Supressão de Ruído</span>
                  <span class="toggle-desc">Remove ruídos de teclado e ventiladores da sua voz.</span>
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
                  <span class="toggle-desc">Evita retorno de áudio em caixas de som ou headsets abertos.</span>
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

          {:else if currentTab === 'notifications'}
            <!-- ABA 5: NOTIFICAÇÕES -->
            <div class="toggles-stack">
              <div class="toggle-row">
                <div>
                  <span class="toggle-title">Notificações na Área de Trabalho</span>
                  <span class="toggle-desc">Exibe avisos quando você receber novas mensagens diretas.</span>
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
                  <span class="toggle-desc">Indica quando participantes entram ou saem da sua sala de voz.</span>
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

              <div class="toggle-row">
                <div>
                  <span class="toggle-title">Silenciar Durante Jogos em Tela Cheia</span>
                  <span class="toggle-desc">Oculta pop-ups visuais enquanto você estiver jogando.</span>
                </div>
                <button
                  type="button"
                  class="orchid-switch"
                  class:active={doNotDisturbFullscreen}
                  onclick={() => (doNotDisturbFullscreen = !doNotDisturbFullscreen)}
                  role="switch"
                  aria-checked={doNotDisturbFullscreen}
                  aria-label="Silenciar Durante Jogos em Tela Cheia"
                >
                  <span class="switch-dot"></span>
                </button>
              </div>
            </div>

          {:else if currentTab === 'appearance'}
            <!-- ABA 6: APARÊNCIA -->
            <div class="field-group">
              <span class="field-label">TEMA DO LOQUI</span>
              <div class="theme-cards-grid">
                <button
                  type="button"
                  class="theme-choice-card"
                  class:active={appState.currentTheme === 'dark' || appState.currentTheme === 'midnight'}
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
            <!-- ABA 7: ATALHOS -->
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
                  <span class="toggle-desc">Desativa temporariamente a entrada e saída de voz.</span>
                </div>
                <kbd class="kbd-badge">Ctrl + Shift + D</kbd>
              </div>

              <div class="keybind-row">
                <div>
                  <span class="toggle-title">Busca Rápida de Canais</span>
                  <span class="toggle-desc">Abre o localizador instantâneo de conversas e salas.</span>
                </div>
                <kbd class="kbd-badge">Ctrl + K</kbd>
              </div>
            </div>

          {:else if currentTab === 'language'}
            <!-- ABA 8: IDIOMA & SISTEMA -->
            <div class="form-grid-row">
              <div class="field-group">
                <label class="field-label" for="sys-lang">IDIOMA DA INTERFACE</label>
                <div class="input-box">
                  <select id="sys-lang" class="clean-select" bind:value={appLanguage}>
                    <option value="pt-BR">Português (Brasil)</option>
                    <option value="en-US">English (US)</option>
                    <option value="es-ES">Español (LATAM)</option>
                  </select>
                </div>
              </div>

              <div class="field-group">
                <label class="field-label" for="sys-time">FORMATO DE HORA</label>
                <div class="input-box">
                  <select id="sys-time" class="clean-select" bind:value={timeFormat}>
                    <option value="24h">24 horas (14:30)</option>
                    <option value="12h">12 horas (2:30 PM)</option>
                  </select>
                </div>
              </div>
            </div>

            <div class="toggles-stack">
              <div class="toggle-row">
                <div>
                  <span class="toggle-title">Aceleração de Hardware (GPU)</span>
                  <span class="toggle-desc">Usa a GPU para manter a interface fluida com mínimo uso de CPU.</span>
                </div>
                <button
                  type="button"
                  class="orchid-switch"
                  class:active={hardwareAcceleration}
                  onclick={() => (hardwareAcceleration = !hardwareAcceleration)}
                  role="switch"
                  aria-checked={hardwareAcceleration}
                  aria-label="Aceleração de Hardware"
                >
                  <span class="switch-dot"></span>
                </button>
              </div>

              <div class="toggle-row">
                <div>
                  <span class="toggle-title">Iniciar com o Sistema</span>
                  <span class="toggle-desc">Abre o Loqui automaticamente ao ligar o computador.</span>
                </div>
                <button
                  type="button"
                  class="orchid-switch"
                  class:active={startWithSystem}
                  onclick={() => (startWithSystem = !startWithSystem)}
                  role="switch"
                  aria-checked={startWithSystem}
                  aria-label="Iniciar com o Sistema"
                >
                  <span class="switch-dot"></span>
                </button>
              </div>
            </div>
          {:else if currentTab === 'moderation' && appState.currentUser.isAdmin}
            <div class="clean-form-stack">
              <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;">
                <span class="field-label">FILA DE DENÚNCIAS ({dmService.adminReports.length})</span>
                <button
                  type="button"
                  class="mode-choice-btn"
                  disabled={isLoadingReports}
                  onclick={() => {
                    isLoadingReports = true;
                    void dmService.loadAdminReports().finally(() => {
                      isLoadingReports = false;
                    });
                  }}
                >
                  {isLoadingReports ? 'Atualizando...' : 'Atualizar'}
                </button>
              </div>

              {#if isLoadingReports && dmService.adminReports.length === 0}
                <p class="toggle-desc">Carregando denúncias...</p>
              {:else if dmService.adminReports.length === 0}
                <div class="toggle-row">
                  <div>
                    <span class="toggle-title">Nenhuma denúncia pendente</span>
                    <span class="toggle-desc">Tudo tranquilo na comunidade por enquanto.</span>
                  </div>
                </div>
              {:else}
                {#each dmService.adminReports as rep (rep.id)}
                  <div class="toggle-row" style="align-items:flex-start;gap:14px;">
                    <div style="min-width:0;flex:1;">
                      <span class="toggle-title">
                        @{rep.reportedUser.username} ({rep.reportedUser.displayName})
                      </span>
                      <span class="toggle-desc" style="display:block;margin-top:4px;color:#f1f0f7;">
                        {rep.reason}
                      </span>
                      <span class="toggle-desc tabular-nums" style="display:block;margin-top:4px;">
                        Denunciado por @{rep.reporter.username} • {new Date(rep.createdAt).toLocaleString('pt-BR')}
                      </span>
                    </div>
                    <button
                      type="button"
                      class="mode-choice-btn"
                      onclick={() => void dmService.resolveAdminReport(rep.id)}
                    >
                      Marcar analisada
                    </button>
                  </div>
                {/each}
              {/if}
            </div>
          {/if}
        </div>
      </main>
    </div>
  </div>
{/if}

<LegalModal doc={activeLegalDoc} onClose={() => (activeLegalDoc = null)} />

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
    max-width: 920px;
    height: 620px;
    max-height: 88vh;
    display: grid;
    grid-template-columns: 240px 1fr;
    background: rgba(13, 10, 33, 0.96);
    border-radius: 20px;
    box-shadow:
      0 32px 80px rgba(0, 0, 0, 0.8),
      0 0 60px rgba(94, 48, 255, 0.14);
    overflow: hidden;
  }

  /* COLUNA ESQUERDA: NAVEGAÇÃO */
  .settings-nav-pane {
    padding: 26px 18px;
    background: linear-gradient(
      165deg,
      rgba(94, 48, 255, 0.14) 0%,
      rgba(8, 0, 35, 0.9) 100%
    );
    border-right: 1px solid rgba(172, 145, 255, 0.14);
    display: flex;
    flex-direction: column;
    gap: 18px;
  }

  .nav-group {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .nav-eyebrow {
    font-family: 'Inconsolata', monospace;
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: #9999a7;
    padding: 0 10px;
  }

  .nav-list {
    display: flex;
    flex-direction: column;
    gap: 3px;
  }

  .nav-btn {
    width: 100%;
    text-align: left;
    padding: 9px 12px;
    border-radius: 10px;
    border: 1px solid transparent;
    background: transparent;
    color: #babcd8;
    font-size: 0.88rem;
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

  .clean-form-stack {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .clean-card {
    background: #080023;
    border-radius: 14px;
    padding: 18px 20px;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .card-split-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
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
    gap: 8px;
    background: rgba(237, 237, 237, 0.06);
    border: 1px solid rgba(172, 145, 255, 0.18);
    border-radius: 10px;
    padding: 0 14px;
    height: 44px;
  }

  .input-box:focus-within {
    border-color: #ac91ff;
    box-shadow: 0 0 0 3px rgba(142, 111, 255, 0.18);
  }

  .input-prefix {
    color: #8e6fff;
    font-family: 'Inconsolata', monospace;
    font-weight: 700;
  }

  .clean-input,
  .clean-select {
    width: 100%;
    background: transparent;
    border: none;
    outline: none;
    color: #ededed;
    font-size: 0.88rem;
    font-family: inherit;
  }

  .clean-select {
    cursor: pointer;
  }

  .clean-select option {
    background: #0d0a21;
    color: #ededed;
  }

  .feedback-pill {
    background: rgba(221, 255, 111, 0.12);
    border: 1px solid rgba(221, 255, 111, 0.35);
    color: #ddff6f;
    padding: 10px 14px;
    border-radius: 10px;
    font-size: 0.82rem;
    font-weight: 600;
  }

  .row-actions-end {
    display: flex;
    justify-content: flex-end;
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

  .btn-danger-outline {
    height: 38px;
    padding: 0 16px;
    border-radius: 999px;
    background: rgba(239, 68, 68, 0.08);
    border: 1px solid rgba(239, 68, 68, 0.3);
    color: #f87171;
    font-size: 0.82rem;
    font-weight: 600;
    cursor: pointer;
  }

  .btn-primary-orchid {
    height: 40px;
    padding: 0 22px;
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
  .danger-zone-card {
    margin-top: 16px;
    padding: 16px;
    border-radius: var(--loqui-radius-md, 12px);
    background: var(--loqui-danger-bg, rgba(255, 107, 114, 0.1));
    border: 1px solid var(--loqui-danger-border, rgba(255, 107, 114, 0.34));
  }

  .danger-label {
    color: var(--loqui-danger, #ff6b72);
  }

  .btn-danger-orchid {
    background: rgba(255, 107, 114, 0.18);
    color: #ff8b91;
    border: 1px solid rgba(255, 107, 114, 0.45);
    border-radius: var(--loqui-radius-pill, 9999px);
    padding: 10px 18px;
    font-size: 0.84rem;
    font-weight: 700;
    cursor: pointer;
    transition: background-color 160ms ease, color 160ms ease;
  }

  .btn-danger-orchid:hover:not(:disabled) {
    background: #dc2626;
    border-color: #dc2626;
    color: #ffffff;
  }

  .btn-danger-orchid:disabled {
    opacity: 0.6;
    cursor: not-allowed;
  }
</style>
