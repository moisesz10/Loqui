<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import ZipGem from '../common/ZipGem.svelte';
  import LoquiLogo from '../common/LoquiLogo.svelte';

  let activeTab = $state<'all' | 'claimed'>('all');
  let isQuestStarted = $state(false);
  let questProgress = $state(0);
  let showClaimSuccess = $state(false);

  function handlePreviewTheme() {
    appState.toggleViceCityTheme();
  }

  function handleStartQuest() {
    isQuestStarted = true;
    let timer = setInterval(() => {
      questProgress += 20;
      if (questProgress >= 100) {
        clearInterval(timer);
        showClaimSuccess = true;
        if (appState.currentUser.zip !== undefined) {
          appState.updateProfile({ zip: (appState.currentUser.zip || 0) + 500 });
        }
      }
    }, 400);
  }
</script>

<div class="quests-container" role="main" aria-label="Loqui Quests e Desafios">
  <!-- BARRA SUPERIOR DE NAVEGAÇÃO DAS QUESTS (Conforme Captura 15) -->
  <header class="quests-top-bar">
    <div class="top-bar-left">
      <button
        class="quests-settings-btn"
        onclick={() => appState.openSettings('activity-privacy')}
        title="Configurações de Quests e Privacidade"
      >
        <svg
          width="18"
          height="18"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
        >
          <circle cx="12" cy="12" r="3" />
          <path
            d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"
          />
        </svg>
      </button>

      <div class="quests-tabs-group">
        <button
          class="tab-btn"
          class:active={activeTab === 'all'}
          onclick={() => (activeTab = 'all')}
        >
          All Quests
        </button>
        <button
          class="tab-btn"
          class:active={activeTab === 'claimed'}
          onclick={() => (activeTab = 'claimed')}
        >
          Claimed Quests
        </button>
      </div>
    </div>

    <!-- Saldo de Moedas Zip (Esmeralda Verde) -->
    <button
      class="zip-balance-pill"
      onclick={() => appState.setHomeTab('shop')}
      title="Seu saldo de Zip - Clique para ir à Loja"
    >
      <ZipGem size={18} glow={true} />
      <span class="zip-count-val">{appState.currentUser.zip ?? 0}</span>
      <span class="zip-label-text">Zip</span>
    </button>
  </header>

  <!-- CONTEÚDO PRINCIPAL DE QUESTS -->
  <div class="quests-scroll-area">
    {#if activeTab === 'all'}
      <!-- HERO BANNER: GRAND THEFT AUTO VI (Conforme Captura 15) -->
      <section class="gta6-hero-banner">
        <div class="hero-bg-overlay"></div>
        <div class="hero-silhouette-art">
          <!-- Ilustração Vetorial Estilo GTA VI Vice City com Palmeiras e Pôr do Sol Neon -->
          <div class="sunset-circle"></div>
          <div class="palms-silhouette">🌴 🌆 🌴</div>
        </div>

        <div class="hero-content">
          <div class="hero-top-badges">
            <div class="gta-logo-badge">
              <span class="gta-vi-roman">VI</span>
              <div class="gta-sub">
                <span>grand</span>
                <span>theft</span>
                <span>auto</span>
              </div>
            </div>
            <span class="sponsored-tag">Sponsored</span>
          </div>

          <h1 class="hero-title">GRAND THEFT AUTO VI</h1>

          <p class="hero-synopsis">
            Vice City, USA. Jason and Lucia have always known the deck is stacked against them. But
            when an easy score goes wrong, they find themselves on the darkest side of the sunniest
            place in America, in the middle of a criminal conspiracy stretching across the state of
            Leonida — forced to rely on each other more than ever if they want to make it out alive.
          </p>

          <div class="hero-action-row">
            <button
              class="hero-buy-btn"
              onclick={() => alert('Redirecionando para pré-venda oficial de Grand Theft Auto VI')}
            >
              Buy Now
            </button>
          </div>
        </div>
      </section>

      <!-- CARDS DE RECOMPENSAS / QUESTS ABAIXO DO BANNER -->
      <div class="quests-cards-grid">
        <!-- CARD 1: Give Loqui a Vice City Makeover -->
        <article class="quest-card theme-makeover-card">
          <div class="card-left-info">
            <h2 class="card-title">Give Loqui a Vice City Makeover</h2>
            <p class="card-desc">
              Make Loqui feel like Vice City. Active during the Grand Theft Auto VI event. Remove
              anytime. Theme lasts until 12/13/2026 for non-Speed and Speed Basic members and until
              2/20/2027 for Speed Pro members.
            </p>

            <ul class="perks-checklist">
              <li class="perk-item">
                <span class="perk-icon">🎨</span>
                <span class="perk-name">Color Theme (Vice City Neon)</span>
              </li>
              <li class="perk-item">
                <span class="perk-icon">Aa</span>
                <span class="perk-name">Display Name Style</span>
              </li>
              <li class="perk-item">
                <span class="perk-icon">🎮</span>
                <span class="perk-name">App Icon</span>
              </li>
            </ul>

            <div class="card-btn-wrap">
              <button
                class="preview-theme-btn"
                class:active-theme={appState.isViceCityThemeActive}
                onclick={handlePreviewTheme}
              >
                {appState.isViceCityThemeActive ? '✓ Revert to Normal Theme' : 'Preview Theme'}
              </button>
            </div>
          </div>

          <!-- Arte Gráfica de Preview do Tema -->
          <div class="card-art-preview">
            <div class="mini-app-mockup">
              <div class="mockup-header">
                <span class="mock-dot d1"></span>
                <span class="mock-dot d2"></span>
                <span class="mock-dot d3"></span>
              </div>
              <div class="mockup-body">
                <div class="mock-sidebar"></div>
                <div class="mock-chat">
                  <div class="mock-bubble neon-pink">VICE CITY</div>
                  <div class="mock-bubble neon-cyan">GTA VI ✦ LOQUI</div>
                </div>
              </div>
            </div>
          </div>
        </article>

        <!-- CARD 2: I HEART VICE CITY Avatar (Com Nossa Logo Central!) -->
        <article class="quest-card avatar-decoration-card">
          <div class="avatar-card-header">
            <span class="badge-pill deco-pill">AVATAR DECORATION</span>
            <span class="badge-pill timer-pill">⏱ 17D 6H</span>
          </div>

          <!-- Emblema Circular com nossa Logo Loqui e texto I ❤️ VICE CITY -->
          <div class="avatar-emblem-container">
            <div class="vice-city-outer-circle">
              <div class="circular-text-top">I ❤️ VICE CITY</div>
              <div class="center-loqui-logo">
                <LoquiLogo size={46} glow={true} />
              </div>
              <div class="circular-text-bottom">★ LOQUI ★</div>
            </div>
          </div>

          <div class="avatar-card-details">
            <h3 class="reward-title">I HEART VICE CITY Avatar</h3>
            <div class="sponsor-meta">
              <span class="rockstar-check">✓</span>
              <span class="sponsor-name">Rockstar Games</span>
              <span class="bullet">•</span>
              <span class="percent-val">{questProgress}%</span>
            </div>

            <!-- Barra de Progresso da Quest -->
            <div class="quest-progress-track">
              <div class="quest-progress-bar" style="width: {questProgress}%;"></div>
            </div>

            {#if showClaimSuccess}
              <div class="quest-completed-badge">
                🎉 Recompensa Resgatada! +500 Zip Adicionados!
              </div>
            {:else}
              <button
                class="start-quest-btn"
                class:in-progress={isQuestStarted}
                disabled={isQuestStarted}
                onclick={handleStartQuest}
              >
                {isQuestStarted ? `Completando Quest... (${questProgress}%)` : 'Start Quest'}
              </button>
            {/if}
          </div>
        </article>

        <!-- CARD 3: Voice Squad Streaming Quest -->
        <article class="quest-card bonus-zip-card">
          <div class="avatar-card-header">
            <span class="badge-pill zip-pill">BONUS ZIP QUEST</span>
            <span class="badge-pill timer-pill">⏱ 12D 4H</span>
          </div>

          <div class="zip-gem-hero-wrap">
            <ZipGem size={62} glow={true} />
          </div>

          <div class="avatar-card-details">
            <h3 class="reward-title">Voice Squad Streamer</h3>
            <p class="quest-mini-desc">
              Entre em uma sala de voz com amigos e transmita seu jogo por 15 minutos.
            </p>
            <div class="zip-reward-payout">
              <span class="payout-label">Recompensa:</span>
              <div class="payout-tag">
                <ZipGem size={18} />
                <span>+ 500 Zip</span>
              </div>
            </div>

            <button
              class="start-quest-btn"
              onclick={() => alert('Iniciando rastreamento de voz e transmissão no canal!')}
            >
              Participar da Quest
            </button>
          </div>
        </article>
      </div>
    {:else}
      <!-- ABA CLAIMED QUESTS -->
      <div class="claimed-quests-empty">
        <div class="claimed-icon">🏆</div>
        <h3>Suas Quests Concluídas</h3>
        <p>
          Você ainda não completou nenhuma missão recente neste mês. Inicie uma missão acima para
          ganhar Zip e decorações exclusivas!
        </p>
        <button class="back-all-btn" onclick={() => (activeTab = 'all')}>
          Ver Quests Disponíveis
        </button>
      </div>
    {/if}
  </div>
</div>

<style>
  .quests-container {
    flex: 1;
    display: flex;
    flex-direction: column;
    min-width: 0;
    height: 100%;
    background-color: var(--bg-chat, #101115);
    color: #f3f4f6;
    overflow: hidden;
  }

  /* BARRA SUPERIOR */
  .quests-top-bar {
    height: 48px;
    padding: 0 18px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1px solid var(--border-subtle, #1a1c22);
    background-color: var(--bg-sidebar-channels, #0a0b0e);
    flex-shrink: 0;
  }

  .top-bar-left {
    display: flex;
    align-items: center;
    gap: 16px;
  }

  .quests-settings-btn {
    background: transparent;
    border: none;
    color: #9ca3af;
    cursor: pointer;
    display: flex;
    align-items: center;
    padding: 6px;
    border-radius: 6px;
    transition:
      background-color 0.15s,
      color 0.15s;
  }

  .quests-settings-btn:hover {
    background-color: rgba(255, 255, 255, 0.08);
    color: #ffffff;
  }

  .quests-tabs-group {
    display: flex;
    gap: 8px;
  }

  .tab-btn {
    background: transparent;
    border: none;
    color: #9ca3af;
    font-size: 14px;
    font-weight: 600;
    padding: 6px 12px;
    border-radius: 6px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .tab-btn:hover {
    color: #f3f4f6;
    background-color: rgba(255, 255, 255, 0.05);
  }

  .tab-btn.active {
    color: #ffffff;
    background-color: rgba(255, 255, 255, 0.12);
  }

  /* PILULA DE SALDO ZIP (ESMERALDA VERDE) */
  .zip-balance-pill {
    display: flex;
    align-items: center;
    gap: 8px;
    background: rgba(16, 185, 129, 0.12);
    border: 1px solid rgba(16, 185, 129, 0.35);
    padding: 5px 14px;
    border-radius: 20px;
    cursor: pointer;
    transition: all 0.2s cubic-bezier(0.34, 1.56, 0.64, 1);
  }

  .zip-balance-pill:hover {
    background: rgba(16, 185, 129, 0.22);
    border-color: #10b981;
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(16, 185, 129, 0.25);
  }

  .zip-count-val {
    font-size: 14px;
    font-weight: 700;
    color: #34d399;
  }

  .zip-label-text {
    font-size: 12px;
    font-weight: 600;
    color: #a7f3d0;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }

  /* SCROLL AREA */
  .quests-scroll-area {
    flex: 1;
    overflow-y: auto;
    padding: 24px;
    display: flex;
    flex-direction: column;
    gap: 24px;
  }

  /* HERO BANNER GTA VI */
  .gta6-hero-banner {
    position: relative;
    border-radius: 16px;
    overflow: hidden;
    padding: 36px 40px;
    background: linear-gradient(135deg, #18092e 0%, #3b1156 40%, #831843 80%, #fb7185 100%);
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.5);
    border: 1px solid rgba(251, 113, 133, 0.25);
  }

  .hero-silhouette-art {
    position: absolute;
    right: 40px;
    top: 50%;
    transform: translateY(-50%);
    pointer-events: none;
    opacity: 0.4;
    font-size: 84px;
    filter: drop-shadow(0 0 20px rgba(236, 72, 153, 0.8));
    display: flex;
    align-items: center;
    gap: 16px;
  }

  .sunset-circle {
    width: 140px;
    height: 140px;
    border-radius: 50%;
    background: linear-gradient(to top, #f43f5e, #fbbf24);
    box-shadow: 0 0 50px #f43f5e;
  }

  .hero-content {
    position: relative;
    z-index: 2;
    max-width: 620px;
  }

  .hero-top-badges {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 16px;
  }

  .gta-logo-badge {
    display: flex;
    align-items: center;
    gap: 6px;
    background: rgba(0, 0, 0, 0.5);
    padding: 4px 10px;
    border-radius: 6px;
    border: 1px solid rgba(255, 255, 255, 0.2);
  }

  .gta-vi-roman {
    font-size: 20px;
    font-weight: 900;
    color: #f43f5e;
    letter-spacing: -1px;
    text-shadow: 0 0 10px #f43f5e;
  }

  .gta-sub {
    display: flex;
    flex-direction: column;
    font-size: 8px;
    line-height: 1;
    font-weight: 800;
    text-transform: uppercase;
    color: #ffffff;
  }

  .sponsored-tag {
    font-size: 11px;
    font-weight: 600;
    color: #cbd5e1;
    background: rgba(0, 0, 0, 0.4);
    padding: 4px 8px;
    border-radius: 4px;
  }

  .hero-title {
    font-size: 32px;
    font-weight: 900;
    color: #ffffff;
    margin: 0 0 12px 0;
    letter-spacing: 0.5px;
    text-shadow: 0 2px 10px rgba(0, 0, 0, 0.6);
  }

  .hero-synopsis {
    font-size: 14px;
    line-height: 1.6;
    color: rgba(255, 255, 255, 0.85);
    margin: 0 0 20px 0;
  }

  .hero-buy-btn {
    background-color: #ffffff;
    color: #090a0d;
    font-size: 14px;
    font-weight: 700;
    border: none;
    border-radius: 8px;
    padding: 10px 24px;
    cursor: pointer;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
    transition:
      transform 0.15s ease,
      background-color 0.15s ease;
  }

  .hero-buy-btn:hover {
    background-color: #f1f5f9;
    transform: translateY(-1px);
  }

  /* CARDS GRID */
  .quests-cards-grid {
    display: grid;
    grid-template-columns: 1.5fr 1fr 1fr;
    gap: 20px;
  }

  @media (max-width: 1180px) {
    .quests-cards-grid {
      grid-template-columns: 1fr;
    }
  }

  .quest-card {
    background-color: #1a1726;
    border: 1px solid #2d2442;
    border-radius: 14px;
    padding: 24px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.25);
  }

  /* CARD 1: THEME MAKEOVER */
  .theme-makeover-card {
    flex-direction: row;
    gap: 20px;
    align-items: center;
  }

  .card-left-info {
    flex: 1;
    min-width: 0;
  }

  .card-title {
    font-size: 18px;
    font-weight: 700;
    color: #f3f4f6;
    margin: 0 0 10px 0;
  }

  .card-desc {
    font-size: 13px;
    color: #949ba4;
    line-height: 1.5;
    margin: 0 0 16px 0;
  }

  .perks-checklist {
    list-style: none;
    padding: 0;
    margin: 0 0 20px 0;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .perk-item {
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 13px;
    color: #e2e8f0;
  }

  .perk-icon {
    font-size: 15px;
    width: 20px;
    text-align: center;
  }

  .preview-theme-btn {
    background: #5865f2;
    color: #ffffff;
    font-size: 13px;
    font-weight: 600;
    border: none;
    padding: 10px 20px;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.2s ease;
  }

  .preview-theme-btn:hover {
    background: #4752c4;
    transform: translateY(-1px);
  }

  .preview-theme-btn.active-theme {
    background: #ec4899;
    box-shadow: 0 0 15px rgba(236, 72, 153, 0.6);
  }

  .card-art-preview {
    width: 140px;
    height: 140px;
    background: linear-gradient(135deg, #ec4899 0%, #8b5cf6 100%);
    border-radius: 12px;
    padding: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .mini-app-mockup {
    width: 100%;
    height: 100%;
    background: #0f0b18;
    border-radius: 8px;
    padding: 6px;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .mockup-header {
    display: flex;
    gap: 4px;
  }

  .mock-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
  }
  .mock-dot.d1 {
    background: #f43f5e;
  }
  .mock-dot.d2 {
    background: #facc15;
  }
  .mock-dot.d3 {
    background: #10b981;
  }

  .mockup-body {
    flex: 1;
    display: flex;
    gap: 6px;
  }

  .mock-sidebar {
    width: 24px;
    background: #1b122c;
    border-radius: 4px;
  }

  .mock-chat {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .mock-bubble {
    font-size: 8px;
    font-weight: 800;
    padding: 4px 6px;
    border-radius: 4px;
    color: #ffffff;
  }
  .mock-bubble.neon-pink {
    background: #ec4899;
  }
  .mock-bubble.neon-cyan {
    background: #06b6d4;
  }

  /* CARD 2: AVATAR DECORATION WITH OUR LOGO */
  .avatar-card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16px;
  }

  .badge-pill {
    font-size: 11px;
    font-weight: 700;
    padding: 3px 8px;
    border-radius: 4px;
  }

  .deco-pill {
    background: rgba(139, 92, 246, 0.2);
    color: #a78bfa;
    border: 1px solid rgba(139, 92, 246, 0.3);
  }

  .zip-pill {
    background: rgba(16, 185, 129, 0.2);
    color: #34d399;
    border: 1px solid rgba(16, 185, 129, 0.3);
  }

  .timer-pill {
    background: rgba(255, 255, 255, 0.08);
    color: #949ba4;
  }

  .avatar-emblem-container {
    display: flex;
    justify-content: center;
    align-items: center;
    padding: 16px 0;
  }

  .vice-city-outer-circle {
    position: relative;
    width: 124px;
    height: 124px;
    border-radius: 50%;
    background: radial-gradient(circle, #251838 0%, #120b1c 100%);
    border: 3px solid #ec4899;
    box-shadow:
      0 0 20px rgba(236, 72, 153, 0.5),
      inset 0 0 15px rgba(6, 182, 212, 0.3);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-direction: column;
  }

  .circular-text-top {
    position: absolute;
    top: 6px;
    font-size: 9px;
    font-weight: 900;
    color: #f43f5e;
    letter-spacing: 0.5px;
    text-transform: uppercase;
  }

  .circular-text-bottom {
    position: absolute;
    bottom: 6px;
    font-size: 8px;
    font-weight: 800;
    color: #06b6d4;
    letter-spacing: 1px;
  }

  .center-loqui-logo {
    display: flex;
    align-items: center;
    justify-content: center;
    filter: drop-shadow(0 0 8px #34d399);
  }

  .avatar-card-details {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .reward-title {
    font-size: 16px;
    font-weight: 700;
    color: #f3f4f6;
    margin: 0;
  }

  .sponsor-meta {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 12px;
    color: #949ba4;
  }

  .rockstar-check {
    color: #10b981;
    font-weight: 900;
  }

  .quest-progress-track {
    height: 6px;
    background: #252033;
    border-radius: 3px;
    overflow: hidden;
    margin: 6px 0 12px 0;
  }

  .quest-progress-bar {
    height: 100%;
    background: linear-gradient(90deg, #ec4899, #06b6d4);
    transition: width 0.3s ease;
  }

  .start-quest-btn {
    width: 100%;
    background: #5865f2;
    color: #ffffff;
    font-size: 13px;
    font-weight: 600;
    border: none;
    padding: 10px;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.2s ease;
  }

  .start-quest-btn:hover:not(:disabled) {
    background: #4752c4;
  }

  .start-quest-btn.in-progress {
    background: #374151;
    color: #9ca3af;
    cursor: not-allowed;
  }

  .quest-completed-badge {
    background: rgba(16, 185, 129, 0.15);
    border: 1px solid #10b981;
    color: #34d399;
    font-size: 12px;
    font-weight: 600;
    text-align: center;
    padding: 8px;
    border-radius: 6px;
  }

  /* CARD 3: BONUS ZIP */
  .zip-gem-hero-wrap {
    display: flex;
    justify-content: center;
    align-items: center;
    padding: 14px 0;
  }

  .quest-mini-desc {
    font-size: 12px;
    color: #949ba4;
    line-height: 1.4;
    margin: 0;
  }

  .zip-reward-payout {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #141120;
    padding: 6px 12px;
    border-radius: 6px;
    border: 1px solid #28213b;
    margin: 6px 0 10px 0;
  }

  .payout-label {
    font-size: 12px;
    color: #949ba4;
  }

  .payout-tag {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 13px;
    font-weight: 700;
    color: #34d399;
  }

  /* CLAIMED EMPTY STATE */
  .claimed-quests-empty {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: 80px 20px;
    color: #949ba4;
  }

  .claimed-icon {
    font-size: 48px;
    margin-bottom: 16px;
  }

  .claimed-quests-empty h3 {
    font-size: 20px;
    color: #f3f4f6;
    margin: 0 0 8px 0;
  }

  .claimed-quests-empty p {
    max-width: 440px;
    font-size: 14px;
    line-height: 1.5;
    margin: 0 0 20px 0;
  }

  .back-all-btn {
    background: #2b2d31;
    color: #ffffff;
    font-size: 13px;
    font-weight: 600;
    border: none;
    padding: 10px 20px;
    border-radius: 6px;
    cursor: pointer;
  }
</style>
