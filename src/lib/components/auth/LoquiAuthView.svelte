<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import LoquiLogo from '../common/LoquiLogo.svelte';

  let mode = $state<'login' | 'register'>('login');
  let loginIdentifier = $state('');
  let loginPassword = $state('');

  let regDisplayName = $state('');
  let regUsername = $state('');
  let regEmail = $state('');
  let regPassword = $state('');
  let regConfirmPassword = $state('');
  let playStyle = $state<'competitive' | 'audiophile' | 'creator'>('competitive');

  let errorMessage = $state('');
  let successMessage = $state('');
  let rememberMe = $state(true);
  let showPassword = $state(false);
  let inputsUnlocked = $state(false);

  function unlockInputs() {
    inputsUnlocked = true;
  }

  function resetAllFields() {
    inputsUnlocked = false;
    loginIdentifier = '';
    loginPassword = '';
    regDisplayName = '';
    regUsername = '';
    regEmail = '';
    regPassword = '';
    regConfirmPassword = '';
    errorMessage = '';
  }

  function handleLogin(e: Event) {
    e.preventDefault();
    errorMessage = '';

    const id = loginIdentifier.trim();
    const pass = loginPassword.trim();

    if (!id || !pass) {
      errorMessage = 'Informe seu usuário/e-mail e sua senha para entrar.';
      return;
    }

    const result = appState.authenticateUser(id, pass);
    if (!result.success) {
      errorMessage = result.error || 'Credenciais inválidas.';
    }
  }

  function handleRegister(e: Event) {
    e.preventDefault();
    errorMessage = '';

    const cleanUser = regUsername.trim().toLowerCase().replace(/[^a-z0-9_]/g, '');
    const cleanName = regDisplayName.trim();
    const cleanEmail = regEmail.trim();

    if (!cleanName || !cleanUser || !cleanEmail || !regPassword) {
      errorMessage = 'Preencha todos os campos obrigatórios para criar sua conta.';
      return;
    }

    if (regPassword.length < 4) {
      errorMessage = 'A senha deve ter pelo menos 4 caracteres.';
      return;
    }

    if (regConfirmPassword && regPassword !== regConfirmPassword) {
      errorMessage = 'As senhas digitadas não coincidem.';
      return;
    }

    const styleLabels = {
      competitive: 'Competitivo FPS',
      audiophile: 'Audiófilo Hi-Fi',
      creator: 'Streamer & Creator',
    };

    appState.registerAccount({
      username: cleanUser,
      displayName: cleanName,
      email: cleanEmail,
      password: regPassword,
      playStyle: styleLabels[playStyle],
    });
  }
</script>

