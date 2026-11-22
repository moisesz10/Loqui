<script lang="ts">
  import { achievementService } from '../../services/achievement-service.svelte';
  import ZipGem from '../common/ZipGem.svelte';
  import type { AchievementCategory } from '../../domain/models/achievement';

  let selectedCategory = $state<'all' | AchievementCategory>('all');

  let filteredAchievements = $derived(
    selectedCategory === 'all'
      ? achievementService.achievements
      : achievementService.achievements.filter((a) => a.category === selectedCategory)
  );

  function formatTime(minutes: number): string {
    const hours = Math.floor(minutes / 60);
    const mins = minutes % 60;
    if (hours === 0) return `${mins}m`;
    return `${hours}h ${mins}m`;
  }
</script>

<div class="achievements-panel-wrap">
  <!-- CABEÇALHO HERO COM RESUMO DE MARCOS -->
  <header class="ach-summary-card">
    <div class="summary-left">
      <div class="summary-badge-icon">
        <span class="icon-trophy">🏆</span>
      </div>
      <div class="summary-info">
        <span class="summary-kicker">// LOQUI GAMER ACHIEVEMENTS</span>
        <h2 class="summary-title">Conquistas & Marcos da Carreira</h2>
        <p class="summary-desc">
          Complete desafios no ecossistema do Loqui para subir de patente, liberar insígnias raras e resgatar Gemas Zip.
        </p>
      </div>
    </div>

    <div class="summary-stats-grid">
      <!-- Conquistas Desbloqueadas -->
      <div class="stat-box">
        <span class="stat-label">Desbloqueadas</span>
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

      <!-- Total Zip Ganho -->
      <div class="stat-box stat-highlight">
        <span class="stat-label">Zip Faturado</span>
        <div class="stat-value-row">
          <ZipGem size={16} glow={true} />
          <strong class="stat-num highlight">+{achievementService.totalZipEarned}</strong>
        </div>
        <span class="stat-sub">Depositado no Vault</span>
      </div>

      <!-- Quick Telemetry Stats -->
      <div class="stat-box">
        <span class="stat-label">Suas Estatísticas</span>
        <div class="quick-stats-pills">
          <span class="q-pill" title="Amigos na lista">👥 {achievementService.stats.friendsCount} Amigos</span>
          <span class="q-pill" title="Jogos adicionados">🎮 {achievementService.stats.gamesCount} Jogos</span>
          <span class="q-pill" title="Tempo em voz">🎙️ {formatTime(achievementService.stats.voiceMinutes)} Voz</span>
          <span class="q-pill" title="Mensagens enviadas">💬 {achievementService.stats.messagesSent} Msgs</span>
        </div>
      </div>
    </div>
  </header>

  <!-- BARRA DE FILTROS POR CATEGORIA -->
  <nav class="ach-filter-bar">
    <button
      type="button"
      class="filter-tab-btn"
      class:active={selectedCategory === 'all'}
      onclick={() => (selectedCategory = 'all')}
    >
      <span>Todas ({achievementService.totalAchievements})</span>
    </button>

    <button
      type="button"
      class="filter-tab-btn"
      class:active={selectedCategory === 'social'}
      onclick={() => (selectedCategory = 'social')}
    >
      <span>👥 Social</span>
    </button>

    <button
      type="button"
      class="filter-tab-btn"
      class:active={selectedCategory === 'games'}
      onclick={() => (selectedCategory = 'games')}
    >
      <span>🎮 Jogos</span>
    </button>

    <button
      type="button"
      class="filter-tab-btn"
      class:active={selectedCategory === 'voice'}
      onclick={() => (selectedCategory = 'voice')}
    >
      <span>🎙️ Voz & Tempo</span>
    </button>

    <button
      type="button"
      class="filter-tab-btn"
      class:active={selectedCategory === 'messages'}
      onclick={() => (selectedCategory = 'messages')}
    >
      <span>💬 Mensagens</span>
    </button>

    <button
      type="button"
      class="filter-tab-btn"
      class:active={selectedCategory === 'servers'}
      onclick={() => (selectedCategory = 'servers')}
    >
      <span>🌐 Servidores</span>
    </button>

    <!-- Botão de Demonstração / Teste Rápido -->
    <button
      type="button"
      class="demo-unlock-btn"
      onclick={() => achievementService.trackMessageSent()}
      title="Testar o rastreador: simula envio de mensagem"
    >
      <span>+1 Msg Teste</span>
    </button>
  </nav>

  <!-- GRID DE CARDS DE CONQUISTAS -->
  <div class="achievements-cards-grid">
    {#each filteredAchievements as ach (ach.id)}
      {@const progressPct = Math.min(100, Math.round((ach.currentValue / ach.targetValue) * 100))}
      <div
        class="achievement-card"
        class:is-unlocked={ach.unlocked}
        class:tier-emerald-glow={ach.tier === 'emerald'}
      >
        <div class="card-left-col">
          <div class="ach-icon-container">
            <span class="ach-emoji">{ach.icon}</span>
            {#if ach.unlocked}
              <div class="unlocked-check-badge">✓</div>
            {/if}
          </div>
          <span class="card-tier-tag tier-{ach.tier}">
            {ach.tier.toUpperCase()}
          </span>
        </div>

        <div class="card-center-col">
          <div class="card-title-row">
            <h3 class="ach-name">{ach.title}</h3>
            {#if ach.unlocked}
              <span class="unlocked-pill">DESBLOQUEADA</span>
            {/if}
          </div>
          <p class="ach-description">{ach.description}</p>

          <!-- Barra de Progresso do Marco -->
          <div class="progress-section">
            <div class="progress-labels">
              <span class="progress-status-text">
                {ach.category === 'voice' ? formatTime(ach.currentValue) : ach.currentValue}
                /
                {ach.category === 'voice' ? formatTime(ach.targetValue) : ach.targetValue}
              </span>
              <span class="progress-percent-val">{progressPct}%</span>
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

        <div class="card-right-col">
          <div class="reward-box">
            <ZipGem size={16} glow={ach.unlocked} />
            <div class="reward-details">
              <span class="reward-amount">+{ach.rewardZip}</span>
              <span class="reward-coin-name">Zip</span>
            </div>
          </div>

          {#if ach.unlocked}
            <span class="claimed-indicator">Conquistado</span>
          {:else}
            <span class="in-progress-indicator">Em Progresso</span>
          {/if}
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
    gap: 20px;
    padding: 28px 32px;
    background: #080023;
    color: #ededed;
    font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
  }

  /* Summary Hero Card */
  .ach-summary-card {
    background: linear-gradient(135deg, rgba(11, 13, 19, 0.95), rgba(17, 20, 28, 0.9));
    border: 1px solid rgba(142, 111, 255, 0.2);
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.5), inset 0 0 30px rgba(142, 111, 255, 0.03);
    border-radius: 14px;
    padding: 24px;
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
    width: 64px;
    height: 64px;
    background: rgba(142, 111, 255, 0.1);
    border: 1px solid rgba(142, 111, 255, 0.4);
    border-radius: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 32px;
    box-shadow: 0 0 24px rgba(142, 111, 255, 0.3);
    flex-shrink: 0;
  }

  .summary-kicker {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 700;
    color: #8E6FFF;
    letter-spacing: 0.08em;
  }

  .summary-title {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 22px;
    font-weight: 800;
    color: #ffffff;
    margin: 4px 0 6px 0;
    letter-spacing: -0.01em;
  }

  .summary-desc {
    font-size: 13px;
    color: #babcd8;
    margin: 0;
    line-height: 1.45;
  }

  .summary-stats-grid {
    display: flex;
    align-items: stretch;
    gap: 16px;
    flex-wrap: wrap;
  }

  .stat-box {
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 10px;
    padding: 12px 18px;
    min-width: 140px;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }

  .stat-highlight {
    background: rgba(142, 111, 255, 0.06);
    border-color: rgba(142, 111, 255, 0.25);
  }

  .stat-label {
    font-size: 11px;
    color: #babcd8;
    text-transform: uppercase;
    font-weight: 600;
    letter-spacing: 0.04em;
    margin-bottom: 4px;
  }

  .stat-value-row {
    display: flex;
    align-items: baseline;
    gap: 6px;
  }

  .stat-num {
    font-family: 'JetBrains Mono', monospace;
    font-size: 22px;
    font-weight: 800;
    color: #ffffff;
  }

  .stat-num.highlight {
    color: #8E6FFF;
    text-shadow: 0 0 12px rgba(142, 111, 255, 0.4);
  }

  .stat-total {
    font-size: 14px;
    color: #9999a7;
    font-weight: 600;
  }

  .stat-sub {
    font-size: 11px;
    color: #8E6FFF;
    margin-top: 4px;
  }

  .mini-progress-track {
    width: 100%;
    height: 4px;
    background: rgba(255, 255, 255, 0.1);
    border-radius: 999px;
    margin-top: 8px;
    overflow: hidden;
  }

  .mini-progress-fill {
    height: 100%;
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    border-radius: 999px;
    transition: width 0.3s ease;
  }

  .quick-stats-pills {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 4px;
    margin-top: 2px;
  }

  .q-pill {
    font-size: 10px;
    background: rgba(255, 255, 255, 0.05);
    padding: 2px 6px;
    border-radius: 4px;
    color: #cbd5e1;
    white-space: nowrap;
  }

  /* Nav Filters */
  .ach-filter-bar {
    display: flex;
    align-items: center;
    gap: 8px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
    padding-bottom: 12px;
    overflow-x: auto;
  }

  .filter-tab-btn {
    background: transparent;
    border: 1px solid transparent;
    color: #babcd8;
    padding: 8px 16px;
    border-radius: 8px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s ease;
    white-space: nowrap;
  }

  .filter-tab-btn:hover {
    color: #ffffff;
    background: rgba(255, 255, 255, 0.04);
  }

  .filter-tab-btn.active {
    background: rgba(142, 111, 255, 0.12);
    border-color: rgba(142, 111, 255, 0.3);
    color: #8E6FFF;
  }

  .demo-unlock-btn {
    margin-left: auto;
    background: rgba(255, 255, 255, 0.05);
    border: 1px dashed rgba(142, 111, 255, 0.4);
    color: #8E6FFF;
    padding: 6px 12px;
    border-radius: 6px;
    font-size: 11px;
    font-family: 'JetBrains Mono', monospace;
    cursor: pointer;
    transition: all 0.15s;
  }

  .demo-unlock-btn:hover {
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #080023;
    font-weight: 700;
  }

  /* Grid de Cards */
  .achievements-cards-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(360px, 1fr));
    gap: 16px;
  }

  .achievement-card {
    background: rgba(15, 18, 24, 0.85);
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 12px;
    padding: 16px;
    display: flex;
    gap: 16px;
    transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
    position: relative;
    overflow: hidden;
  }

  .achievement-card:hover {
    border-color: rgba(255, 255, 255, 0.15);
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
  }

  .achievement-card.is-unlocked {
    border-color: rgba(142, 111, 255, 0.3);
    background: linear-gradient(135deg, rgba(15, 22, 28, 0.9), rgba(12, 16, 22, 0.95));
  }

  .achievement-card.tier-emerald-glow.is-unlocked {
    box-shadow: 0 0 20px rgba(142, 111, 255, 0.15);
    border-color: rgba(142, 111, 255, 0.5);
  }

  .card-left-col {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
    flex-shrink: 0;
  }

  .ach-icon-container {
    width: 48px;
    height: 48px;
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    position: relative;
  }

  .is-unlocked .ach-icon-container {
    background: rgba(142, 111, 255, 0.12);
    border-color: rgba(142, 111, 255, 0.4);
    box-shadow: 0 0 16px rgba(142, 111, 255, 0.25);
  }

  .ach-emoji {
    font-size: 24px;
  }

  .unlocked-check-badge {
    position: absolute;
    bottom: -4px;
    right: -4px;
    width: 16px;
    height: 16px;
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #080023;
    font-size: 10px;
    font-weight: 900;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 0 6px #8E6FFF;
  }

  .card-tier-tag {
    font-family: 'JetBrains Mono', monospace;
    font-size: 8px;
    font-weight: 800;
    padding: 2px 6px;
    border-radius: 4px;
    letter-spacing: 0.05em;
  }

  .tier-bronze {
    background: rgba(217, 119, 6, 0.15);
    color: #f59e0b;
    border: 1px solid rgba(217, 119, 6, 0.3);
  }

  .tier-silver {
    background: rgba(148, 163, 184, 0.15);
    color: #cbd5e1;
    border: 1px solid rgba(148, 163, 184, 0.3);
  }

  .tier-gold {
    background: rgba(234, 179, 8, 0.18);
    color: #fde047;
    border: 1px solid rgba(234, 179, 8, 0.4);
  }

  .tier-emerald {
    background: rgba(142, 111, 255, 0.18);
    color: #8E6FFF;
    border: 1px solid rgba(142, 111, 255, 0.4);
  }

  .card-center-col {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
  }

  .card-title-row {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .ach-name {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 14px;
    font-weight: 700;
    color: #ededed;
    margin: 0;
  }

  .unlocked-pill {
    font-family: 'JetBrains Mono', monospace;
    font-size: 9px;
    font-weight: 800;
    background: rgba(142, 111, 255, 0.15);
    color: #8E6FFF;
    padding: 1px 6px;
    border-radius: 4px;
  }

  .ach-description {
    font-size: 12px;
    color: #babcd8;
    margin: 4px 0 10px 0;
    line-height: 1.4;
  }

  .progress-section {
    margin-top: auto;
  }

  .progress-labels {
    display: flex;
    justify-content: space-between;
    font-family: 'JetBrains Mono', monospace;
    font-size: 10px;
    color: #babcd8;
    margin-bottom: 4px;
  }

  .progress-bar-track {
    width: 100%;
    height: 6px;
    background: rgba(255, 255, 255, 0.08);
    border-radius: 999px;
    overflow: hidden;
  }

  .progress-bar-fill {
    height: 100%;
    background: linear-gradient(90deg, #8E6FFF, #06b6d4);
    border-radius: 999px;
    transition: width 0.3s ease;
  }

  .progress-bar-fill.completed {
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    box-shadow: 0 0 10px #8E6FFF;
  }

  .card-right-col {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    justify-content: space-between;
    flex-shrink: 0;
  }

  .reward-box {
    display: flex;
    align-items: center;
    gap: 5px;
    background: rgba(142, 111, 255, 0.08);
    border: 1px solid rgba(142, 111, 255, 0.25);
    padding: 4px 8px;
    border-radius: 6px;
  }

  .reward-details {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
  }

  .reward-amount {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 800;
    color: #8E6FFF;
    line-height: 1;
  }

  .reward-coin-name {
    font-size: 9px;
    color: #cbd5e1;
  }

  .claimed-indicator {
    font-family: 'JetBrains Mono', monospace;
    font-size: 10px;
    color: #8E6FFF;
    font-weight: 700;
  }

  .in-progress-indicator {
    font-size: 10px;
    color: #9999a7;
  }
</style>
