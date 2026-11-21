<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import LoquiLogo from '../common/LoquiLogo.svelte';

  let mode = $state<'login' | 'register'>('login');
  let email = $state('');
  let password = $state('');
  let username = $state('');
  let displayName = $state('');
  let playStyle = $state<'competitive' | 'audiophile' | 'creator'>('competitive');
  let errorMessage = $state('');
  let rememberMe = $state(true);

  function handleLogin(e: Event) {
    e.preventDefault();
    if (!email || !password) {
      errorMessage = 'Por favor, preencha o e-mail/usuário e a senha.';
      return;
    }
    // Se for moises ou admin, entra como fundador
    if (email.toLowerCase().includes('moises') || email.toLowerCase().includes('admin')) {
      appState.loginAsFounder();
    } else {
      appState.registerAccount({
        username: email.split('@')[0],
        displayName: email.split('@')[0],
        email,
        playStyle: 'Gamer Loqui',
      });
    }
  }

  function handleRegister(e: Event) {
    e.preventDefault();
    if (!username || !displayName || !password) {
      errorMessage = 'Preencha o Nickname, Tag Gamer e Senha para continuar.';
      return;
    }

    const styleLabels = {
      competitive: 'Competitivo FPS (CS2 / Valorant)',
      audiophile: 'Audiófilo & Som Hi-Fi',
      creator: 'Criador de Conteúdo / Streamer',
    };

    appState.registerAccount({
      username,
      displayName,
      email: email || `${username}@loqui.gg`,
      playStyle: styleLabels[playStyle],
    });
  }
</script>