<div class="loqui-auth-screen">
  <!-- Ambient Background -->
  <div class="ambient-emerald-orb orb-1"></div>
  <div class="ambient-emerald-orb orb-2"></div>
  <div class="tactical-grid-overlay"></div>

  <div class="auth-studio-shell">
    <!-- COLUNA ESQUERDA: IDENTIDADE VISUAL LOQUI -->
    <aside class="auth-brand-showcase">
      <div class="showcase-top">
        <div class="brand-badge-row">
          <div class="logo-squircle">
            <LoquiLogo size={34} glow={true} />
          </div>
          <div class="brand-name-stack">
            <span class="brand-title">LOQUI</span>
            <span class="brand-version">STUDIO ENGINE v2.4</span>
          </div>
        </div>

        <h2 class="showcase-headline">
          Voz cristalina.<br />
          <span>Latência invisível.</span>
        </h2>
        <p class="showcase-lead">
          Arquitetura nativa ultraleve criada para jogadores competitivos e entusiastas de áudio de alta fidelidade.
        </p>
      </div>

      <!-- Cards de Telemetria da Identidade Loqui -->
      <div class="showcase-specs-list">
        <div class="spec-feature-card">
          <span class="spec-feat-icon">🎧</span>
          <div class="spec-feat-text">
            <strong>Codec Opus 384kbps Hi-Fi</strong>
            <span>Fidelidade acústica de estúdio sem compressão agressiva</span>
          </div>
        </div>

        <div class="spec-feature-card">
          <span class="spec-feat-icon">⚡</span>
          <div class="spec-feat-text">
            <strong>34 MB RAM • Zero Impacto de FPS</strong>
            <span>Motor nativo em Rust + Svelte 5 para máxima performance</span>
          </div>
        </div>

        <div class="spec-feature-card">
          <span class="spec-feat-icon">🧠</span>
          <div class="spec-feat-text">
            <strong>Isolamento Neural AudioNet</strong>
            <span>Filtro de ruído mecânico em tempo real com 11ms de rota</span>
          </div>
        </div>
      </div>

      <div class="showcase-footer">
        <span class="status-led"></span>
        <span>Servidores São Paulo (LATAM Edge) • 11ms Online</span>
      </div>
    </aside>

    <!-- COLUNA DIREITA: FORMULÁRIO DE LOGIN & CRIAÇÃO DE CONTA -->
    <main class="auth-form-panel">
      <div class="form-panel-header">
        <h1 class="panel-main-title">
          {mode === 'login' ? 'Entrar na sua conta' : 'Criar nova conta'}
        </h1>
        <p class="panel-subtitle">
          {mode === 'login'
            ? 'Acesse o Loqui com suas credenciais de jogador ou administrador.'
            : 'Configure sua identidade gamer no Loqui em segundos.'}
        </p>
      </div>

      <!-- Abas Entrar / Criar Conta -->
      <div class="auth-mode-switcher" role="tablist">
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

          <div class="login-meta-row">
            <label class="checkbox-label">
              <input type="checkbox" bind:checked={rememberMe} />
              <span>Manter sessão conectada</span>
            </label>
          </div>

          <button type="submit" class="primary-submit-btn">
            <span>Entrar no Loqui</span>
            <span class="btn-icon">→</span>
          </button>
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

          <div class="field-block">
            <span class="field-label">PERFIL DE ÁUDIO & JOGO</span>
            <div class="profile-type-grid">
              <button
                type="button"
                class="profile-type-btn"
                class:active={playStyle === 'competitive'}
                onclick={() => (playStyle = 'competitive')}
              >
                <span>🎯</span>
                <span>Competitivo</span>
              </button>
              <button
                type="button"
                class="profile-type-btn"
                class:active={playStyle === 'audiophile'}
                onclick={() => (playStyle = 'audiophile')}
              >
                <span>🎧</span>
                <span>Audiófilo</span>
              </button>
              <button
                type="button"
                class="profile-type-btn"
                class:active={playStyle === 'creator'}
                onclick={() => (playStyle = 'creator')}
              >
                <span>🎙️</span>
                <span>Streamer</span>
              </button>
            </div>
          </div>

          <button type="submit" class="primary-submit-btn">
            <span>Criar Minha Conta</span>
            <span class="btn-icon">⚡</span>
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
    background: #06080c;
    color: #f8fafc;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 24px;
    z-index: 9999;
    overflow-y: auto;
  }

  .ambient-emerald-orb {
    position: absolute;
    border-radius: 50%;
    filter: blur(110px);
    pointer-events: none;
  }

  .orb-1 {
    width: 480px;
    height: 480px;
    background: rgba(16, 185, 129, 0.14);
    top: -120px;
    left: -100px;
  }

  .orb-2 {
    width: 420px;
    height: 420px;
    background: rgba(5, 150, 105, 0.1);
    bottom: -120px;
    right: -80px;
  }

  .tactical-grid-overlay {
    position: absolute;
    inset: 0;
    background-image:
      linear-gradient(rgba(255, 255, 255, 0.018) 1px, transparent 1px),
      linear-gradient(90deg, rgba(255, 255, 255, 0.018) 1px, transparent 1px);
    background-size: 36px 36px;
    pointer-events: none;
  }

  .auth-studio-shell {
    position: relative;
    z-index: 2;
    width: 100%;
    max-width: 920px;
    min-height: 560px;
    background: #0b0f17;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 22px;
    display: grid;
    grid-template-columns: 1fr 1.1fr;
    overflow: hidden;
    box-shadow:
      0 30px 80px rgba(0, 0, 0, 0.85),
      0 0 40px rgba(16, 185, 129, 0.07);
  }

  /* COLUNA ESQUERDA: BRAND SHOWCASE */
  .auth-brand-showcase {
    background: linear-gradient(160deg, #0d151d 0%, #070a0f 100%);
    border-right: 1px solid rgba(255, 255, 255, 0.06);
    padding: 38px 34px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 28px;
  }

  .brand-badge-row {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 28px;
  }

  .logo-squircle {
    width: 48px;
    height: 48px;
    border-radius: 14px;
    background: rgba(16, 185, 129, 0.12);
    border: 1px solid rgba(16, 185, 129, 0.35);
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 0 24px rgba(16, 185, 129, 0.25);
  }

  .brand-name-stack {
    display: flex;
    flex-direction: column;
  }

  .brand-title {
    font-size: 1.35rem;
    font-weight: 900;
    letter-spacing: 0.14em;
    color: #ffffff;
  }

  .brand-version {
    font-size: 0.65rem;
    font-weight: 800;
    letter-spacing: 0.12em;
    color: #10b981;
  }

  .showcase-headline {
    font-size: 1.85rem;
    font-weight: 900;
    line-height: 1.15;
    color: #f8fafc;
    margin: 0 0 12px 0;
    letter-spacing: -0.02em;
  }

  .showcase-headline span {
    color: #10b981;
    text-shadow: 0 0 20px rgba(16, 185, 129, 0.35);
  }

  .showcase-lead {
    font-size: 0.84rem;
    line-height: 1.55;
    color: #94a3b8;
    margin: 0;
  }

  .showcase-specs-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .spec-feature-card {
    background: rgba(255, 255, 255, 0.025);
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 12px;
    padding: 12px 14px;
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .spec-feat-icon {
    font-size: 1.25rem;
    width: 36px;
    height: 36px;
    border-radius: 9px;
    background: rgba(16, 185, 129, 0.1);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  .spec-feat-text {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .spec-feat-text strong {
    font-size: 0.8rem;
    font-weight: 800;
    color: #f1f5f9;
  }

  .spec-feat-text span {
    font-size: 0.71rem;
    color: #64748b;
  }

  .showcase-footer {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 0.72rem;
    font-weight: 700;
    color: #64748b;
  }

  .status-led {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #10b981;
    box-shadow: 0 0 10px #10b981;
  }

  /* COLUNA DIREITA: FORMULÁRIO */
  .auth-form-panel {
    padding: 38px 40px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 20px;
    background: #0b0f17;
  }

  .form-panel-header {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .panel-main-title {
    font-size: 1.45rem;
    font-weight: 900;
    color: #f8fafc;
    margin: 0;
    letter-spacing: -0.01em;
  }

  .panel-subtitle {
    font-size: 0.8rem;
    color: #64748b;
    margin: 0;
  }

  .auth-mode-switcher {
    display: grid;
    grid-template-columns: 1fr 1fr;
    background: #06090e;
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 10px;
    padding: 4px;
    gap: 4px;
  }

  .switcher-btn {
    background: transparent;
    border: none;
    color: #64748b;
    font-size: 0.8rem;
    font-weight: 800;
    padding: 9px 12px;
    border-radius: 7px;
    cursor: pointer;
    transition: all 0.18s ease;
  }

  .switcher-btn:hover {
    color: #cbd5e1;
  }

  .switcher-btn.active {
    background: rgba(16, 185, 129, 0.15);
    color: #34d399;
    border: 1px solid rgba(16, 185, 129, 0.35);
  }

  .auth-alert {
    padding: 10px 14px;
    border-radius: 9px;
    font-size: 0.76rem;
    font-weight: 700;
  }

  .auth-alert.error {
    background: rgba(239, 68, 68, 0.14);
    border: 1px solid rgba(239, 68, 68, 0.35);
    color: #fca5a5;
  }

  .auth-alert.success {
    background: rgba(16, 185, 129, 0.14);
    border: 1px solid rgba(16, 185, 129, 0.35);
    color: #6ee7b7;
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
    font-size: 0.68rem;
    font-weight: 800;
    letter-spacing: 0.06em;
    color: #94a3b8;
  }

  .toggle-pass-btn {
    background: transparent;
    border: none;
    color: #10b981;
    font-size: 0.7rem;
    font-weight: 700;
    cursor: pointer;
    padding: 0;
  }

  .field-input-box {
    display: flex;
    align-items: center;
    background: #06090e;
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 9px;
    padding: 0 12px;
    transition: all 0.18s ease;
  }

  .field-input-box:focus-within {
    border-color: #10b981;
    box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.15);
  }

  .field-prefix {
    color: #64748b;
    font-size: 0.85rem;
    font-weight: 700;
    margin-right: 6px;
  }

  .field-input {
    width: 100%;
    background: transparent;
    border: none;
    color: #f8fafc;
    font-size: 0.84rem;
    padding: 11px 0;
    outline: none;
  }

  .field-input:-webkit-autofill,
  .field-input:-webkit-autofill:hover,
  .field-input:-webkit-autofill:focus {
    -webkit-box-shadow: 0 0 0 1000px #06090e inset !important;
    -webkit-text-fill-color: #f8fafc !important;
    caret-color: #f8fafc;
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
    font-size: 0.75rem;
    color: #94a3b8;
    cursor: pointer;
  }

  .profile-type-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
  }

  .profile-type-btn {
    background: #06090e;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 9px;
    padding: 9px 8px;
    color: #94a3b8;
    font-size: 0.73rem;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    cursor: pointer;
    transition: all 0.18s ease;
  }

  .profile-type-btn.active {
    background: rgba(16, 185, 129, 0.14);
    border-color: #10b981;
    color: #34d399;
  }

  .primary-submit-btn {
    background: #10b981;
    color: #032219;
    border: none;
    border-radius: 10px;
    padding: 13px 18px;
    font-size: 0.86rem;
    font-weight: 900;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    margin-top: 4px;
    transition: all 0.2s ease;
    box-shadow: 0 6px 20px rgba(16, 185, 129, 0.28);
  }

  .primary-submit-btn:hover {
    background: #34d399;
    transform: translateY(-1px);
    box-shadow: 0 8px 25px rgba(16, 185, 129, 0.4);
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
