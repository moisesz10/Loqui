<script lang="ts">
  import { achievementService } from '../../services/achievement-service.svelte';
  import type { AchievementCategory } from '../../domain/models/achievement';
  import AchievementBadgeIcon from './AchievementBadgeIcon.svelte';

  let selectedCategory = $state<'all' | AchievementCategory>('all');

  let filteredAchievements = $derived(
    selectedCategory === 'all'
      ? achievementService.achievements
      : achievementService.achievements.filter((a) => a.category === selectedCategory),
  );

  function formatTime(minutes: number): string {
    const hours = Math.floor(minutes / 60);
    const mins = minutes % 60;
    if (hours === 0) return `${mins}m`;
    return `${hours}h ${mins}m`;
  }
</script>

<div class="achievements-panel-wrap">
  <header class="ach-summary-card border_component">
    <div class="summary-left">
      <div class="summary-badge-icon">
        <AchievementBadgeIcon badgeId="default" size={38} unlocked={true} />
      </div>
      <div class="summary-info">
        <span class="summary-kicker">CONQUISTAS</span>
        <h2 class="summary-title">Marcos de Comunicação & Presença</h2>
        <p class="summary-desc">
          Acompanhe sua evolução nas salas de voz, conversas e servidores do Loqui.
        </p>
      </div>
    </div>

    <div class="summary-stats-grid">
      <div class="stat-box border_component">
        <span class="stat-label">CONQUISTADAS</span>
        <div class="stat-value-row">
          <strong class="stat-num">{achievementService.totalUnlocked}</strong>
          <span class="stat-total">/ {achievementService.totalAchievements}</span>
        </div>
        <div class="mini-progress-track">
          <div
            class="mini-progress-fill"
            style="width: {achievementService.progressPercentage}%"
          ></div>
        </div>
      </div>

      <div class="stat-box border_component">
        <span class="stat-label">PROGRESSO GERAL</span>
        <div class="stat-value-row">
          <strong class="stat-num lime">{achievementService.progressPercentage}%</strong>
        </div>
        <span class="stat-sub">Sincronizado</span>
      </div>
    </div>
  </header>

  <nav class="ach-filter-bar">
    <button
      type="button"
      class="filter-tab-btn"
      class:active={selectedCategory === 'all'}
      onclick={() => (selectedCategory = 'all')}
    >
      Todas ({achievementService.totalAchievements})
    </button>

    <button
      type="button"
      class="filter-tab-btn"
      class:active={selectedCategory === 'social'}
      onclick={() => (selectedCategory = 'social')}
    >
      Social
    </button>

    <button
      type="button"
      class="filter-tab-btn"
      class:active={selectedCategory === 'voice'}
      onclick={() => (selectedCategory = 'voice')}
    >
      Voz & Tempo
    </button>

    <button
      type="button"
      class="filter-tab-btn"
      class:active={selectedCategory === 'messages'}
      onclick={() => (selectedCategory = 'messages')}
    >
      Mensagens
    </button>

    <button
      type="button"
      class="filter-tab-btn"
      class:active={selectedCategory === 'servers'}
      onclick={() => (selectedCategory = 'servers')}
    >
      Servidores
    </button>
  </nav>

  <div class="achievements-cards-grid">
    {#each filteredAchievements as ach (ach.id)}
      {@const progressPct = Math.min(100, Math.round((ach.currentValue / ach.targetValue) * 100))}
      <div class="achievement-card border_component" class:is-unlocked={ach.unlocked}>
        <div class="ach-icon-container" class:unlocked={ach.unlocked}>
          <AchievementBadgeIcon badgeId={ach.id} size={42} unlocked={ach.unlocked} />
        </div>

        <div class="card-center-col">
          <div class="card-title-row">
            <h3 class="ach-name">{ach.title}</h3>
            <span class="status-pill" class:unlocked={ach.unlocked}>
              {ach.unlocked ? 'Conquistada' : `${progressPct}%`}
            </span>
          </div>
          <p class="ach-description">{ach.description}</p>

          <div class="progress-section">
            <div class="progress-labels">
              <span>
                {ach.category === 'voice' ? formatTime(ach.currentValue) : ach.currentValue}
                /
                {ach.category === 'voice' ? formatTime(ach.targetValue) : ach.targetValue}
              </span>
            </div>
            <div class="progress-bar-track">
              <div
                class="progress-bar-fill"
                class:completed={ach.unlocked}
                style="width: {progressPct}%"
              ></div>
            </div>
          </div>
        </div>
      </div>
    {/each}
  </div>
</div>

<style>
  .achievements-panel-wrap {
    flex: 1;
    height: 100%;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: 22px;
    padding: 32px 36px;
    background: var(--bg-chat, #080023);
    color: var(--text-primary, #ededed);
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
      rgba(172, 145, 255, 0.28) 0%,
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

  .ach-summary-card {
    background: var(--bg-card, #0d0a21);
    border-radius: 18px;
    padding: 24px 28px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 24px;
    flex-wrap: wrap;
  }

  .summary-left {
    display: flex;
    align-items: center;
    gap: 18px;
    max-width: 520px;
  }

  .summary-badge-icon {
    width: 56px;
    height: 56px;
    background: rgba(104, 51, 255, 0.14);
    border: 1px solid rgba(104, 51, 255, 0.3);
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 26px;
    flex-shrink: 0;
  }

  .summary-kicker {
    font-family: 'Inconsolata', monospace;
    font-size: 0.72rem;
    font-weight: 700;
    color: #6833ff;
    letter-spacing: 0.08em;
  }

  .summary-title {
    font-size: 1.35rem;
    font-weight: 600;
    color: var(--text-primary, #ededed);
    margin: 2px 0 4px;
    letter-spacing: -0.02em;
  }

  .summary-desc {
    font-size: 0.86rem;
    color: var(--text-muted, #9999a7);
    margin: 0;
  }

  .summary-stats-grid {
    display: flex;
    align-items: stretch;
    gap: 14px;
  }

  .stat-box {
    background: var(--bg-chat, #080023);
    border-radius: 14px;
    padding: 14px 20px;
    min-width: 140px;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }

  .stat-label {
    font-family: 'Inconsolata', monospace;
    font-size: 0.7rem;
    color: var(--text-secondary, #babcd8);
    font-weight: 700;
    letter-spacing: 0.06em;
    margin-bottom: 4px;
  }

  .stat-value-row {
    display: flex;
    align-items: baseline;
    gap: 4px;
  }

  .stat-num {
    font-size: 1.5rem;
    font-weight: 600;
    color: var(--text-primary, #ededed);
  }

  .stat-num.lime {
    color: #6833ff;
  }

  .stat-total {
    font-size: 0.9rem;
    color: var(--text-muted, #9999a7);
  }

  .stat-sub {
    font-size: 0.76rem;
    color: var(--text-muted, #9999a7);
    margin-top: 2px;
  }

  .mini-progress-track {
    width: 100%;
    height: 4px;
    background: var(--bg-hover, rgba(237, 237, 237, 0.08));
    border-radius: 999px;
    margin-top: 8px;
    overflow: hidden;
  }

  .mini-progress-fill {
    height: 100%;
    background: linear-gradient(90deg, #8e6fff, #6833ff);
    border-radius: 999px;
  }

  .ach-filter-bar {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }

  .filter-tab-btn {
    background: var(--bg-hover, rgba(237, 237, 237, 0.05));
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.16));
    color: var(--text-secondary, #babcd8);
    padding: 8px 16px;
    border-radius: 999px;
    font-size: 0.84rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .filter-tab-btn:hover {
    color: var(--text-primary, #ededed);
    border-color: #6833ff;
  }

  .filter-tab-btn.active {
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    border-color: rgba(172, 145, 255, 0.45);
    color: #ffffff;
  }

  .achievements-cards-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
    gap: 14px;
  }

  .achievement-card {
    background: var(--bg-card, #0d0a21);
    border-radius: 16px;
    padding: 18px 20px;
    display: flex;
    gap: 16px;
    align-items: flex-start;
  }

  .ach-icon-container {
    width: 56px;
    height: 56px;
    background: var(--bg-chat, #080023);
    border: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.22));
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    transition: transform 0.18s ease, border-color 0.18s ease;
  }

  .ach-icon-container.unlocked {
    border-color: rgba(172, 145, 255, 0.45);
    background: rgba(142, 111, 255, 0.08);
  }

  .achievement-card:hover .ach-icon-container {
    transform: scale(1.06);
  }

  .card-center-col {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .card-title-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }

  .ach-name {
    font-size: 0.96rem;
    font-weight: 600;
    color: var(--text-primary, #ededed);
    margin: 0;
  }

  .status-pill {
    font-family: 'Inconsolata', monospace;
    font-size: 0.72rem;
    font-weight: 700;
    color: var(--text-secondary, #babcd8);
    background: var(--bg-hover, rgba(172, 145, 255, 0.1));
    padding: 2px 8px;
    border-radius: 999px;
  }

  .status-pill.unlocked {
    background: rgba(34, 197, 94, 0.15);
    color: #16a34a;
  }

  .ach-description {
    font-size: 0.82rem;
    color: var(--text-muted, #9999a7);
    margin: 0;
    line-height: 1.4;
  }

  .progress-section {
    margin-top: 4px;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .progress-labels {
    font-family: 'Inconsolata', monospace;
    font-size: 0.72rem;
    color: var(--text-muted, #9999a7);
  }

  .progress-bar-track {
    width: 100%;
    height: 5px;
    background: var(--bg-hover, rgba(237, 237, 237, 0.08));
    border-radius: 999px;
    overflow: hidden;
  }

  .progress-bar-fill {
    height: 100%;
    background: #8e6fff;
    border-radius: 999px;
  }

  .progress-bar-fill.completed {
    background: #22c55e;
  }
</style>
