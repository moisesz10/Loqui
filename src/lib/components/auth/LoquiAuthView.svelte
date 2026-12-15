<script lang="ts">
  import { onMount } from 'svelte';
  import { appState } from '../../services/app-state.svelte';
  import { apiClient } from '../../services/api-client';
  import LoquiLogo from '../common/LoquiLogo.svelte';
  import LegalModal, { type LegalDocType } from '../modals/LegalModal.svelte';
  import { isTauriDesktop } from '../../services/desktop-bridge';
  import {
    detectClientOS,
    getDesktopDownloadInfo,
    type DesktopDownloadInfo,
  } from '../../utils/desktop-download';

  let mode = $state<'login' | 'register' | 'forgot' | 'reset'>('login');
  let activeLegalDoc = $state<LegalDocType | null>(null);
  let isDesktopApp = $state(false);
  let downloadInfo = $state<DesktopDownloadInfo>(getDesktopDownloadInfo('unknown'));
  let loginIdentifier = $state('');
  let loginPassword = $state('');
  let loginTotpCode = $state('');
  let requireMfaInput = $state(false);

  let regDisplayName = $state('');
  let regUsername = $state('');
  let regEmail = $state('');
  let regPassword = $state('');
  let regConfirmPassword = $state('');

  let forgotEmail = $state('');
  let resetToken = $state('');
  let resetNewPassword = $state('');
  let resetConfirmPassword = $state('');

  let isSubmitting = $state(false);
  let errorMessage = $state('');
  let successMessage = $state('');
  let rememberMe = $state(true);
  let showPassword = $state(false);
  let inputsUnlocked = $state(false);

  onMount(() => {
    if (typeof window !== 'undefined') {
      isDesktopApp = isTauriDesktop();
      if (!isDesktopApp) {
        const os = detectClientOS(window.navigator.userAgent, window.navigator.platform);
        downloadInfo = getDesktopDownloadInfo(os);
      }
      const params = new URLSearchParams(window.location.search);
      const tok = params.get('reset_token');
      if (tok) {
        resetToken = tok;
        mode = 'reset';
        inputsUnlocked = true;
      }
    }
  });

  function unlockInputs() {
    inputsUnlocked = true;
  }

  function resetAllFields() {
    inputsUnlocked = false;
    loginIdentifier = '';
    loginPassword = '';
    loginTotpCode = '';
    requireMfaInput = false;
    regDisplayName = '';
    regUsername = '';
    regEmail = '';
    regPassword = '';
    regConfirmPassword = '';
    forgotEmail = '';
    resetToken = '';
    resetNewPassword = '';
    resetConfirmPassword = '';
    errorMessage = '';
    successMessage = '';
  }

  async function handleLogin(e: Event) {
    e.preventDefault();
    if (isSubmitting) return;
    errorMessage = '';
    successMessage = '';

    const id = loginIdentifier.trim();
    const pass = loginPassword.trim();
    const totp = loginTotpCode.trim();

    if (!id || !pass) {
      errorMessage = 'Informe seu usuário/e-mail e sua senha para entrar.';
      return;
    }
    if (requireMfaInput && totp.length !== 6) {
      errorMessage = 'Digite o código MFA de 6 dígitos do seu aplicativo autenticador.';
      return;
    }

    isSubmitting = true;
    try {
      const result = await appState.authenticateUser(id, pass, totp || undefined);
      if (!result.success) {
        const errText = result.error || 'Credenciais inválidas.';
        if (errText.toLowerCase().includes('mfa') || errText.includes('2FA')) {
          requireMfaInput = true;
        }
        errorMessage = errText;
      }
    } finally {
      isSubmitting = false;
    }
  }

  async function handleRegister(e: Event) {
    e.preventDefault();
    if (isSubmitting) return;
    errorMessage = '';
    successMessage = '';

    const cleanUser = regUsername.trim().toLowerCase().replace(/[^a-z0-9_]/g, '');
    const cleanName = regDisplayName.trim();
    const cleanEmail = regEmail.trim();

    if (!cleanName || !cleanUser || !cleanEmail || !regPassword) {
      errorMessage = 'Preencha todos os campos obrigatórios para criar sua conta.';
      return;
    }

    if (regPassword.length < 8 || !/[a-zA-Z]/.test(regPassword) || !/[0-9]/.test(regPassword)) {
      errorMessage = 'A senha deve ter pelo menos 8 caracteres, contendo letras e números.';
      return;
    }

    if (regConfirmPassword && regPassword !== regConfirmPassword) {
      errorMessage = 'As senhas digitadas não coincidem.';
      return;
    }

    isSubmitting = true;
    try {
      const result = await appState.registerAccount({
        username: cleanUser,
        displayName: cleanName,
        email: cleanEmail,
        password: regPassword,
        playStyle: 'Online no Loqui',
      });
      if (!result.success) {
        errorMessage = result.error || 'Não foi possível criar sua conta.';
      }
    } finally {
      isSubmitting = false;
    }
  }

  async function handleForgotPassword(e: Event) {
    e.preventDefault();
    if (isSubmitting) return;
    errorMessage = '';
    successMessage = '';
    const cleanEmail = forgotEmail.trim().toLowerCase();
    if (!cleanEmail || !cleanEmail.includes('@')) {
      errorMessage = 'Informe um endereço de e-mail válido.';
      return;
    }
    isSubmitting = true;
    try {
      const res = await apiClient.requestPasswordReset(cleanEmail);
      successMessage =
        res.message || 'Se o e-mail estiver cadastrado, enviaremos instruções de recuperação.';
    } catch (err) {
      errorMessage = err instanceof Error ? err.message : 'Não foi possível solicitar a recuperação.';
    } finally {
      isSubmitting = false;
    }
  }

  async function handleConfirmReset(e: Event) {
    e.preventDefault();
    if (isSubmitting) return;
    errorMessage = '';
    successMessage = '';
    if (!resetToken.trim() || resetToken.trim().length < 16) {
      errorMessage = 'Informe o token de recuperação válido recebido por e-mail.';
      return;
    }
    if (resetNewPassword.length < 8 || !/[a-zA-Z]/.test(resetNewPassword) || !/[0-9]/.test(resetNewPassword)) {
      errorMessage = 'A nova senha deve ter pelo menos 8 caracteres, com letras e números.';
      return;
    }
    if (resetNewPassword !== resetConfirmPassword) {
      errorMessage = 'A confirmação da nova senha não coincide.';
      return;
    }
    isSubmitting = true;
    try {
      await apiClient.confirmPasswordReset(resetToken.trim(), resetNewPassword);
      resetAllFields();
      mode = 'login';
      successMessage = 'Senha redefinida com sucesso! Entre com sua nova senha.';
    } catch (err) {
      errorMessage = err instanceof Error ? err.message : 'Token de recuperação inválido ou expirado.';
    } finally {
      isSubmitting = false;
    }
  }
