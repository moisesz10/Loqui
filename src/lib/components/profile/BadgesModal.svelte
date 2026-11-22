<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import LoquiLogo from '../common/LoquiLogo.svelte';
  import ZipGem from '../common/ZipGem.svelte';

  interface BadgeInfo {
    id: string;
    icon: string;
    title: string;
    name: string;
    unlocked: boolean;
    subtitle: string;
    badgeRarity?: string;
    description?: string;
    infoBoxText?: string;
    actionButtonText?: string;
    actionType?: 'speed' | 'quests' | 'shop' | 'settings' | 'gift';
    progressText?: string;
    progressPercent?: number;
    milestones?: Array<{ name: string; req: string; achieved?: boolean; icon?: string }>;
  }

  const BADGES: Record<string, BadgeInfo> = {
    'game-time': {
      id: 'game-time',
      icon: '⚔️',
      title: 'Game Time',
      name: 'SEASONED',
      unlocked: true,
      subtitle: '500 hours of games played • Unlocked 9/6/26',
      badgeRarity: '▲ RARE',
      infoBoxText:
        'Turn on activity-based personalization to start counting progress toward this badge. Go to settings.',
      actionType: 'settings',
      milestones: [
        { name: 'Casual', req: '1 hour', achieved: true, icon: '🗡️' },
        { name: 'Recreational', req: '5 hours', achieved: true, icon: '🗡️' },
        { name: 'Dedicated', req: '20 hours', achieved: true, icon: '🗡️' },
        { name: 'Committed', req: '75 hours', achieved: true, icon: '🗡️' },
        { name: 'Serious', req: '150 hours', achieved: true, icon: '⚔️' },
        { name: 'Daunted', req: '300 hours', achieved: true, icon: '⚔️' },
        { name: 'Seasoned', req: '500 hours', achieved: true, icon: '⚔️' },
        { name: 'Immortal', req: '1,000 hours', achieved: false, icon: '⚔️' },
      ],
    },
    'game-variety': {
      id: 'game-variety',
      icon: '🎮',
      title: 'Game Variety',
      name: 'ENTHUSIAST',
      unlocked: true,
      subtitle: '10 games played • Unlocked 8/22/26',
      infoBoxText: 'Play more detectable PC games with Loqui open to level up this badge.',
      milestones: [
        { name: 'Sampler', req: '2 games', achieved: true, icon: '🎮' },
        { name: 'Dabbler', req: '5 games', achieved: true, icon: '🎮' },
        { name: 'Enthusiast', req: '10 games', achieved: true, icon: '🎮' },
        { name: 'Ranger', req: '15 games', achieved: false, icon: '🎮' },
        { name: 'Explorer', req: '20 games', achieved: false, icon: '🎮' },
        { name: 'Adventurer', req: '30 games', achieved: false, icon: '🎮' },
        { name: 'Voyager', req: '40 games', achieved: false, icon: '🎮' },
        { name: 'Maverick', req: '60 games', achieved: false, icon: '🎮' },
      ],
    },
    streaming: {
      id: 'streaming',
      icon: '🖥️',
      title: 'Streaming',
      name: 'BREAKOUT',
      unlocked: true,
      subtitle: '20 hours streamed to others • Unlocked 7/29/26',
      infoBoxText: 'Stream more hours to other users to level up this badge.',
      milestones: [
        { name: 'Newcomer', req: '1 hour', achieved: true, icon: '🖥️' },
        { name: 'Fledgling', req: '5 hours', achieved: true, icon: '🖥️' },
        { name: 'Breakout', req: '20 hours', achieved: true, icon: '🖥️' },
        { name: 'Standout', req: '75 hours', achieved: false, icon: '🖥️' },
        { name: 'Trendsetter', req: '150 hours', achieved: false, icon: '🖥️' },
        { name: 'Headliner', req: '300 hours', achieved: false, icon: '🖥️' },
        { name: 'Star', req: '500 hours', achieved: false, icon: '🖥️' },
        { name: 'Sensation', req: '1,000 hours', achieved: false, icon: '🖥️' },
      ],
    },
    'account-age': {
      id: 'account-age',
      icon: '🌱',
      title: 'Account Age',
      name: 'BUD',
      unlocked: true,
      subtitle: '4 years, 9 months • Unlocked 1/25/26',
      progressText: '2 more months',
      progressPercent: 75,
      infoBoxText: 'Keep an active Loqui account to level up this badge. Time will do the rest.',
      milestones: [
        { name: 'Seed', req: '1 year', achieved: true, icon: '🌱' },
        { name: 'Sprout', req: '2 years', achieved: true, icon: '🌱' },
        { name: 'Sapling', req: '3 years', achieved: true, icon: '🌱' },
        { name: 'Bud', req: '4 years', achieved: true, icon: '🌱' },
        { name: 'Blossom', req: '5 years', achieved: false, icon: '🌸' },
        { name: 'Redwood', req: '6 years', achieved: false, icon: '🌲' },
        { name: 'Sequoia', req: '7 years', achieved: false, icon: '🌲' },
        { name: 'Primordial', req: '10+ years', achieved: false, icon: '👑' },
      ],
    },
    'legacy-username': {
      id: 'legacy-username',
      icon: '＃',
      title: 'Legacy Badge',
      name: 'LEGACY USERNAME',
      unlocked: true,
      subtitle: 'черны#8599 • Very, very early',
      description: 'Unlocked with the release of the username system.',
    },
    quests: {
      id: 'quests',
      icon: '🎖️',
      title: 'Quests',
      name: 'QUESTS',
      unlocked: true,
      subtitle: '6 Quests completed • Unlocked',
      description: 'Unlocked by completing a Quest.',
      actionButtonText: 'Quests Home',
      actionType: 'quests',
    },
    speed: {
      id: 'speed',
      icon: '⚡',
      title: 'Loqui Speed',
      name: 'SPEED STARTER',
      unlocked: false,
      subtitle: 'Not unlocked yet',
      description: 'Subscribe to Loqui Speed to unlock this badge.',
      actionButtonText: 'Get Speed',
      actionType: 'speed',
      milestones: [
        { name: 'Starter', req: 'Now', icon: '⚡' },
        { name: 'Bronze', req: '1 month', icon: '⚡' },
        { name: 'Silver', req: '3 months', icon: '⚡' },
        { name: 'Gold', req: '6 months', icon: '⚡' },
        { name: 'Platinum', req: '1 year', icon: '⚡' },
        { name: 'Diamond', req: '2 years', icon: '⚡' },
        { name: 'Emerald', req: '3 years', icon: '⚡' },
        { name: 'Ruby', req: '5 years', icon: '⚡' },
        { name: 'Opal', req: 'Special', icon: '⚡' },
      ],
    },
    'server-boosting': {
      id: 'server-boosting',
      icon: '💎',
      title: 'Server Boosting',
      name: 'SERVER BOOSTING',
      unlocked: false,
      subtitle: 'Not unlocked yet',
      description: 'Boost 1 server to unlock this badge.',
      actionButtonText: 'Boost a server',
      actionType: 'speed',
      milestones: [
        { name: '1 month', req: '1 mo', icon: '💎' },
        { name: '2 months', req: '2 mo', icon: '💎' },
        { name: '3 months', req: '3 mo', icon: '💎' },
        { name: '6 months', req: '6 mo', icon: '💎' },
        { name: '9 months', req: '9 mo', icon: '💎' },
        { name: '12 months', req: '12 mo', icon: '💎' },
        { name: '24+ months', req: '24+ mo', icon: '💎' },
      ],
    },
    'zip-apprentice': {
      id: 'zip-apprentice',
      icon: '💠',
      title: 'Zip Shop',
      name: 'ZIP APPRENTICE',
      unlocked: false,
      subtitle: 'Not unlocked yet',
      description: 'Go to Zip Shop and unlock this badge.',
      actionButtonText: 'Zip Shop',
      actionType: 'shop',
    },
    'orbs-apprentice': {
      id: 'zip-apprentice',
      icon: '💠',
      title: 'Zip Shop',
      name: 'ZIP APPRENTICE',
      unlocked: false,
      subtitle: 'Not unlocked yet',
      description: 'Go to Zip Shop and unlock this badge.',
      actionButtonText: 'Zip Shop',
      actionType: 'shop',
    },
    gifting: {
      id: 'gifting',
      icon: '🎁',
      title: 'Gifting Badge',
      name: 'GIFTING',
      unlocked: false,
      subtitle: 'Not unlocked yet',
      description: 'Send 1 gift to unlock this badge.',
      actionButtonText: 'Send Gift',
      actionType: 'gift',
      milestones: [
        { name: 'Patron', req: '1 gift', icon: '🎁' },
        { name: 'Champion', req: '2 gifts', icon: '🎁' },
        { name: 'Luminary', req: '3 gifts', icon: '🎁' },
        { name: 'Icon', req: '6 gifts', icon: '🎁' },
        { name: 'Hero', req: '10 gifts', icon: '🎁' },
        { name: 'Legend', req: '20+ gifts', icon: '🎁' },
      ],
    },
  };

  let activeBadge = $derived(BADGES[appState.selectedBadgeId] || BADGES['game-time']);

  function handleAction(type?: string) {
    appState.closeBadgesModal();
    if (type === 'speed' || type === 'gift') {
      appState.selectHome('speed');
    } else if (type === 'quests') {
      appState.selectHome('quests');
    } else if (type === 'shop') {
      appState.selectHome('friends');
    } else if (type === 'settings') {
      appState.openSettings('activity-privacy');
    }
  }
