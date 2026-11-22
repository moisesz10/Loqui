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

<!-- Gradientes SVG globais da estética Orchid -->
<svg width="0" height="0" style="position:absolute;pointer-events:none;">
  <defs>
    <linearGradient id="lg-grad-purple" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#a78bfa" />
      <stop offset="100%" style="stop-color:#7c3aed" />
    </linearGradient>
    <linearGradient id="lg-grad-cyan" x1="0%" y1="100%" x2="100%" y2="0%">
      <stop offset="0%" style="stop-color:#2dd4bf" />
      <stop offset="100%" style="stop-color:#06b6d4" />
    </linearGradient>
    <linearGradient id="lg-grad-pink" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#c084fc" />
      <stop offset="100%" style="stop-color:#f0abfc" />
    </linearGradient>
    <linearGradient id="lg-grad-blue" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#818cf8" />
      <stop offset="100%" style="stop-color:#6366f1" />
    </linearGradient>
  </defs>
</svg>

<div class="loqui-auth-screen">
  <!-- Ambient Background Orbs (Orchid Indigo & Lavender) -->
  <div class="ambient-orchid-orb orb-1"></div>
  <div class="ambient-orchid-orb orb-2"></div>
  <div class="ambient-orchid-orb orb-3"></div>

  <div class="auth-studio-shell border_component">
    <!-- COLUNA ESQUERDA: ORCHID IDENTITY & TELEMETRY SHOWCASE -->
    <aside class="auth-brand-showcase">
      <div class="showcase-top">
        <div class="brand-header-bar">
          <div class="brand-badge-row">
            <div class="logo-squircle border_component">
              <LoquiLogo size={32} glow={true} />
            </div>
            <div class="brand-name-stack">
              <span class="brand-title">LOQUI</span>
              <span class="brand-version">ORCHID AUDIO ENGINE v2.4</span>
            </div>
          </div>

          <div class="section-intro_tag">
            <span>Control Plane for Voice</span>
          </div>
        </div>

        <h2 class="showcase-headline">
          Voz cristalina na camada de <span class="text-color-lime">baixa latência.</span>
        </h2>
        <p class="showcase-lead">
          O Loqui elimina gargalos de comunicação com áudio Opus de estúdio, isolamento neural e consumo invisível de recursos.
        </p>
      </div>

      <!-- Bento Stats Grid no estilo Orchid (.results_large-number + .lavendar-gradient) -->
      <div class="orchid-bento-metrics">
        <div class="orchid-stat-card border_component">
          <div class="stat-top-line">
            <span class="stat-number">384</span>
            <span class="stat-unit lavendar-gradient">kbps</span>
          </div>
          <span class="stat-caption">Codec Opus Hi-Fi Estéreo</span>
        </div>

        <div class="orchid-stat-card border_component">
          <div class="stat-top-line">
            <span class="stat-number">34</span>
            <span class="stat-unit lavendar-gradient">MB</span>
          </div>
          <span class="stat-caption">Pegada nativa Rust + Svelte</span>
        </div>

        <div class="orchid-stat-card border_component">
          <div class="stat-top-line">
            <span class="stat-number">11</span>
            <span class="stat-unit text-color-lime">ms</span>
          </div>
          <span class="stat-caption">Rota Direta LATAM Edge</span>
        </div>
      </div>

      <!-- Grade Interativa de Cubos Isométricos 3D (Assinatura Visual Orchid) -->
      <div class="orchid-cube-cluster">
        {#each [0, 1, 2, 3, 4] as idx (idx)}
          <div class="orchid-cube-cell" title="Nó de Áudio P2P #{idx + 1}">
            <svg class="cube-skeleton" viewBox="0 0 85 106" fill="none">
              <path d="M19.5667 100.353L2.84277 89.6076V32.7361M19.5667 100.353V43.482M19.5667 100.353L36.2971 89.6076V89.5259L81.8015 60.0623V41.2044L36.2971 70.6739V32.7362M2.84277 32.7361L19.5667 43.482M2.84277 32.7361L19.5667 21.9844L36.2971 32.7362M19.5667 43.482L36.2971 32.7362" stroke="#EDEDED" stroke-opacity="0.16" stroke-width="0.75" stroke-linejoin="round" />
              <path d="M51.4478 42.5235L36.4051 32.7821L25.583 25.9438V4.42188L81.8017 41.0588L36.4051 70.7373V52.2707L51.4478 42.5293V42.5235Z" stroke="#EDEDED" stroke-opacity="0.16" stroke-width="0.75" stroke-linejoin="round" />
              <path d="M2.84277 11.0551V25.235L19.5491 35.9751V21.7893L2.84277 11.0551ZM2.84277 11.0551L19.5491 0.31543L36.2613 11.0555L19.555 21.7897L2.84277 11.0551ZM36.2588 11.0551L19.5525 21.7893V35.9751L36.2588 25.235V11.0551Z" stroke="#EDEDED" stroke-opacity="0.16" stroke-width="0.75" stroke-linejoin="round" />
            </svg>
            <svg class="cube-colorful" viewBox="0 0 85 106" fill="none">
              <path d="M19.5667 100.353L2.84277 89.6076V32.7361L19.5667 43.482V100.353Z" fill="url(#lg-grad-blue)" fill-opacity="0.85" />
              <path d="M19.5667 100.353L36.2971 89.6076V89.5259L81.8015 60.0623V41.2044L36.2971 70.6739V32.7362L19.5667 43.482V100.353Z" fill="url(#lg-grad-purple)" fill-opacity="0.7" />
              <path d="M2.84277 32.7361L19.5667 43.482L36.2971 32.7362L19.5667 21.9844L2.84277 32.7361Z" fill="#9b7ef0" fill-opacity="0.5" />
              <path d="M51.4478 42.5235L36.4051 32.7821L25.583 25.9438V4.42188L81.8017 41.0588L36.4051 70.7373V52.2707L51.4478 42.5293V42.5235Z" fill="url(#lg-grad-cyan)" fill-opacity="0.8" />
              <path d="M2.84277 11.0551V25.235L19.5491 35.9751V21.7893L2.84277 11.0551Z" fill="url(#lg-grad-blue)" fill-opacity="0.9" />
              <path d="M2.84277 11.0551L19.5491 0.31543L36.2613 11.0555L19.555 21.7897L2.84277 11.0551Z" fill="#c4b5fd" fill-opacity="0.85" />
              <path d="M36.2588 11.0551L19.5525 21.7893V35.9751L36.2588 25.235V11.0551Z" fill="url(#lg-grad-pink)" fill-opacity="0.75" />
            </svg>
          </div>
        {/each}
      </div>

      <div class="showcase-footer">
        <span class="status-led"></span>
        <span>Cluster São Paulo (LATAM Edge) • Criptografia P2P Ativa</span>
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
            ? 'Acesse o Loqui com suas credenciais de jogador ou administrador.'
            : 'Configure sua identidade gamer no Loqui em segundos.'}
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

          <div class="login-meta-row">
            <label class="checkbox-label">
              <input type="checkbox" class="orchid-checkbox" bind:checked={rememberMe} />
              <span>Manter sessão conectada</span>
            </label>
          </div>

          <button type="submit" class="orchid-submit-btn border_component">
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

          <button type="submit" class="orchid-submit-btn border_component">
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

  .orb-3 {
    width: 340px;
    height: 340px;
    background: radial-gradient(circle, rgba(221, 255, 111, 0.08) 0%, rgba(8, 0, 35, 0) 70%);
    top: 40%;
    left: 42%;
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
    max-width: 980px;
    min-height: 590px;
    background-color: #080023;
    background-image: linear-gradient(180deg, rgba(255, 255, 255, 0.01) 0%, rgba(255, 255, 255, 0.05) 100%);
    border-radius: 1.5rem;
    display: grid;
    grid-template-columns: 1.05fr 1fr;
    overflow: hidden;
    box-shadow:
      0 32px 90px rgba(0, 0, 0, 0.85),
      0 0 60px rgba(94, 48, 255, 0.16);
  }

  /* COLUNA ESQUERDA: ORCHID SHOWCASE */
  .auth-brand-showcase {
    background: linear-gradient(165deg, rgba(36, 17, 61, 0.65) 0%, rgba(8, 0, 35, 0.92) 100%);
    border-right: 1px solid rgba(172, 145, 255, 0.16);
    padding: 36px 34px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 24px;
  }

  .brand-header-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    margin-bottom: 24px;
    flex-wrap: wrap;
  }

  .brand-badge-row {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .logo-squircle {
    width: 48px;
    height: 48px;
    border-radius: 14px;
    background: linear-gradient(180deg, #24113d 0%, #15092b 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 0 24px rgba(142, 111, 255, 0.3);
  }

  .brand-name-stack {
    display: flex;
    flex-direction: column;
  }

  .brand-title {
    font-size: 1.35rem;
    font-weight: 900;
    letter-spacing: 0.14em;
    color: #ededed;
  }

  .brand-version {
    font-size: 0.64rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    color: #ac91ff;
    font-family: 'Inconsolata', monospace;
  }

  /* Assinatura .section-intro_tag do Orchid */
  .section-intro_tag {
    background-image: linear-gradient(#24113d, #352154);
    border-radius: 31.25rem;
    padding: 0.4rem 0.9rem;
    font-size: 0.75rem;
    font-weight: 600;
    color: #ededed;
    display: inline-flex;
    align-items: center;
    position: relative;
  }

  .section-intro_tag::before {
    content: '';
    position: absolute;
    inset: 0;
    padding: 1px;
    border-radius: inherit;
    pointer-events: none;
    background: linear-gradient(
      to bottom,
      rgba(142, 111, 255, 1) 0%,
      rgba(142, 111, 255, 0.2) 100%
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

  .showcase-headline {
    font-size: 1.85rem;
    font-weight: 800;
    line-height: 1.18;
    color: #ededed;
    margin: 0 0 12px 0;
    letter-spacing: -0.02em;
  }

  .text-color-lime {
    color: #ddff6f;
  }

  .lavendar-gradient {
    background: -webkit-linear-gradient(
      rgba(142, 111, 255, 0.45),
      rgba(172, 145, 255, 1)
    );
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
  }

  .showcase-lead {
    font-size: 0.86rem;
    line-height: 1.55;
    color: #babcd8;
    margin: 0;
  }

  /* Bento Stats */
  .orchid-bento-metrics {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 10px;
  }

  .orchid-stat-card {
    background-color: #080023;
    background-image: linear-gradient(180deg, rgba(255, 255, 255, 0) 0%, rgba(255, 255, 255, 0.05) 100%);
    border-radius: 1rem;
    padding: 14px 12px;
    display: flex;
    flex-direction: column;
    gap: 4px;
    transition: transform 0.2s ease;
  }

  .orchid-stat-card:hover {
    transform: translateY(-2px);
  }

  .stat-top-line {
    display: flex;
    align-items: baseline;
    gap: 3px;
  }

  .stat-number {
    font-size: 1.55rem;
    font-weight: 800;
    background: -webkit-linear-gradient(
      rgba(237, 237, 237, 0.45),
      rgba(237, 237, 237, 1)
    );
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
  }

  .stat-unit {
    font-size: 0.85rem;
    font-weight: 800;
  }

  .stat-caption {
    font-size: 0.69rem;
    color: #9999a7;
    line-height: 1.3;
  }

  /* Grade de Cubos 3D do Orchid */
  .orchid-cube-cluster {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 12px;
    padding: 12px 14px;
    background: rgba(255, 255, 255, 0.02);
    border-radius: 1rem;
    border: 1px solid rgba(172, 145, 255, 0.12);
  }

  .orchid-cube-cell {
    position: relative;
    aspect-ratio: 85 / 106;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
  }

  .orchid-cube-cell svg {
    width: 100%;
    height: 100%;
    display: block;
  }

  .orchid-cube-cell .cube-skeleton {
    transition: opacity 0.3s ease;
  }

  .orchid-cube-cell .cube-colorful {
    position: absolute;
    inset: 0;
    opacity: 0.32;
    transition:
      opacity 0.35s ease,
      filter 0.35s ease,
      transform 0.35s ease;
  }

  .orchid-cube-cell:hover .cube-skeleton {
    opacity: 0;
  }

  .orchid-cube-cell:hover .cube-colorful {
    opacity: 1;
    filter: drop-shadow(0 0 10px rgba(172, 145, 255, 0.45));
    transform: scale(1.07);
  }

  .showcase-footer {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 0.74rem;
    font-weight: 600;
    color: #babcd8;
  }

  .status-led {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #ddff6f;
    box-shadow: 0 0 10px #ddff6f;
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

  .profile-type-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
  }

  .profile-type-btn {
    background: rgba(237, 237, 237, 0.06);
    border: 1.5px solid rgba(172, 145, 255, 0.15);
    border-radius: 0.65rem;
    padding: 9px 8px;
    color: #babcd8;
    font-size: 0.74rem;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    cursor: pointer;
    transition: all 0.2s ease;
  }

  .profile-type-btn:hover {
    border-color: rgba(172, 145, 255, 0.4);
    color: #ededed;
  }

  .profile-type-btn.active {
    background: linear-gradient(180deg, rgba(118, 85, 221, 0.28) 0%, rgba(88, 44, 223, 0.22) 100%);
    border-color: #ac91ff;
    color: #ddff6f;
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
