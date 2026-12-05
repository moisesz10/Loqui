<script lang="ts">
  import { onMount } from 'svelte';
  import { appState } from '../../services/app-state.svelte';
  import { apiClient } from '../../services/api-client';
  import LoquiLogo from '../common/LoquiLogo.svelte';

  let mode = $state<'login' | 'register' | 'forgot' | 'reset'>('login');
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
  <!-- Ambient Background Orbs (Orchid Indigo & Lavender) -->
  <div class="ambient-orchid-orb orb-1"></div>
  <div class="ambient-orchid-orb orb-2"></div>

  <div class="auth-studio-shell border_component">
    <!-- COLUNA ESQUERDA: ORCHID IDENTITY SHOWCASE (CLEAN) -->
    <aside class="auth-brand-showcase">
      <div class="showcase-top">
        <div class="brand-badge-row">
          <div class="logo-squircle border_component">
            <LoquiLogo size={48} color="#ffffff" glow={true} />
          </div>
          <span class="brand-title">LOQUI</span>
        </div>

        <h2 class="showcase-headline">
          Comunicação <span class="text-color-lime">instantânea</span>, leve e sem distrações.
        </h2>
      </div>
    </aside>

    <!-- COLUNA DIREITA: FORMULÁRIO DE LOGIN & CRIAÇÃO DE CONTA (.hbspt-form style) -->
    <main class="auth-form-panel">
      <div class="form-panel-header">
        <h1 class="panel-main-title">
          {mode === 'login' ? 'Entrar na sua conta' : 'Criar nova conta'}
        </h1>
        <p class="panel-subtitle">
          {mode === 'login'
            ? 'Acesse o Loqui com seu usuário ou e-mail.'
            : 'Configure sua conta no Loqui em segundos.'}
        </p>
      </div>

      <!-- Abas Entrar / Criar Conta -->
      <div class="auth-mode-switcher border_component" role="tablist">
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

      {#if errorMessage}
        <div class="auth-alert error">
          <span>⚠️ {errorMessage}</span>
        </div>
      {/if}

      {#if successMessage}
        <div class="auth-alert success">
          <span>✓ {successMessage}</span>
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

          <button type="submit" class="orchid-submit-btn border_component">
            <span>Criar Minha Conta</span>
            <span class="btn-icon">→</span>
          </button>
        </form>
      {/if}
    </main>
  </div>
</div>

<style>
  .loqui-auth-screen {
    position: fixed;
    inset: 0;
    background-color: #080023;
    color: #ededed;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 24px;
    z-index: 9999;
    overflow-y: auto;
  }

  /* Ambient Orbs inspirados nos gradientes do Orchid Security */
  .ambient-orchid-orb {
    position: absolute;
    border-radius: 50%;
    filter: blur(120px);
    pointer-events: none;
  }

  .orb-1 {
    width: 560px;
    height: 560px;
    background: radial-gradient(circle, rgba(94, 48, 255, 0.28) 0%, rgba(8, 0, 35, 0) 70%);
    top: -140px;
    left: -100px;
  }

  .orb-2 {
    width: 500px;
    height: 500px;
    background: radial-gradient(circle, rgba(172, 145, 255, 0.2) 0%, rgba(8, 0, 35, 0) 70%);
    bottom: -140px;
    right: -100px;
  }

  /* Assinatura .border_component do Orchid Security (Hollow Gradient Mask Border) */
  .border_component {
    position: relative;
  }

  .border_component::before {
    content: '';
    position: absolute;
    pointer-events: none;
    inset: 0;
    padding: 1.5px;
    border-radius: inherit;
    background: linear-gradient(
      to bottom,
      rgba(172, 145, 255, 0.14) 0%,
      rgba(172, 145, 255, 0.28) 100%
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
    max-width: 900px;
    min-height: 500px;
    background-color: #080023;
    background-image: linear-gradient(180deg, rgba(255, 255, 255, 0.01) 0%, rgba(255, 255, 255, 0.04) 100%);
    border-radius: 1.5rem;
    display: grid;
    grid-template-columns: 1fr 1fr;
    overflow: hidden;
    box-shadow:
      0 32px 90px rgba(0, 0, 0, 0.85),
      0 0 60px rgba(94, 48, 255, 0.14);
  }

  /* COLUNA ESQUERDA: ORCHID SHOWCASE (CLEAN) */
  .auth-brand-showcase {
    background: linear-gradient(165deg, rgba(36, 17, 61, 0.55) 0%, rgba(8, 0, 35, 0.92) 100%);
    border-right: 1px solid rgba(172, 145, 255, 0.14);
    padding: 48px 42px;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }

  .brand-badge-row {
    display: flex;
    align-items: center;
    gap: 18px;
    margin-bottom: 32px;
  }

  .logo-squircle {
    width: 68px;
    height: 68px;
    border-radius: 18px;
    background: linear-gradient(135deg, #683de8 0%, #8b28e0 48%, #4752e8 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 0 28px rgba(139, 40, 224, 0.45);
  }

  .brand-title {
    font-size: 2.05rem;
    font-weight: 900;
    letter-spacing: 0.16em;
    color: #ededed;
  }

  .showcase-headline {
    font-size: 2rem;
    font-weight: 800;
    line-height: 1.24;
    color: #ededed;
    margin: 0;
    letter-spacing: -0.025em;
  }

  .text-color-lime {
    color: #ddff6f;
  }

  /* COLUNA DIREITA: FORMULÁRIO (.hbspt-form style) */
  .auth-form-panel {
    padding: 38px 40px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 20px;
    background-image: linear-gradient(180deg, rgba(255, 255, 255, 0) 0%, rgba(255, 255, 255, 0.04) 100%);
  }

  .form-panel-header {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .panel-main-title {
    font-size: 1.5rem;
    font-weight: 800;
    color: #ededed;
    margin: 0;
    letter-spacing: -0.015em;
  }

  .panel-subtitle {
    font-size: 0.82rem;
    color: #9999a7;
    margin: 0;
  }

  .auth-mode-switcher {
    display: grid;
    grid-template-columns: 1fr 1fr;
    background: rgba(13, 10, 33, 0.9);
    border-radius: 31.25rem;
    padding: 4px;
    gap: 4px;
  }

  .switcher-btn {
    background: transparent;
    border: none;
    color: #9999a7;
    font-size: 0.82rem;
    font-weight: 700;
    padding: 9px 14px;
    border-radius: 31.25rem;
    cursor: pointer;
    transition: all 0.2s ease;
  }

  .switcher-btn:hover {
    color: #ededed;
  }

  .switcher-btn.active {
    background-image: linear-gradient(#7655dd, #582cdf);
    color: #ededed;
    box-shadow: 0 4px 16px rgba(94, 48, 255, 0.35);
  }

  .auth-alert {
    padding: 10px 14px;
    border-radius: 0.65rem;
    font-size: 0.78rem;
    font-weight: 600;
  }

  .auth-alert.error {
    background: rgba(255, 107, 111, 0.14);
    border: 1px solid rgba(255, 107, 111, 0.4);
    color: #ff6b6f;
  }

  .auth-alert.success {
    background: rgba(221, 255, 111, 0.12);
    border: 1px solid rgba(221, 255, 111, 0.35);
    color: #ddff6f;
  }

  .loqui-form {
    display: flex;
    flex-direction: column;
    gap: 14px;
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
  }

  .field-label-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .field-label {
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    color: #babcd8;
  }

  .toggle-pass-btn {
    background: transparent;
    border: none;
    color: #ac91ff;
    font-size: 0.72rem;
    font-weight: 700;
    cursor: pointer;
    padding: 0;
  }

  /* Assinatura .hs-input do Orchid Security */
  .field-input-box {
    display: flex;
    align-items: center;
    background-color: rgba(237, 237, 237, 0.08);
    border: 2px solid rgba(172, 145, 255, 0.14);
    border-radius: 0.6rem;
    padding: 0 12px;
    transition: all 0.2s ease;
  }

  .field-input-box:focus-within {
    border-color: #ac91ff;
    box-shadow: 0 0 0 3px rgba(172, 145, 255, 0.18);
  }

  .field-prefix {
    color: #ac91ff;
    font-size: 0.86rem;
    font-weight: 700;
    margin-right: 6px;
  }

  .field-input {
    width: 100%;
    background: transparent;
    border: none;
    color: #ededed;
    font-size: 0.88rem;
    padding: 11px 0;
    outline: none;
  }

  .field-input:-webkit-autofill,
  .field-input:-webkit-autofill:hover,
  .field-input:-webkit-autofill:focus {
    -webkit-box-shadow: 0 0 0 1000px #120b2e inset !important;
    -webkit-text-fill-color: #ededed !important;
    caret-color: #ededed;
  }

  .login-meta-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .checkbox-label {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 0.78rem;
    color: #babcd8;
    cursor: pointer;
  }

  .orchid-checkbox {
    accent-color: #643cde;
    width: 16px;
    height: 16px;
  }

  /* Assinatura .hs-button / .new-button.purple do Orchid Security */
  .orchid-submit-btn {
    background-image: linear-gradient(#7655dd, #582cdf);
    color: #ededed;
    border: none;
    border-radius: 31.25rem;
    padding: 14px 22px;
    font-size: 0.92rem;
    font-weight: 700;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
    margin-top: 6px;
    transition: all 0.25s ease;
    box-shadow: 0 8px 24px rgba(88, 44, 223, 0.4);
  }

  .orchid-submit-btn:hover {
    background-image: linear-gradient(#805fe6, #6136e7);
    transform: translateY(-2px);
    box-shadow: 0 12px 30px rgba(128, 95, 230, 0.55);
  }

  @media (max-width: 820px) {
    .auth-studio-shell {
      grid-template-columns: 1fr;
    }

    .auth-brand-showcase {
      display: none;
    }
  }
</style>