</script>

<div class="loqui-auth-screen">
  <!-- Ambient Background Orbs isolados em camada fixa (elimina overflow horizontal/vertical) -->
  <div class="auth-ambient-backdrop" aria-hidden="true">
    <div class="ambient-orchid-orb orb-1"></div>
    <div class="ambient-orchid-orb orb-2"></div>
    <div class="ambient-orchid-orb orb-3"></div>
  </div>

  <div class="auth-studio-shell border_component">
    <!-- COLUNA ESQUERDA: ORCHID IDENTITY SHOWCASE -->
    <aside class="auth-brand-showcase">
      <div class="showcase-top">
        <div class="brand-badge-row">
          <div class="logo-squircle border_component">
            <LoquiLogo size={46} color="#ffffff" glow={true} />
          </div>
          <span class="brand-title">LOQUI</span>
        </div>

        <h2 class="showcase-headline">
          Comunicação <span class="text-color-lime">instantânea</span>, leve e sem distrações.
        </h2>

        <p class="showcase-subcopy">
          Voz de baixa latência, servidores organizados e privacidade em primeiro lugar no desktop e na web.
        </p>

        <ul class="showcase-highlights" aria-label="Destaques do Loqui">
          <li><span class="highlight-dot" aria-hidden="true"></span>Áudio Opus 48 kHz em tempo real</li>
          <li><span class="highlight-dot" aria-hidden="true"></span>Proteção de conta com 2FA (TOTP)</li>
          <li><span class="highlight-dot" aria-hidden="true"></span>Ultra-leve para sessões de jogo</li>
        </ul>

        {#if !isDesktopApp && downloadInfo.os !== 'mobile'}
          <div class="showcase-download-cta" aria-label="Baixar aplicativo Loqui para computador">
            <p class="download-eyebrow">Baixe o Loqui como app</p>
            <div class="download-actions-row">
              <a
                href={downloadInfo.downloadUrl}
                download={downloadInfo.isDirectDownload ? '' : undefined}
                target={downloadInfo.isDirectDownload ? undefined : '_blank'}
                rel={downloadInfo.isDirectDownload ? undefined : 'noopener noreferrer'}
                class="download-primary-btn"
              >
                <svg
                  class="download-icon"
                  viewBox="0 0 24 24"
                  width="18"
                  height="18"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2.2"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  aria-hidden="true"
                >
                  <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
                  <polyline points="7 10 12 15 17 10" />
                  <line x1="12" y1="15" x2="12" y2="3" />
                </svg>
                <span>{downloadInfo.label}</span>
              </a>
            </div>
            <div class="download-meta-row">
              <span class="download-version-tag">{downloadInfo.subtitle}</span>
              <span class="download-meta-sep" aria-hidden="true">·</span>
              <a
                href={downloadInfo.altUrl}
                target="_blank"
                rel="noopener noreferrer"
                class="download-alt-link"
              >
                {downloadInfo.altLabel}
              </a>
            </div>
          </div>
        {/if}
      </div>
    </aside>

    <!-- COLUNA DIREITA: FORMULÁRIO DE AUTENTICAÇÃO -->
    <main class="auth-form-panel">
      <!-- Marca compacta exibida exclusivamente no mobile/tablet -->
      <div class="mobile-brand-header">
        <div class="logo-squircle-sm border_component">
          <LoquiLogo size={26} color="#ffffff" glow={true} />
        </div>
        <span class="mobile-brand-title">LOQUI</span>
      </div>

      <div class="form-panel-header">
        <h1 class="panel-main-title">
          {#if mode === 'login'}
            Entrar na sua conta
          {:else if mode === 'register'}
            Criar nova conta
          {:else if mode === 'forgot'}
            Recuperar acesso
          {:else}
            Definir nova senha
          {/if}
        </h1>
        <p class="panel-subtitle">
          {#if mode === 'login'}
            Acesse o Loqui com seu usuário ou e-mail.
          {:else if mode === 'register'}
            Configure sua conta no Loqui em segundos.
          {:else if mode === 'forgot'}
            Enviaremos instruções de recuperação para o seu e-mail cadastrado.
          {:else}
            Informe o token recebido e escolha uma senha forte.
          {/if}
        </p>
      </div>

      {#if mode === 'login' || mode === 'register'}
        <!-- Abas Entrar / Criar Conta -->
        <div class="auth-mode-switcher border_component" role="tablist" aria-label="Modo de autenticação">
          <button
            type="button"
            role="tab"
            aria-selected={mode === 'login'}
            class="switcher-btn"
            class:active={mode === 'login'}
            onclick={() => {
              mode = 'login';
              resetAllFields();
            }}
          >
            Fazer Login
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={mode === 'register'}
            class="switcher-btn"
            class:active={mode === 'register'}
            onclick={() => {
              mode = 'register';
              resetAllFields();
            }}
          >
            Criar Conta
          </button>
        </div>
      {/if}

      {#if errorMessage}
        <div class="auth-alert error" role="alert" aria-live="assertive">
          <span>{errorMessage}</span>
        </div>
      {/if}

      {#if successMessage}
        <div class="auth-alert success" role="status" aria-live="polite">
          <span>{successMessage}</span>
        </div>
      {/if}

      {#if mode === 'login'}
        <!-- FORMULÁRIO DE LOGIN -->
        <form class="loqui-form" autocomplete="off" onsubmit={handleLogin}>
          <div class="field-block">
            <label for="loqui-l-usr" class="field-label">USUÁRIO OU E-MAIL</label>
            <div class="field-input-box">
              <span class="field-prefix">@</span>
              <input
                id="loqui-l-usr"
                name="loqui_usr_input_off"
                type="text"
                class="field-input"
                autocomplete="off"
                autocorrect="off"
                autocapitalize="off"
                spellcheck="false"
                readonly={!inputsUnlocked}
                onpointerdown={unlockInputs}
                onfocus={unlockInputs}
                bind:value={loginIdentifier}
              />
            </div>
          </div>

          <div class="field-block">
            <div class="field-label-row">
              <label for="loqui-l-pwd" class="field-label">SENHA</label>
              <button
                type="button"
                class="toggle-pass-btn"
                onclick={() => (showPassword = !showPassword)}
              >
                {showPassword ? 'Ocultar' : 'Mostrar'}
              </button>
            </div>
            <div class="field-input-box">
              <input
                id="loqui-l-pwd"
                name="loqui_pwd_input_off"
                type={showPassword ? 'text' : 'password'}
                class="field-input"
                autocomplete="new-password"
                readonly={!inputsUnlocked}
                onpointerdown={unlockInputs}
                onfocus={unlockInputs}
                bind:value={loginPassword}
              />
            </div>
          </div>

          {#if requireMfaInput}
            <div class="field-block">
              <label for="loqui-l-totp" class="field-label">CÓDIGO MFA (2FA — 6 DÍGITOS)</label>
              <div class="field-input-box">
                <input
                  id="loqui-l-totp"
                  type="text"
                  inputmode="numeric"
                  maxlength="6"
                  placeholder="000000"
                  class="field-input"
                  autocomplete="one-time-code"
                  bind:value={loginTotpCode}
                />
              </div>
            </div>
          {/if}

          <div class="login-meta-row">
            <label class="checkbox-label">
              <input type="checkbox" class="orchid-checkbox" bind:checked={rememberMe} />
              <span>Manter sessão conectada</span>
            </label>
            <button
              type="button"
              class="toggle-pass-btn"
              onclick={() => {
                errorMessage = '';
                successMessage = '';
                mode = 'forgot';
              }}
            >
              Esqueci minha senha
            </button>
          </div>

          <button type="submit" class="orchid-submit-btn border_component" disabled={isSubmitting}>
            <span>{isSubmitting ? 'Autenticando...' : 'Entrar no Loqui'}</span>
            <span class="btn-icon">→</span>
          </button>
        </form>
      {:else if mode === 'forgot'}
        <form class="loqui-form" autocomplete="off" onsubmit={handleForgotPassword}>
          <div class="field-block">
            <label for="loqui-f-email" class="field-label">E-MAIL DA CONTA</label>
            <div class="field-input-box">
              <input
                id="loqui-f-email"
                type="email"
                class="field-input"
                placeholder="voce@exemplo.com"
                bind:value={forgotEmail}
              />
            </div>
          </div>
          <button type="submit" class="orchid-submit-btn border_component" disabled={isSubmitting}>
            <span>{isSubmitting ? 'Enviando...' : 'Enviar link de recuperação'}</span>
            <span class="btn-icon">→</span>
          </button>
          <div class="login-meta-row">
            <button type="button" class="toggle-pass-btn" onclick={() => (mode = 'reset')}>
              Já tenho um token
            </button>
            <button type="button" class="toggle-pass-btn" onclick={() => (mode = 'login')}>
              Voltar ao login
            </button>
          </div>
        </form>
      {:else if mode === 'reset'}
        <form class="loqui-form" autocomplete="off" onsubmit={handleConfirmReset}>
          <div class="field-block">
            <label for="loqui-rs-token" class="field-label">TOKEN DE RECUPERAÇÃO</label>
            <div class="field-input-box">
              <input id="loqui-rs-token" type="text" class="field-input" bind:value={resetToken} />
            </div>
          </div>
          <div class="field-block">
            <label for="loqui-rs-pwd" class="field-label">NOVA SENHA (MÍN. 8 CARACTERES)</label>
            <div class="field-input-box">
              <input id="loqui-rs-pwd" type="password" class="field-input" bind:value={resetNewPassword} />
            </div>
          </div>
          <div class="field-block">
            <label for="loqui-rs-confirm" class="field-label">CONFIRMAR NOVA SENHA</label>
            <div class="field-input-box">
              <input id="loqui-rs-confirm" type="password" class="field-input" bind:value={resetConfirmPassword} />
            </div>
          </div>
          <button type="submit" class="orchid-submit-btn border_component" disabled={isSubmitting}>
            <span>{isSubmitting ? 'Salvando...' : 'Redefinir senha'}</span>
            <span class="btn-icon">→</span>
          </button>
          <div class="login-meta-row">
            <button type="button" class="toggle-pass-btn" onclick={() => (mode = 'login')}>
              Voltar ao login
            </button>
          </div>
        </form>
      {:else}
        <!-- FORMULÁRIO DE CRIAÇÃO DE CONTA -->
        <form class="loqui-form" autocomplete="off" onsubmit={handleRegister}>
          <div class="field-grid-2">
            <div class="field-block">
              <label for="loqui-r-disp" class="field-label">NOME DE EXIBIÇÃO</label>
              <div class="field-input-box">
                <input
                  id="loqui-r-disp"
                  name="loqui_reg_disp_off"
                  type="text"
                  class="field-input"
                  autocomplete="off"
                  spellcheck="false"
                  readonly={!inputsUnlocked}
                  onpointerdown={unlockInputs}
                  onfocus={unlockInputs}
                  bind:value={regDisplayName}
                />
              </div>
            </div>

            <div class="field-block">
              <label for="loqui-r-tag" class="field-label">USUÁRIO (TAG)</label>
              <div class="field-input-box">
                <span class="field-prefix">@</span>
                <input
                  id="loqui-r-tag"
                  name="loqui_reg_tag_off"
                  type="text"
                  class="field-input"
                  autocomplete="off"
                  autocorrect="off"
                  autocapitalize="off"
                  spellcheck="false"
                  readonly={!inputsUnlocked}
                  onpointerdown={unlockInputs}
                  onfocus={unlockInputs}
                  bind:value={regUsername}
                />
              </div>
            </div>
          </div>

          <div class="field-block">
            <label for="loqui-r-mail" class="field-label">E-MAIL</label>
            <div class="field-input-box">
              <input
                id="loqui-r-mail"
                name="loqui_reg_mail_off"
                type="text"
                inputmode="email"
                class="field-input"
                autocomplete="off"
                spellcheck="false"
                readonly={!inputsUnlocked}
                onpointerdown={unlockInputs}
                onfocus={unlockInputs}
                bind:value={regEmail}
              />
            </div>
          </div>

          <div class="field-grid-2">
            <div class="field-block">
              <label for="loqui-r-pwd" class="field-label">SENHA</label>
              <div class="field-input-box">
                <input
                  id="loqui-r-pwd"
                  name="loqui_reg_pwd_off"
                  type="password"
                  class="field-input"
                  autocomplete="new-password"
                  readonly={!inputsUnlocked}
                  onpointerdown={unlockInputs}
                  onfocus={unlockInputs}
                  bind:value={regPassword}
                />
              </div>
            </div>

            <div class="field-block">
              <label for="loqui-r-cpwd" class="field-label">CONFIRMAR SENHA</label>
              <div class="field-input-box">
                <input
                  id="loqui-r-cpwd"
                  name="loqui_reg_cpwd_off"
                  type="password"
                  class="field-input"
                  autocomplete="new-password"
                  readonly={!inputsUnlocked}
                  onpointerdown={unlockInputs}
                  onfocus={unlockInputs}
                  bind:value={regConfirmPassword}
                />
              </div>
            </div>
          </div>

          <button type="submit" class="orchid-submit-btn border_component" disabled={isSubmitting}>
            {#if isSubmitting}
              <span class="loqui-spinner" aria-hidden="true"></span>
              <span>Criando conta...</span>
            {:else}
              <span>Criar Minha Conta</span>
              <span class="btn-icon" aria-hidden="true">→</span>
            {/if}
          </button>
        </form>
      {/if}

      <p class="auth-legal-note">
        Ao continuar, você concorda com os
        <button type="button" class="auth-legal-link" onclick={() => (activeLegalDoc = 'terms')}>Termos de Uso</button>
        e a
        <button type="button" class="auth-legal-link" onclick={() => (activeLegalDoc = 'privacy')}>
          Política de Privacidade (LGPD)
        </button>.
      </p>
    </main>
  </div>
</div>

<LegalModal doc={activeLegalDoc} onClose={() => (activeLegalDoc = null)} />

<style>
  .loqui-auth-screen {
    position: fixed;
    inset: 0;
    background-color: var(--loqui-bg-void, #080023);
    background-image:
      radial-gradient(60% 50% at 15% 15%, rgba(108, 70, 232, 0.2) 0%, rgba(8, 0, 35, 0) 100%),
      radial-gradient(50% 45% at 88% 85%, rgba(172, 145, 255, 0.14) 0%, rgba(8, 0, 35, 0) 100%);
    color: var(--loqui-text-primary, #f1f0f7);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 24px;
    z-index: 9999;
    overflow-x: clip;
    overflow-y: auto;
  }

  /* Camada fixa isolada para iluminação ambiente — impede overflow horizontal/vertical */
  .auth-ambient-backdrop {
    position: fixed;
    inset: 0;
    overflow: hidden;
    pointer-events: none;
    z-index: 0;
  }

  .ambient-orchid-orb {
    position: absolute;
    border-radius: 50%;
    filter: blur(110px);
    pointer-events: none;
  }

  .orb-1 {
    width: 520px;
    height: 520px;
    background: radial-gradient(circle, rgba(108, 70, 232, 0.26) 0%, rgba(8, 0, 35, 0) 70%);
    top: -160px;
    left: -120px;
  }

  .orb-2 {
    width: 480px;
    height: 480px;
    background: radial-gradient(circle, rgba(172, 145, 255, 0.18) 0%, rgba(8, 0, 35, 0) 70%);
    bottom: -160px;
    right: -120px;
  }

  .orb-3 {
    width: 340px;
    height: 340px;
    background: radial-gradient(circle, rgba(139, 40, 224, 0.12) 0%, rgba(8, 0, 35, 0) 70%);
    top: 42%;
    left: 48%;
    transform: translate(-50%, -50%);
  }

  /* Borda gradiente refinada (Orchid Signature) */
  .border_component {
    position: relative;
  }

  .border_component::before {
    content: '';
    position: absolute;
    pointer-events: none;
    inset: 0;
    padding: 1px;
    border-radius: inherit;
    background: linear-gradient(
      160deg,
      rgba(172, 145, 255, 0.26) 0%,
      rgba(172, 145, 255, 0.08) 50%,
      rgba(172, 145, 255, 0.22) 100%
    );
    -webkit-mask:
      linear-gradient(#fff 0 0) content-box,
      linear-gradient(#fff 0 0);
    mask:
      linear-gradient(#fff 0 0) content-box,
      linear-gradient(#fff 0 0);
    -webkit-mask-composite: xor;
    mask-composite: exclude;
  }

  .auth-studio-shell {
    position: relative;
    z-index: 2;
    width: 100%;
    max-width: 960px;
    min-height: 540px;
    background-color: rgba(11, 5, 41, 0.94);
    background-image: var(--loqui-grad-card);
    backdrop-filter: blur(16px);
    border-radius: var(--loqui-radius-xl, 24px);
    display: grid;
    grid-template-columns: 1.02fr 1fr;
    overflow: hidden;
    box-shadow: var(--loqui-shadow-card);
    animation: loquiFadeUp 280ms var(--loqui-ease, ease-out);
  }

  /* COLUNA ESQUERDA: ORCHID SHOWCASE */
  .auth-brand-showcase {
    background:
      radial-gradient(90% 80% at 15% 15%, rgba(108, 70, 232, 0.24) 0%, rgba(11, 5, 41, 0) 72%),
      linear-gradient(165deg, rgba(36, 17, 68, 0.62) 0%, rgba(8, 0, 35, 0.95) 100%);
    border-right: 1px solid var(--loqui-border-subtle, rgba(172, 145, 255, 0.14));
    padding: 48px 44px;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }

  .brand-badge-row {
    display: flex;
    align-items: center;
    gap: 16px;
    margin-bottom: 28px;
  }

  .logo-squircle {
    width: 64px;
    height: 64px;
    border-radius: 17px;
    background: var(--loqui-grad-brand, linear-gradient(135deg, #6b3ef0 0%, #8f2be6 52%, #4a54ef 100%));
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 10px 28px rgba(124, 58, 237, 0.42);
    flex-shrink: 0;
  }

  .brand-title {
    font-size: 1.95rem;
    font-weight: 900;
    letter-spacing: 0.16em;
    color: var(--loqui-text-primary, #f1f0f7);
  }

  .showcase-headline {
    font-size: 1.95rem;
    font-weight: 800;
    line-height: 1.22;
    color: var(--loqui-text-primary, #f1f0f7);
    margin: 0 0 16px;
    letter-spacing: -0.025em;
  }

  .showcase-subcopy {
    font-size: 0.9rem;
    line-height: 1.55;
    color: var(--loqui-text-secondary, #babcd8);
    margin: 0 0 28px;
    max-width: 36ch;
  }

  .showcase-highlights {
    list-style: none;
    display: flex;
    flex-direction: column;
    gap: 10px;
    margin: 0;
    padding: 0;
  }

  .showcase-highlights li {
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 0.82rem;
    font-weight: 600;
    color: #d6d3eb;
  }

  .showcase-download-cta {
    margin-top: 28px;
    padding-top: 22px;
    border-top: 1px solid rgba(172, 145, 255, 0.14);
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .download-eyebrow {
    margin: 0;
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--loqui-text-secondary, #babcd8);
  }

  .download-actions-row {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
  }

  .download-primary-btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
    padding: 12px 20px;
    border-radius: 14px;
    background: #f1f0f7;
    color: #0b0529;
    font-size: 0.88rem;
    font-weight: 800;
    letter-spacing: -0.01em;
    text-decoration: none;
    box-shadow: 0 8px 22px rgba(8, 0, 35, 0.42);
    transition:
      transform 150ms ease,
      background-color 150ms ease,
      box-shadow 150ms ease;
  }

  .download-primary-btn:hover {
    background: #ffffff;
    transform: translateY(-1px);
    box-shadow: 0 12px 26px rgba(172, 145, 255, 0.24);
  }

  .download-primary-btn:focus-visible {
    outline: 2px solid var(--loqui-lime, #d9ff63);
    outline-offset: 2px;
  }

  .download-icon {
    flex-shrink: 0;
  }

  .download-meta-row {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 6px;
    font-size: 0.75rem;
    color: var(--loqui-text-secondary, #babcd8);
  }

  .download-version-tag {
    font-weight: 600;
    color: #d6d3eb;
  }

  .download-meta-sep {
    opacity: 0.5;
  }

  .download-alt-link {
    color: #c4b5fd;
    text-decoration: underline;
    text-underline-offset: 2px;
    font-weight: 600;
    transition: color 150ms ease;
  }

  .download-alt-link:hover {
    color: var(--loqui-lime, #d9ff63);
  }

  .highlight-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--loqui-lavender, #ac91ff);
    box-shadow: 0 0 10px rgba(172, 145, 255, 0.7);
    flex-shrink: 0;
  }

  .text-color-lime {
    color: var(--loqui-lime, #ddff6f);
  }

  /* Marca mobile (oculta em desktop) */
  .mobile-brand-header {
    display: none;
    align-items: center;
    gap: 12px;
    margin-bottom: 4px;
  }

  .logo-squircle-sm {
    width: 40px;
    height: 40px;
    border-radius: 11px;
    background: var(--loqui-grad-brand);
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 6px 18px rgba(124, 58, 237, 0.38);
  }

  .mobile-brand-title {
    font-size: 1.25rem;
    font-weight: 900;
    letter-spacing: 0.14em;
    color: var(--loqui-text-primary);
  }

  /* COLUNA DIREITA: FORMULÁRIO */
  .auth-form-panel {
    padding: 40px 44px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 18px;
    min-width: 0;
  }

  .form-panel-header {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .panel-main-title {
    font-size: 1.5rem;
    font-weight: 800;
    color: var(--loqui-text-primary, #f1f0f7);
    margin: 0;
    letter-spacing: -0.02em;
  }

  .panel-subtitle {
    font-size: 0.84rem;
    line-height: 1.45;
    color: var(--loqui-text-muted, #9391ad);
    margin: 0;
  }

  .auth-mode-switcher {
    display: grid;
    grid-template-columns: 1fr 1fr;
    background: rgba(15, 10, 43, 0.92);
    border-radius: var(--loqui-radius-pill, 9999px);
    padding: 4px;
    gap: 4px;
  }

  .switcher-btn {
    background: transparent;
    border: none;
    color: var(--loqui-text-muted, #9391ad);
    font-size: 0.82rem;
    font-weight: 700;
    min-height: 38px;
    padding: 8px 14px;
    border-radius: var(--loqui-radius-pill, 9999px);
    cursor: pointer;
    transition: background-color 180ms ease, color 180ms ease, box-shadow 180ms ease;
  }

  .switcher-btn:hover {
    color: var(--loqui-text-primary);
  }

  .switcher-btn.active {
    background-image: var(--loqui-grad-cta);
    color: #ffffff;
    box-shadow: 0 4px 14px rgba(91, 46, 226, 0.36);
  }

  .auth-alert {
    padding: 11px 14px;
    border-radius: var(--loqui-radius-md, 12px);
    font-size: 0.8rem;
    font-weight: 600;
    line-height: 1.4;
  }

  .auth-alert.error {
    background: var(--loqui-danger-bg);
    border: 1px solid var(--loqui-danger-border);
    color: var(--loqui-danger);
  }

  .auth-alert.success {
    background: var(--loqui-success-bg);
    border: 1px solid var(--loqui-success-border);
    color: var(--loqui-success);
  }

  .loqui-form {
    display: flex;
    flex-direction: column;
    gap: 15px;
  }

  .field-grid-2 {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
  }

  .field-block {
    display: flex;
    flex-direction: column;
    gap: 6px;
    min-width: 0;
  }

  .field-label-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }

  .field-label {
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.07em;
    color: var(--loqui-text-secondary, #babcd8);
  }

  .toggle-pass-btn {
    background: transparent;
    border: none;
    color: var(--loqui-lavender, #ac91ff);
    font-size: 0.76rem;
    font-weight: 700;
    cursor: pointer;
    padding: 4px 2px;
    white-space: nowrap;
    transition: color 150ms ease;
  }

  .toggle-pass-btn:hover {
    color: #d2c2ff;
  }

  .field-input-box {
    display: flex;
    align-items: center;
    height: 46px;
    background-color: var(--loqui-bg-input);
    border: 1.5px solid var(--loqui-border-subtle);
    border-radius: var(--loqui-radius-md, 12px);
    padding: 0 13px;
    transition: border-color 180ms ease, background-color 180ms ease, box-shadow 180ms ease;
  }

  .field-input-box:hover {
    background-color: var(--loqui-bg-input-hover);
    border-color: var(--loqui-border-medium);
  }

  .field-input-box:focus-within {
    border-color: var(--loqui-border-focus);
    background-color: rgba(237, 237, 237, 0.085);
    box-shadow: var(--loqui-shadow-focus);
  }

  .field-prefix {
    color: var(--loqui-lavender, #ac91ff);
    font-size: 0.88rem;
    font-weight: 700;
    margin-right: 6px;
    user-select: none;
  }

  .field-input {
    width: 100%;
    min-width: 0;
    height: 100%;
    background: transparent;
    border: none;
    color: var(--loqui-text-primary, #f1f0f7);
    font-size: 0.88rem;
    outline: none;
  }

  .field-input::placeholder {
    color: rgba(186, 188, 216, 0.45);
  }

  .field-input:-webkit-autofill,
  .field-input:-webkit-autofill:hover,
  .field-input:-webkit-autofill:focus {
    -webkit-box-shadow: 0 0 0 1000px #120b2e inset !important;
    -webkit-text-fill-color: #f1f0f7 !important;
    caret-color: #f1f0f7;
  }

  .login-meta-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 10px 14px;
    margin-top: 2px;
  }

  .checkbox-label {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-size: 0.8rem;
    color: var(--loqui-text-secondary, #babcd8);
    cursor: pointer;
    white-space: nowrap;
  }

  .orchid-checkbox {
    accent-color: var(--loqui-primary, #6c46e8);
    width: 16px;
    height: 16px;
    cursor: pointer;
  }

  .orchid-submit-btn {
    background-image: var(--loqui-grad-cta);
    color: #ffffff;
    border: none;
    border-radius: var(--loqui-radius-pill, 9999px);
    min-height: 48px;
    padding: 12px 22px;
    font-size: 0.92rem;
    font-weight: 700;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
    margin-top: 4px;
    transition: transform 180ms var(--loqui-ease), box-shadow 180ms ease, filter 180ms ease;
    box-shadow: var(--loqui-shadow-cta);
  }

  .orchid-submit-btn:hover:not(:disabled) {
    background-image: var(--loqui-grad-cta-hover);
    transform: translateY(-1px);
    box-shadow: var(--loqui-shadow-cta-hover);
  }

  .orchid-submit-btn:active:not(:disabled) {
    transform: translateY(0);
  }

  .orchid-submit-btn:disabled {
    opacity: 0.65;
    cursor: not-allowed;
  }

  @media (max-width: 860px) {
    .auth-studio-shell {
      grid-template-columns: 1fr;
      max-width: 480px;
      min-height: auto;
    }

    .auth-brand-showcase {
      display: none;
    }

    .mobile-brand-header {
      display: flex;
    }

    .auth-form-panel {
      padding: 32px 28px;
    }
  }

  @media (max-width: 520px) {
    .loqui-auth-screen {
      padding: 14px;
      align-items: flex-start;
    }

    .auth-studio-shell {
      border-radius: 20px;
      margin: auto 0;
    }

    .auth-form-panel {
      padding: 24px 20px;
      gap: 16px;
    }

    .panel-main-title {
      font-size: 1.32rem;
    }

    .field-grid-2 {
      grid-template-columns: 1fr;
    }

    .switcher-btn {
      min-height: 42px;
    }
  }

  .auth-legal-note {
    margin: 6px 0 0;
    text-align: center;
    font-size: 0.78rem;
    line-height: 1.5;
    color: var(--loqui-text-muted, #a5a3c2);
  }

  .auth-legal-link {
    border: none;
    background: transparent;
    padding: 0;
    color: var(--loqui-lavender, #ac91ff);
    font: inherit;
    font-weight: 600;
    text-decoration: underline;
    text-underline-offset: 2px;
    cursor: pointer;
  }

  .auth-legal-link:hover {
    color: #d6c8ff;
  }
</style>