<div class="auth-viewport">
  <!-- Efeito de Fundo: Malha Cyberpunk & Brilho Esmeralda -->
  <div class="auth-ambient-glow"></div>
  <div class="auth-grid-pattern"></div>

  <div class="auth-card-container">
    <!-- Cabeçalho com Logo -->
    <header class="auth-header">
      <div class="logo-wrap">
        <LoquiLogo size={48} glow={true} />
      </div>
      <h1 class="auth-brand-title">LOQUI</h1>
      <p class="auth-brand-sub">Comunicação Gamer de Alta Performance • Codec Opus 384k</p>
    </header>

    <!-- Card de Acesso Rápido: Fundador & Admin -->
    <div class="founder-quick-access-banner">
      <div class="founder-badge-meta">
        <span class="crown-icon">👑</span>
        <div>
          <span class="founder-title">Acesso Master do Fundador</span>
          <span class="founder-desc">Entrar como Moisés (Root Admin & Super Privilégios)</span>
        </div>
      </div>
      <button
        type="button"
        class="founder-login-btn"
        onclick={() => appState.loginAsFounder()}
      >
        ⚡ Entrar como Fundador
      </button>
    </div>

    <!-- Divisor Elegante -->
    <div class="auth-divider">
      <span class="divider-line"></span>
      <span class="divider-text">OU ACESSE SUA CONTA</span>
      <span class="divider-line"></span>
    </div>

    <!-- Alternador Login / Cadastro -->
    <div class="mode-switch-tabs">
      <button
        type="button"
        class="mode-tab-btn"
        class:active={mode === 'login'}
        onclick={() => {
          mode = 'login';
          errorMessage = '';
        }}
      >
        Entrar na Conta
      </button>
      <button
        type="button"
        class="mode-tab-btn"
        class:active={mode === 'register'}
        onclick={() => {
          mode = 'register';
          errorMessage = '';
        }}
      >
        Criar Nova Conta
      </button>
    </div>

    {#if errorMessage}
      <div class="error-toast-banner">
        <span>⚠️ {errorMessage}</span>
      </div>
    {/if}

    <!-- Formulário de Login -->
    {#if mode === 'login'}
      <form class="auth-form" onsubmit={handleLogin}>
        <div class="form-group">
          <label for="auth-login-id" class="form-label">E-mail ou Usuário</label>
          <div class="input-wrap">
            <span class="input-icon">👤</span>
            <input
              id="auth-login-id"
              type="text"
              class="auth-input"
              placeholder="ex: moises ou moises@loqui.gg"
              bind:value={email}
            />
          </div>
        </div>

        <div class="form-group">
          <div class="label-row">
            <label for="auth-login-pass" class="form-label">Senha</label>
            <span class="forgot-link">Esqueceu a senha?</span>
          </div>
          <div class="input-wrap">
            <span class="input-icon">🔒</span>
            <input
              id="auth-login-pass"
              type="password"
              class="auth-input"
              placeholder="••••••••••••"
              bind:value={password}
            />
          </div>
        </div>

        <div class="form-options-row">
          <label class="remember-wrap">
            <input type="checkbox" bind:checked={rememberMe} />
            <span>Lembrar de mim neste dispositivo</span>
          </label>
        </div>

        <button type="submit" class="submit-action-btn">
          <span>Entrar no Loqui</span>
          <span class="btn-arrow">→</span>
        </button>
      </form>
    {:else}
      <!-- Formulário de Registro -->
      <form class="auth-form" onsubmit={handleRegister}>
        <div class="form-columns-row">
          <div class="form-group flex-1">
            <label for="auth-reg-name" class="form-label">Nome de Exibição</label>
            <input
              id="auth-reg-name"
              type="text"
              class="auth-input no-icon"
              placeholder="ex: Moisés"
              bind:value={displayName}
            />
          </div>

          <div class="form-group flex-1">
            <label for="auth-reg-user" class="form-label">Tag Gamer (Handle)</label>
            <div class="input-wrap">
              <span class="input-icon">@</span>
              <input
                id="auth-reg-user"
                type="text"
                class="auth-input"
                placeholder="moises"
                bind:value={username}
              />
            </div>
          </div>
        </div>

        <div class="form-group">
          <label for="auth-reg-email" class="form-label">E-mail</label>
          <div class="input-wrap">
            <span class="input-icon">✉️</span>
            <input
              id="auth-reg-email"
              type="email"
              class="auth-input"
              placeholder="seu.email@exemplo.com"
              bind:value={email}
            />
          </div>
        </div>

        <div class="form-group">
          <label for="auth-reg-pass" class="form-label">Senha de Acesso</label>
          <div class="input-wrap">
            <span class="input-icon">🔒</span>
            <input
              id="auth-reg-pass"
              type="password"
              class="auth-input"
              placeholder="Mínimo 8 caracteres"
              bind:value={password}
            />
          </div>
        </div>

        <!-- Seleção de Estilo de Jogo -->
        <div class="form-group">
          <span class="form-label">Seu Foco Principal:</span>
          <div class="playstyle-cards-grid">
            <button
              type="button"
              class="playstyle-pill"
              class:active={playStyle === 'competitive'}
              onclick={() => (playStyle = 'competitive')}
            >
              <span class="pill-emoji">🎯</span>
              <span>Competitivo FPS</span>
            </button>
            <button
              type="button"
              class="playstyle-pill"
              class:active={playStyle === 'audiophile'}
              onclick={() => (playStyle = 'audiophile')}
            >
              <span class="pill-emoji">🎧</span>
              <span>Audiófilo</span>
            </button>
            <button
              type="button"
              class="playstyle-pill"
              class:active={playStyle === 'creator'}
              onclick={() => (playStyle = 'creator')}
            >
              <span class="pill-emoji">🚀</span>
              <span>Streamer</span>
            </button>
          </div>
        </div>

        <button type="submit" class="submit-action-btn">
          <span>Criar Conta Gamer Grátis</span>
          <span class="btn-arrow">⚡</span>
        </button>
      </form>
    {/if}

    <footer class="auth-footer-notes">
      <span>Loqui Engine v2.4 • Criptografia P2P & Latência Sub-15ms</span>
    </footer>
  </div>
</div>

<style>
  .auth-viewport {
    position: fixed;
    inset: 0;
    background: #080b10;
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 9999;
    padding: 20px;
    overflow-y: auto;
  }

  .auth-ambient-glow {
    position: absolute;
    width: 600px;
    height: 600px;
    background: radial-gradient(circle, rgba(16, 185, 129, 0.12) 0%, rgba(0, 0, 0, 0) 70%);
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    pointer-events: none;
    z-index: 1;
  }

  .auth-grid-pattern {
    position: absolute;
    inset: 0;
    background-image: linear-gradient(rgba(255, 255, 255, 0.02) 1px, transparent 1px),
      linear-gradient(90deg, rgba(255, 255, 255, 0.02) 1px, transparent 1px);
    background-size: 40px 40px;
    pointer-events: none;
    z-index: 1;
  }

  .auth-card-container {
    position: relative;
    z-index: 2;
    background: #0d1219;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 20px;
    width: 100%;
    max-width: 480px;
    padding: 32px;
    box-shadow: 0 25px 60px rgba(0, 0, 0, 0.8), 0 0 30px rgba(16, 185, 129, 0.06);
    display: flex;
    flex-direction: column;
    gap: 20px;
  }

  .auth-header {
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
  }

  .logo-wrap {
    filter: drop-shadow(0 0 16px rgba(16, 185, 129, 0.5));
    margin-bottom: 4px;
  }

  .auth-brand-title {
    font-size: 1.8rem;
    font-weight: 900;
    letter-spacing: 0.12em;
    color: #f8fafc;
    margin: 0;
  }

  .auth-brand-sub {
    font-size: 0.76rem;
    color: #64748b;
    margin: 0;
  }

  /* CARD FUNDADOR */
  .founder-quick-access-banner {
    background: linear-gradient(135deg, rgba(16, 185, 129, 0.15), rgba(6, 78, 59, 0.25));
    border: 1px solid rgba(16, 185, 129, 0.4);
    border-radius: 12px;
    padding: 14px 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }

  .founder-badge-meta {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .crown-icon {
    font-size: 1.5rem;
  }

  .founder-title {
    display: block;
    font-size: 0.85rem;
    font-weight: 800;
    color: #34d399;
    letter-spacing: 0.02em;
  }

  .founder-desc {
    display: block;
    font-size: 0.68rem;
    color: #94a3b8;
  }

  .founder-login-btn {
    background: #10b981;
    color: #042f22;
    border: none;
    border-radius: 8px;
    padding: 8px 14px;
    font-size: 0.75rem;
    font-weight: 800;
    cursor: pointer;
    white-space: nowrap;
    transition: all 0.2s;
    box-shadow: 0 0 14px rgba(16, 185, 129, 0.4);
  }

  .founder-login-btn:hover {
    background: #34d399;
    transform: translateY(-1px);
    box-shadow: 0 0 20px rgba(16, 185, 129, 0.6);
  }

  /* DIVISOR */
  .auth-divider {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .divider-line {
    flex: 1;
    height: 1px;
    background: rgba(255, 255, 255, 0.08);
  }

  .divider-text {
    font-size: 0.65rem;
    font-weight: 700;
    color: #475569;
    letter-spacing: 0.08em;
  }

  /* TABS */
  .mode-switch-tabs {
    display: flex;
    background: #080b10;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 10px;
    padding: 4px;
  }

  .mode-tab-btn {
    flex: 1;
    background: transparent;
    border: none;
    color: #64748b;
    padding: 8px;
    font-size: 0.78rem;
    font-weight: 700;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.2s;
  }

  .mode-tab-btn.active {
    background: rgba(255, 255, 255, 0.08);
    color: #f8fafc;
  }

  .error-toast-banner {
    background: rgba(239, 68, 68, 0.15);
    border: 1px solid rgba(239, 68, 68, 0.3);
    color: #fca5a5;
    padding: 8px 12px;
    border-radius: 8px;
    font-size: 0.75rem;
  }

  /* FORMULÁRIO */
  .auth-form {
    display: flex;
    flex-direction: column;
    gap: 14px;
  }

  .form-group {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .form-columns-row {
    display: flex;
    gap: 12px;
  }

  .flex-1 {
    flex: 1;
  }

  .form-label {
    font-size: 0.72rem;
    font-weight: 700;
    color: #94a3b8;
    letter-spacing: 0.03em;
  }

  .label-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .forgot-link {
    font-size: 0.7rem;
    color: #10b981;
    cursor: pointer;
  }

  .input-wrap {
    display: flex;
    align-items: center;
    background: #06090e;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 8px;
    padding: 0 12px;
    transition: border-color 0.2s;
  }

  .input-wrap:focus-within {
    border-color: #10b981;
    box-shadow: 0 0 10px rgba(16, 185, 129, 0.2);
  }

  .input-icon {
    font-size: 0.85rem;
    color: #64748b;
    margin-right: 8px;
  }

  .auth-input {
    flex: 1;
    background: transparent;
    border: none;
    color: #f8fafc;
    font-size: 0.82rem;
    padding: 10px 0;
    outline: none;
  }

  .auth-input.no-icon {
    background: #06090e;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 8px;
    padding: 10px 12px;
  }

  .auth-input.no-icon:focus {
    border-color: #10b981;
  }

  .form-options-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .remember-wrap {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 0.72rem;
    color: #64748b;
    cursor: pointer;
  }

  .playstyle-cards-grid {
    display: flex;
    gap: 8px;
  }

  .playstyle-pill {
    flex: 1;
    background: #06090e;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 8px;
    padding: 8px 6px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;
    color: #94a3b8;
    font-size: 0.68rem;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.2s;
  }

  .playstyle-pill.active {
    background: rgba(16, 185, 129, 0.12);
    border-color: #10b981;
    color: #34d399;
  }

  .pill-emoji {
    font-size: 1.1rem;
  }

  .submit-action-btn {
    background: #10b981;
    color: #042f22;
    border: none;
    border-radius: 8px;
    padding: 12px;
    font-size: 0.85rem;
    font-weight: 800;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    margin-top: 6px;
    transition: all 0.2s;
  }

  .submit-action-btn:hover {
    background: #34d399;
    box-shadow: 0 0 16px rgba(16, 185, 129, 0.4);
    transform: translateY(-1px);
  }

  .auth-footer-notes {
    text-align: center;
    font-size: 0.68rem;
    color: #475569;
    border-top: 1px solid rgba(255, 255, 255, 0.05);
    padding-top: 14px;
  }
</style>
