<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import ZipGem from '../common/ZipGem.svelte';
  import LoquiLogo from '../common/LoquiLogo.svelte';
  import AchievementsPanel from '../achievements/AchievementsPanel.svelte';

  let activeTab = $state<'all' | 'claimed' | 'achievements'>('all');

  interface QuestItem {
    id: string;
    gameTitle: string;
    promotedBy: string;
    endsDate: string;
    questName: string;
    rewardText: string;
    rewardZip?: number;
    description: string;
    btnActionText: string;
    btnSecondaryText?: string;
    bgAccent: string;
    iconEmoji: string;
    isAccepted?: boolean;
    isClaimed?: boolean;
    hasVideo?: boolean;
  }

  let questsList = $state<QuestItem[]>([
    {
      id: 'q_delta',
      gameTitle: 'DELTA FORCE',
      promotedBy: 'Team Jade',
      endsDate: '11/19',
      questName: 'NEW SEASON AURORA QUEST',
      rewardText: 'Claim 700 Zip',
      rewardZip: 700,
      description: 'Play Delta Force for 15 minutes and win 700 Zip.',
      btnActionText: 'Accept Quest',
      btnSecondaryText: 'Play Now',
      bgAccent: '#0f172a',
      iconEmoji: '🪖',
    },
    {
      id: 'q_cod',
      gameTitle: 'CALL OF DUTY: WARZONE',
      promotedBy: 'Activision',
      endsDate: '11/20',
      questName: 'CALL OF DUTY: MODERN WARFARE 4 QUEST',
      rewardText: 'Claim a Weapons Blueprint',
      description:
        'Play Call of Duty: Modern Warfare 4 for 15 minutes and win a Weapons Blueprint.',
      btnActionText: 'Accept Quest',
      btnSecondaryText: 'Play Now',
      bgAccent: '#1c1917',
      iconEmoji: '🔫',
    },
    {
      id: 'q_audible',
      gameTitle: 'AUDIBLE EXOPLANET',
      promotedBy: 'Audible',
      endsDate: '11/21',
      questName: "AUDIBLE'S EXOPLANET QUEST",
      rewardText: 'Claim 700 Zip',
      rewardZip: 700,
      description: 'Send a transmission across time and collect 700 Zip!',
      btnActionText: 'Launch Quest',
      btnSecondaryText: 'Listen Now',
      bgAccent: '#3b1d11',
      iconEmoji: '🎧',
    },
    {
      id: 'q_winds',
      gameTitle: 'WHERE WINDS MEET',
      promotedBy: 'NETEASE',
      endsDate: '11/21',
      questName: 'ANNIVERSARY | CLAIM OVER $150 IN REWARDS',
      rewardText: 'Claim 200 Zip',
      rewardZip: 200,
      description: 'Watch the video to win 200 Zip!',
      btnActionText: 'Watch 30s+',
      btnSecondaryText: 'Play Now',
      bgAccent: '#271b12',
      iconEmoji: '🗡️',
      hasVideo: true,
    },
    {
      id: 'q_wild',
      gameTitle: 'WILD HORSE NINE',
      promotedBy: 'Searchlight Pictures',
      endsDate: '11/22',
      questName: 'WILD HORSE NINE QUEST',
      rewardText: 'Claim 700 Zip',
      rewardZip: 700,
      description: 'Find 9 hidden memoir tapes to earn 700 Zip.',
      btnActionText: 'Launch Quest',
      btnSecondaryText: 'Get Tickets',
      bgAccent: '#1e1b4b',
      iconEmoji: '🐎',
    },
    {
      id: 'q_magic',
      gameTitle: 'MAGIC: THE GATHERING',
      promotedBy: 'Wizards of The Coast',
      endsDate: '11/23',
      questName: 'MAGIC: THE GATHERING | STAR TREK QUEST',
      rewardText: 'Claim 200 Zip',
      rewardZip: 200,
      description: 'Watch the video to win 200 Zip!',
      btnActionText: 'Watch 30s+',
      btnSecondaryText: 'Join Server',
      bgAccent: '#082f49',
      iconEmoji: '🃏',
      hasVideo: true,
    },
    {
      id: 'q_endfield',
      gameTitle: 'ARKNIGHTS: ENDFIELD',
      promotedBy: 'GRYPHLINE',
      endsDate: '11/25',
      questName: 'NEW OPERATOR: ARGENT FLOW QUEST',
      rewardText: 'Claim 700 Zip',
      rewardZip: 700,
      description: 'Play Arknights: Endfield for 15 minutes and win 700 Zip.',
      btnActionText: 'Accept Quest',
      btnSecondaryText: 'Play Now',
      bgAccent: '#172554',
      iconEmoji: '🦊',
    },
    {
      id: 'q_roblox',
      gameTitle: 'ROBLOX ILLEGAL SOCCER',
      promotedBy: 'ROBLOX',
      endsDate: '11/25',
      questName: 'ILLEGAL SOCCER QUEST',
      rewardText: 'Claim 700 Zip',
      rewardZip: 700,
      description: 'Play Illegal Soccer on Roblox for 15 minutes with your Loqui client open.',
      btnActionText: 'Accept Quest',
      btnSecondaryText: 'Play Now',
      bgAccent: '#064e3b',
      iconEmoji: '⚽',
    },
    {
      id: 'q_dune',
      gameTitle: 'DUNE: PART THREE',
      promotedBy: 'Warner Bros. Pictures',
      endsDate: '11/27',
      questName: 'DUNE: PART THREE QUEST',
      rewardText: 'Claim 200 Zip',
      rewardZip: 200,
      description: 'Watch the video trailer to win 200 Zip!',
      btnActionText: 'Watch 30s+',
      btnSecondaryText: 'Join Server',
      bgAccent: '#451a03',
      iconEmoji: '🏜️',
      hasVideo: true,
    },
    {
      id: 'q_firefox',
      gameTitle: 'FIREFOX BROWSER',
      promotedBy: 'Mozilla',
      endsDate: '11/29',
      questName: 'FIREFOX BROWSER VIDEO QUEST',
      rewardText: 'Claim 200 Zip',
      rewardZip: 200,
      description: 'Watch the video to win 200 Zip!',
      btnActionText: 'Watch 30s+',
      btnSecondaryText: 'Download',
      bgAccent: '#701a75',
      iconEmoji: '🦊',
      hasVideo: true,
    },
    {
      id: 'q_badges2',
      gameTitle: 'LOQUI BADGES 2.0',
      promotedBy: 'Loqui',
      endsDate: '11/30',
      questName: 'BADGES 2.0 QUEST',
      rewardText: 'Claim 200 Zip',
      rewardZip: 200,
      description: 'Explore the new 3D Badges system to win 200 Zip!',
      btnActionText: 'Watch 30s+',
      btnSecondaryText: 'Learn More',
      bgAccent: '#064e3b',
      iconEmoji: '🎖️',
      hasVideo: true,
    },
    {
      id: 'q_hsr',
      gameTitle: 'HONKAI: STAR RAIL',
      promotedBy: 'COGNOSPHERE PTE. LTD.',
      endsDate: '12/1',
      questName: 'HONKAI: STAR RAIL QUEST',
      rewardText: 'Claim a V4.7 Quest Bundle',
      description: 'Play Honkai: Star Rail for 15 minutes and win a V4.7 Quest Bundle.',
      btnActionText: 'Accept Quest',
      btnSecondaryText: 'Play Now',
      bgAccent: '#311042',
      iconEmoji: '🚂',
    },
    {
      id: 'q_mh',
      gameTitle: 'MONSTER HUNTER OUTLANDERS',
      promotedBy: 'TiMi Studio Group',
      endsDate: '12/4',
      questName: 'MONSTER HUNTER OUTLANDERS QUEST',
      rewardText: 'Claim Monster Hunter Avatar Decoration',
      description: 'Watch the video to unlock A Monster Hunter Avatar Decoration.',
      btnActionText: 'Watch 30s+',
      btnSecondaryText: 'Play Now',
      bgAccent: '#2e1065',
      iconEmoji: '🐉',
      hasVideo: true,
    },
    {
      id: 'q_gta6',
      gameTitle: 'GRAND THEFT AUTO VI',
      promotedBy: 'Rockstar Games',
      endsDate: '12/7',
      questName: 'GTA VI: OUT NOW QUEST',
      rewardText: 'Claim the I ❤️ VICE CITY Avatar',
      description: 'Watch the official video to unlock the I ❤️ VICE CITY Avatar for 2 months.',
      btnActionText: 'Watch 29s',
      btnSecondaryText: 'Buy Now',
      bgAccent: '#831843',
      iconEmoji: '🌆',
      hasVideo: true,
    },
    {
      id: 'q_exter',
      gameTitle: 'EXTERMINAUTS',
      promotedBy: 'Level Infinite',
      endsDate: '12/16',
      questName: 'EXTERMINAUTS TRAILER QUEST',
      rewardText: 'Claim 200 Zip',
      rewardZip: 200,
      description: 'Watch the video to win 200 Zip!',
      btnActionText: 'Watch 30s+',
      btnSecondaryText: 'Wishlist Now',
      bgAccent: '#172554',
      iconEmoji: '🚀',
      hasVideo: true,
    },
  ]);

  function handleClaimQuest(q: QuestItem) {
    if (q.isClaimed) return;
    q.isAccepted = true;
    setTimeout(() => {
      q.isClaimed = true;
      if (q.rewardZip && appState.currentUser.zip !== undefined) {
        appState.updateProfile({ zip: (appState.currentUser.zip || 0) + q.rewardZip });
      }
      alert(`🎉 Quest Concluída!\nVocê recebeu ${q.rewardText}!`);
    }, 800);
  }