</script>

<svelte:window onkeydown={(e) => e.key === 'Escape' && appState.closeBadgesModal()} />

{#if appState.isBadgesModalOpen}
  <div class="badges-backdrop" onclick={() => appState.closeBadgesModal()} role="presentation">
    <!-- svelte-ignore a11y_click_events_have_key_events -->
    <div
      class="badges-modal-card"
      onclick={(e) => e.stopPropagation()}
      role="dialog"
      tabindex="-1"
      aria-modal="true"
      aria-label="Modal de Badges e Conquistas"
    >
      <button
        class="close-badges-btn"
        onclick={() => appState.closeBadgesModal()}
        aria-label="Fechar modal"
      >
        ✕
      </button>

      <div class="badges-layout-columns">
        <!-- COLUNA ESQUERDA: LISTA DE BADGES -->
        <div class="col-badges-list">
          <div class="badges-header-text">
            <h2 class="b-main-title">Your badges</h2>
            <p class="b-sub-text">Browse your badges and discover new ones you can unlock.</p>
          </div>

          <!-- Grade de Badges Desbloqueadas -->
          <div class="unlocked-badges-grid">
            {#each ['game-time', 'game-variety', 'streaming', 'account-age', 'legacy-username', 'quests'] as bId}
              <button
                class="badge-grid-btn"
                class:selected={appState.selectedBadgeId === bId}
                onclick={() => (appState.selectedBadgeId = bId)}
                title={BADGES[bId]?.title}
              >
                <span class="grid-badge-icon">{BADGES[bId]?.icon}</span>
              </button>
            {/each}
          </div>

          <!-- Seção: Available to unlock -->
          <div class="available-unlock-section">
            <span class="unlock-title">Available to unlock</span>
            <div class="available-badges-grid">
              {#each ['speed', 'server-boosting', 'zip-apprentice', 'gifting'] as bId}
                <button
                  class="badge-grid-btn locked-btn"
                  class:selected={appState.selectedBadgeId === bId}
                  onclick={() => (appState.selectedBadgeId = bId)}
                  title={BADGES[bId]?.title}
                >
                  {#if bId === 'speed'}
                    <div class="grid-speed-icon-wrap">
                      <LoquiLogo size={18} glow={false} />
                    </div>
                  {:else if bId === 'zip-apprentice'}
                    <ZipGem size={20} glow={false} />
                  {:else}
                    <span class="grid-badge-icon">{BADGES[bId]?.icon}</span>
                  {/if}
                </button>
              {/each}
            </div>
          </div>

          <button
            class="customize-badges-btn"
            onclick={() => alert('Personalização da ordem de exibição das badges no perfil!')}
          >
            Customize Your Badges
          </button>
        </div>

        <!-- COLUNA DIREITA: DETALHE DO BADGE SELECIONADO -->
        <div class="col-badge-detail">
          <!-- Ícone 3D Grande Centralizado -->
          <div class="detail-hero-icon-wrap">
            {#if activeBadge.id === 'speed'}
              <div class="loqui-speed-3d-disc">
                <div class="disc-outer-ring">
                  <div class="disc-inner-glow">
                    <LoquiLogo size={58} glow={true} />
                  </div>
                </div>
              </div>
            {:else if activeBadge.id === 'zip-apprentice'}
              <div class="zip-gem-hero-icon">
                <ZipGem size={68} glow={true} />
              </div>
            {:else}
              <span class="detail-big-icon">{activeBadge.icon}</span>
            {/if}
          </div>

          <div class="detail-titles-block">
            <span class="detail-category">{activeBadge.title}</span>
            <h3 class="detail-badge-name">{activeBadge.name}</h3>
            <div class="detail-meta-row">
              <span class="detail-subtitle">{activeBadge.subtitle}</span>
              {#if activeBadge.badgeRarity}
                <span class="rarity-badge">{activeBadge.badgeRarity}</span>
              {/if}
            </div>
          </div>

          <!-- Barra de Progresso (ex.: Account Age) -->
          {#if activeBadge.progressText}
            <div class="progress-container">
              <div class="progress-label-row">
                <span class="prog-text">Your progress</span>
                <span class="prog-remaining">{activeBadge.progressText}</span>
              </div>
              <div class="progress-bar-track">
                <div
                  class="progress-bar-fill"
                  style="width: {activeBadge.progressPercent || 50}%;"
                ></div>
              </div>
            </div>
          {/if}

          <!-- Info Box / Callout Box -->
          {#if activeBadge.infoBoxText}
            <div class="detail-info-callout">
              <span class="info-icon">ℹ️</span>
              <p class="info-text">{activeBadge.infoBoxText}</p>
            </div>
          {/if}

          <!-- Descrição simples com Botão -->
          {#if activeBadge.description}
            <div class="detail-desc-box">
              <p class="desc-text">{activeBadge.description}</p>
              {#if activeBadge.actionButtonText}
                <button
                  class="detail-action-btn"
                  onclick={() => handleAction(activeBadge.actionType)}
                >
                  {activeBadge.actionButtonText}
                </button>
              {/if}
            </div>
          {/if}

          <!-- Grid de Níveis / Milestones -->
          {#if activeBadge.milestones && activeBadge.milestones.length > 0}
            <div class="milestones-section">
              <span class="milestones-header-title">
                Play more hours of detectable PC games with Loqui open to level up this badge.
              </span>
              <div class="milestones-grid">
                {#each activeBadge.milestones as ms}
                  <div class="milestone-item" class:achieved={ms.achieved}>
                    {#if activeBadge.id === 'speed'}
                      <div class="ms-speed-tier-disc {ms.name.toLowerCase()}">
                        <LoquiLogo size={20} />
                      </div>
                    {:else if activeBadge.id === 'zip-apprentice'}
                      <div class="ms-zip-icon">
                        <ZipGem size={22} />
                      </div>
                    {:else}
                      <span class="ms-icon">{ms.icon || activeBadge.icon}</span>
                    {/if}
                    <span class="ms-name">{ms.name}</span>
                    <span class="ms-req">{ms.req}</span>
                  </div>
                {/each}
              </div>
            </div>
          {/if}
        </div>
      </div>
    </div>
  </div>
{/if}

<style>
  .badges-backdrop {
    position: fixed;
    inset: 0;
    z-index: 10000;
    background: rgba(0, 0, 0, 0.75);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px;
    backdrop-filter: blur(4px);
  }

  .badges-modal-card {
    width: 100%;
    max-width: 820px;
    background: #2b2d31;
    border-radius: 12px;
    border: 1px solid rgba(255, 255, 255, 0.08);
    position: relative;
    box-shadow: 0 16px 48px rgba(0, 0, 0, 0.8);
    overflow: hidden;
  }

  .close-badges-btn {
    position: absolute;
    top: 16px;
    right: 16px;
    background: transparent;
    border: none;
    color: #949ba4;
    font-size: 18px;
    cursor: pointer;
    z-index: 10;
    transition: color 0.15s ease;
  }

  .close-badges-btn:hover {
    color: white;
  }

  .badges-layout-columns {
    display: grid;
    grid-template-columns: 280px 1fr;
    min-height: 520px;
  }

  @media (max-width: 720px) {
    .badges-layout-columns {
      grid-template-columns: 1fr;
    }
  }

  /* Coluna Esquerda */
  .col-badges-list {
    background: #1e1f22;
    padding: 24px 20px;
    display: flex;
    flex-direction: column;
    border-right: 1px solid rgba(255, 255, 255, 0.06);
  }

  .badges-header-text {
    margin-bottom: 20px;
  }

  .b-main-title {
    font-size: 18px;
    font-weight: 800;
    color: #f2f3f5;
    margin: 0 0 6px 0;
  }

  .b-sub-text {
    font-size: 12px;
    color: #949ba4;
    margin: 0;
    line-height: 1.4;
  }

  .unlocked-badges-grid,
  .available-badges-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
  }

  .badge-grid-btn {
    width: 52px;
    height: 52px;
    border-radius: 8px;
    background: #2b2d31;
    border: 2px solid transparent;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .badge-grid-btn:hover {
    background: #35373c;
    transform: translateY(-2px);
  }

  .badge-grid-btn.selected {
    border-color: #5865f2;
    background: rgba(88, 101, 242, 0.15);
  }

  .grid-badge-icon {
    font-size: 24px;
  }

  .available-unlock-section {
    margin-top: 24px;
    margin-bottom: auto;
  }

  .unlock-title {
    font-size: 11px;
    font-weight: 800;
    color: #b5bac1;
    text-transform: uppercase;
    display: block;
    margin-bottom: 10px;
    letter-spacing: 0.04em;
  }

  .locked-btn {
    opacity: 0.8;
  }

  .customize-badges-btn {
    margin-top: 24px;
    background: #2b2d31;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 6px;
    padding: 10px 14px;
    color: #f2f3f5;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    transition: background 0.15s ease;
  }

  .customize-badges-btn:hover {
    background: #35373c;
  }

  /* Coluna Direita (Detalhe) */
  .col-badge-detail {
    padding: 36px 32px;
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    overflow-y: auto;
  }

  .detail-hero-icon-wrap {
    margin-bottom: 16px;
  }

  .detail-big-icon {
    font-size: 64px;
    filter: drop-shadow(0 6px 16px rgba(0, 0, 0, 0.5));
  }

  .detail-titles-block {
    display: flex;
    flex-direction: column;
    align-items: center;
    margin-bottom: 20px;
  }

  .detail-category {
    font-size: 12px;
    font-weight: 800;
    color: #949ba4;
    text-transform: uppercase;
    letter-spacing: 0.06em;
  }

  .detail-badge-name {
    font-size: 26px;
    font-weight: 900;
    color: #ffffff;
    margin: 4px 0 6px 0;
  }

  .detail-meta-row {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .detail-subtitle {
    font-size: 12px;
    color: #949ba4;
  }

  .rarity-badge {
    background: rgba(88, 101, 242, 0.2);
    color: #5865f2;
    font-size: 10px;
    font-weight: 800;
    padding: 2px 6px;
    border-radius: 4px;
  }

  /* Progress bar */
  .progress-container {
    width: 100%;
    max-width: 420px;
    margin-bottom: 20px;
  }

  .progress-label-row {
    display: flex;
    justify-content: space-between;
    font-size: 11px;
    color: #949ba4;
    margin-bottom: 6px;
  }

  .progress-bar-track {
    width: 100%;
    height: 6px;
    background: #1e1f22;
    border-radius: 3px;
    overflow: hidden;
  }

  .progress-bar-fill {
    height: 100%;
    background: #5865f2;
    border-radius: 3px;
  }

  /* Info Callout */
  .detail-info-callout {
    width: 100%;
    max-width: 440px;
    display: flex;
    align-items: flex-start;
    gap: 10px;
    background: #1e1f22;
    border-radius: 8px;
    padding: 12px 14px;
    margin-bottom: 20px;
    text-align: left;
  }

  .info-icon {
    font-size: 16px;
    flex-shrink: 0;
  }

  .info-text {
    font-size: 12px;
    color: #dbdee1;
    margin: 0;
    line-height: 1.45;
  }

  .detail-desc-box {
    width: 100%;
    max-width: 440px;
    background: #1e1f22;
    border-radius: 8px;
    padding: 16px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 12px;
    margin-bottom: 20px;
  }

  .desc-text {
    font-size: 13px;
    color: #dbdee1;
    margin: 0;
  }

  .detail-action-btn {
    background: #5865f2;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 8px 20px;
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
    transition: background 0.15s ease;
  }

  .detail-action-btn:hover {
    background: #4752c4;
  }

  /* Milestones Grid */
  .milestones-section {
    width: 100%;
    max-width: 460px;
  }

  .milestones-header-title {
    font-size: 11px;
    color: #949ba4;
    display: block;
    margin-bottom: 12px;
  }

  .milestones-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 12px 8px;
  }

  .milestone-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;
    opacity: 0.45;
  }

  .milestone-item.achieved {
    opacity: 1;
  }

  .ms-icon {
    font-size: 22px;
  }

  .ms-name {
    font-size: 11px;
    font-weight: 700;
    color: #f2f3f5;
  }

  .ms-req {
    font-size: 10px;
    color: #949ba4;
  }

  /* Loqui Speed 3D Emblem Customizado */
  .grid-speed-icon-wrap {
    display: flex;
    align-items: center;
    justify-content: center;
    filter: drop-shadow(0 0 4px #8E6FFF);
  }

  .loqui-speed-3d-disc {
    width: 90px;
    height: 90px;
    border-radius: 50%;
    background: radial-gradient(circle at 35% 35%, #334155, #0d0a21);
    box-shadow:
      0 8px 24px rgba(0, 0, 0, 0.6),
      inset 0 2px 4px rgba(255, 255, 255, 0.2);
    border: 3px solid #38bdf8;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 0 auto;
    animation: float-disc 4s ease-in-out infinite;
  }

  @keyframes float-disc {
    0%,
    100% {
      transform: translateY(0);
    }
    50% {
      transform: translateY(-4px);
    }
  }

  .disc-outer-ring {
    width: 78px;
    height: 78px;
    border-radius: 50%;
    border: 2px dashed rgba(56, 189, 248, 0.5);
    display: flex;
    align-items: center;
    justify-content: center;
    background: radial-gradient(circle, #0d0a21 0%, #080023 100%);
  }

  .disc-inner-glow {
    display: flex;
    align-items: center;
    justify-content: center;
    filter: drop-shadow(0 0 10px rgba(142, 111, 255, 0.8));
  }

  .zip-gem-hero-icon {
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 0 auto;
    filter: drop-shadow(0 0 16px rgba(172, 145, 255, 0.7));
  }

  /* Milestones de Speed com Cores Metálicas da Captura 10 */
  .ms-speed-tier-disc {
    width: 32px;
    height: 32px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.4);
    border: 2px solid;
    transition: transform 0.15s ease;
  }

  .ms-speed-tier-disc:hover {
    transform: scale(1.15);
  }

  .ms-speed-tier-disc.starter {
    background: #1c1245;
    border-color: #9999a7;
    filter: drop-shadow(0 0 4px #9999a7);
  }

  .ms-speed-tier-disc.bronze {
    background: #451a03;
    border-color: #d97706;
    filter: drop-shadow(0 0 4px #b45309);
  }

  .ms-speed-tier-disc.silver {
    background: #1c1245;
    border-color: #e2e8f0;
    filter: drop-shadow(0 0 4px #cbd5e1);
  }

  .ms-speed-tier-disc.gold {
    background: #451a03;
    border-color: #f59e0b;
    filter: drop-shadow(0 0 5px #fbbf24);
  }

  .ms-speed-tier-disc.platinum {
    background: #082f49;
    border-color: #06b6d4;
    filter: drop-shadow(0 0 5px #22d3ee);
  }

  .ms-speed-tier-disc.diamond {
    background: #1e1b4b;
    border-color: #818cf8;
    filter: drop-shadow(0 0 6px #a78bfa);
  }

  .ms-speed-tier-disc.emerald {
    background: #15092b;
    border-color: #8E6FFF;
    filter: drop-shadow(0 0 6px #ac91ff);
  }

  .ms-speed-tier-disc.ruby {
    background: #450a0a;
    border-color: #ef4444;
    filter: drop-shadow(0 0 6px #f87171);
  }

  .ms-speed-tier-disc.opal {
    background: linear-gradient(135deg, #f472b6, #818cf8, #ac91ff, #fde047);
    border-color: #ffffff;
    filter: drop-shadow(0 0 8px rgba(244, 114, 182, 0.8));
  }

  .ms-zip-icon {
    display: flex;
    align-items: center;
    justify-content: center;
  }
</style>