</script>

<div class="quests-container" role="main" aria-label="Loqui Quests e Desafios">
  <!-- BARRA SUPERIOR DE NAVEGAÇÃO DAS QUESTS (Capturas 1 a 3) -->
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
        <button
          class="tab-btn"
          class:active={activeTab === 'achievements'}
          onclick={() => (activeTab = 'achievements')}
        >
          🏆 Conquistas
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

  <!-- ÁREA DE SCROLL COM O BANNER DE VICE CITY E A GRADE COMPLETA DE QUESTS -->
  <div class="quests-scroll-area">
    {#if activeTab === 'achievements'}
      <AchievementsPanel />
    {:else if activeTab === 'all'}
      <!-- BANNER SUPERIOR: GIVE LOQUI A VICE CITY MAKEOVER (Captura 1) -->
      <section class="vice-city-top-banner">
        <div class="vc-banner-left">
          <div class="vc-icons-strip">
            <span class="vc-icon-mock">🌆</span>
            <LoquiLogo size={22} glow={true} />
            <span class="vc-icon-mock">🌴</span>
          </div>
          <span class="vc-banner-text">Give Loqui a Vice City Makeover</span>
        </div>

        <button
          class="vc-preview-theme-btn"
          class:active-theme={appState.isViceCityThemeActive}
          onclick={() => appState.toggleViceCityTheme()}
        >
          {appState.isViceCityThemeActive ? '✓ Revert Theme' : 'Preview Theme'}
        </button>
      </section>

      <!-- GRADE DE CARDS DE QUESTS (Conforme Capturas 1, 2 e 3) -->
      <div class="quests-main-grid">
        {#each questsList as q}
          <div class="quest-item-card" style="border-top: 3px solid {q.bgAccent};">
            <!-- Cabeçalho do Card com Capa/Arte -->
            <div
              class="card-hero-art"
              style="background: linear-gradient(135deg, {q.bgAccent} 0%, #0a0b0e 100%);"
            >
              <div class="card-hero-meta">
                <span class="card-game-title">{q.gameTitle}</span>
                <div class="card-promoted-row">
                  <span class="promoted-label">Promoted by</span>
                  <span class="sponsor-check">✓</span>
                  <span class="promoted-name">{q.promotedBy}</span>
                </div>
              </div>
              <span class="ends-badge">Ends {q.endsDate}</span>
              <span class="card-big-emoji">{q.iconEmoji}</span>
            </div>

            <!-- Corpo da Quest -->
            <div class="card-details-body">
              <div class="reward-claim-row">
                <div class="reward-gem-wrap">
                  <ZipGem size={26} glow={true} />
                </div>
                <div class="reward-texts">
                  <span class="quest-subtitle">{q.questName}</span>
                  <div class="claim-val-row">
                    <span class="claim-val">{q.rewardText}</span>
                    <span class="boost-multiplier">⚡ Unlock 1.2x</span>
                  </div>
                </div>
              </div>

              <p class="quest-instruction">{q.description}</p>
            </div>

            <!-- Botões de Ação do Card -->
            <div class="card-actions-row">
              {#if q.btnSecondaryText}
                <button
                  class="btn-secondary"
                  onclick={() => alert(`Iniciando ${q.btnSecondaryText} para ${q.gameTitle}`)}
                >
                  {q.btnSecondaryText}
                </button>
              {/if}
              <button
                class="btn-primary"
                class:claimed={q.isClaimed}
                disabled={q.isClaimed}
                onclick={() => handleClaimQuest(q)}
              >
                {q.isClaimed ? '✓ Claimed' : q.isAccepted ? 'Claiming...' : q.btnActionText}
              </button>
            </div>
          </div>
        {/each}
      </div>

      <!-- HERO BANNER GTA VI COMPLETO NO FINAL -->
      <section class="gta6-hero-banner">
        <div class="hero-bg-overlay"></div>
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
            <span class="sponsored-tag">Sponsored Event</span>
          </div>

          <h2 class="hero-title">GRAND THEFT AUTO VI</h2>
          <p class="hero-synopsis">
            Vice City, USA. Jason and Lucia have always known the deck is stacked against them.
            Entre na conspiração criminal de Leonida e desbloqueie o avatar temático exclusivo do
            Loqui.
          </p>
          <button class="hero-buy-btn" onclick={() => alert('Pré-venda oficial Rockstar Games')}>
            Buy Now
          </button>
        </div>
      </section>
    {:else}
      <!-- ABA CLAIMED QUESTS -->
      <div class="claimed-quests-empty">
        <div class="claimed-icon">🏆</div>
        <h3>Suas Quests Concluídas</h3>
        <p>
          Missões concluídas aparecem aqui após você resgatar suas recompensas em Zip e cosméticos
          exclusivos.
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
    color: #949ba4;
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
    color: #949ba4;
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

  /* SALDO ZIP */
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
  }

  /* SCROLL */
  .quests-scroll-area {
    flex: 1;
    overflow-y: auto;
    padding: 20px 24px;
    display: flex;
    flex-direction: column;
    gap: 20px;
  }

  /* BANNER ROXO VICE CITY MAKEOVER */
  .vice-city-top-banner {
    background: linear-gradient(90deg, #6b21a8 0%, #a21caf 50%, #db2777 100%);
    border-radius: 10px;
    padding: 10px 20px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    box-shadow: 0 4px 16px rgba(107, 33, 168, 0.3);
  }

  .vc-banner-left {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .vc-icons-strip {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .vc-icon-mock {
    font-size: 18px;
  }

  .vc-banner-text {
    font-size: 14px;
    font-weight: 700;
    color: #ffffff;
  }

  .vc-preview-theme-btn {
    background: #ffffff;
    color: #09090b;
    font-size: 12px;
    font-weight: 700;
    border: none;
    border-radius: 6px;
    padding: 6px 16px;
    cursor: pointer;
    transition: transform 0.15s ease;
  }

  .vc-preview-theme-btn:hover {
    transform: scale(1.03);
  }

  .vc-preview-theme-btn.active-theme {
    background: #fdf2f8;
    color: #db2777;
    box-shadow: 0 0 12px #ffffff;
  }

  /* GRADE PRINCIPAL DE CARDS DE QUESTS (Capturas 1 a 3) */
  .quests-main-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 18px;
  }

  @media (max-width: 1200px) {
    .quests-main-grid {
      grid-template-columns: repeat(2, 1fr);
    }
  }

  @media (max-width: 800px) {
    .quests-main-grid {
      grid-template-columns: 1fr;
    }
  }

  .quest-item-card {
    background: #181920;
    border: 1px solid #282a33;
    border-radius: 12px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.3);
    transition:
      transform 0.2s ease,
      border-color 0.2s ease;
  }

  .quest-item-card:hover {
    transform: translateY(-2px);
    border-color: #3f4454;
  }

  .card-hero-art {
    position: relative;
    height: 100px;
    padding: 12px 16px;
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
  }

  .card-hero-meta {
    display: flex;
    flex-direction: column;
    gap: 2px;
    z-index: 2;
  }

  .card-game-title {
    font-size: 14px;
    font-weight: 800;
    color: #ffffff;
    letter-spacing: 0.5px;
    text-shadow: 0 1px 4px rgba(0, 0, 0, 0.8);
  }

  .card-promoted-row {
    display: flex;
    align-items: center;
    gap: 4px;
    font-size: 11px;
    color: #cbd5e1;
  }

  .sponsor-check {
    color: #10b981;
    font-weight: 900;
  }

  .promoted-name {
    font-weight: 600;
  }

  .ends-badge {
    position: absolute;
    bottom: 8px;
    right: 12px;
    font-size: 10px;
    font-weight: 600;
    color: #949ba4;
    background: rgba(0, 0, 0, 0.6);
    padding: 2px 6px;
    border-radius: 4px;
  }

  .card-big-emoji {
    position: absolute;
    right: 16px;
    top: 10px;
    font-size: 38px;
    opacity: 0.5;
  }

  /* CORPO */
  .card-details-body {
    padding: 14px 16px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .reward-claim-row {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .reward-gem-wrap {
    flex-shrink: 0;
  }

  .reward-texts {
    display: flex;
    flex-direction: column;
    gap: 2px;
    min-width: 0;
  }

  .quest-subtitle {
    font-size: 10px;
    font-weight: 800;
    color: #818cf8;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .claim-val-row {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .claim-val {
    font-size: 13px;
    font-weight: 700;
    color: #f3f4f6;
  }

  .boost-multiplier {
    font-size: 10px;
    font-weight: 800;
    color: #c084fc;
    background: rgba(192, 132, 252, 0.15);
    padding: 1px 5px;
    border-radius: 4px;
  }

  .quest-instruction {
    font-size: 12px;
    color: #949ba4;
    line-height: 1.4;
    margin: 0;
  }

  /* BOTÕES DO CARD */
  .card-actions-row {
    padding: 0 16px 14px 16px;
    display: flex;
    gap: 8px;
  }

  .btn-secondary {
    flex: 1;
    background: #2b2d31;
    color: #f3f4f6;
    font-size: 12px;
    font-weight: 600;
    border: none;
    border-radius: 6px;
    padding: 8px 10px;
    cursor: pointer;
    transition: background 0.15s ease;
  }

  .btn-secondary:hover {
    background: #35373c;
  }

  .btn-primary {
    flex: 1;
    background: #5865f2;
    color: #ffffff;
    font-size: 12px;
    font-weight: 700;
    border: none;
    border-radius: 6px;
    padding: 8px 10px;
    cursor: pointer;
    transition: background 0.15s ease;
  }

  .btn-primary:hover:not(:disabled) {
    background: #4752c4;
  }

  .btn-primary.claimed {
    background: #064e3b;
    color: #34d399;
    cursor: default;
  }

  /* HERO BANNER GTA VI */
  .gta6-hero-banner {
    position: relative;
    border-radius: 14px;
    padding: 30px;
    background: linear-gradient(135deg, #18092e 0%, #4a044e 50%, #831843 100%);
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.4);
    border: 1px solid rgba(251, 113, 133, 0.3);
  }

  .hero-top-badges {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 12px;
  }

  .gta-logo-badge {
    display: flex;
    align-items: center;
    gap: 6px;
    background: rgba(0, 0, 0, 0.5);
    padding: 4px 8px;
    border-radius: 6px;
  }

  .gta-vi-roman {
    font-size: 18px;
    font-weight: 900;
    color: #f43f5e;
  }

  .gta-sub {
    display: flex;
    flex-direction: column;
    font-size: 7px;
    font-weight: 800;
    color: #ffffff;
    text-transform: uppercase;
  }

  .sponsored-tag {
    font-size: 11px;
    color: #cbd5e1;
    background: rgba(0, 0, 0, 0.4);
    padding: 3px 8px;
    border-radius: 4px;
  }

  .hero-title {
    font-size: 24px;
    font-weight: 900;
    color: #ffffff;
    margin: 0 0 8px 0;
  }

  .hero-synopsis {
    font-size: 13px;
    color: rgba(255, 255, 255, 0.85);
    line-height: 1.5;
    max-width: 580px;
    margin: 0 0 16px 0;
  }

  .hero-buy-btn {
    background: #ffffff;
    color: #09090b;
    font-size: 13px;
    font-weight: 700;
    border: none;
    border-radius: 6px;
    padding: 8px 20px;
    cursor: pointer;
  }

  /* CLAIMED EMPTY */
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
