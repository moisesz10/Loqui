<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import LoquiLogo from '../common/LoquiLogo.svelte';
  import ZipGem from '../common/ZipGem.svelte';
  import { APP_ICONS } from '../../domain/models/app-icons';

  let currentAppIcon = $derived(
    APP_ICONS.find((i) => i.id === appState.selectedAppIconId) || APP_ICONS[0]
  );
</script>

<header class="loqui-top-header" aria-label="Loqui Gaming HUD Topbar">
  <!-- CANTO ESQUERDO: ÍCONE LOQUI + BUSCA RÁPIDA (Exatamente como na Imagem 2) -->
  <div class="top-left-section">
    <!-- Botão de Marca Loqui (Ícone com fone verde) -->
    <button
      type="button"
      class="top-brand-icon-btn"
      class:active={appState.activeServerId === 'home'}
      onclick={() => appState.selectHome('quests')}
      title="Ir para o Início / Quests ({currentAppIcon.name})"
    >
      <div class="brand-squircle {currentAppIcon.extraClass || ''}" style={currentAppIcon.bgStyle}>
        <LoquiLogo
          size={24}
          color={currentAppIcon.logoColor || '#ffffff'}
          glow={currentAppIcon.glow ?? true}
        />
      </div>
    </button>

    <!-- Campo de Busca Global "Find or start a conversation" -->
    <div class="top-search-container">
      <button
        type="button"
        class="top-search-input-mock"
        onclick={() => alert('Busca global Loqui (Ctrl+K): Encontre amigos, servidores e canais')}
        title="Buscar ou iniciar conversa (Ctrl+K)"
      >
        <span class="search-text-placeholder">Find or start a conversation</span>
      </button>
    </div>
  </div>

  <!-- CENTRO: ABAS CONTEXTUAIS DA TELA ATIVA (Conforme Imagem 2) -->
  <div class="top-center-section">
    {#if appState.activeServerId === 'home' && appState.homeTab === 'quests'}
      <!-- ABAS DE QUESTS & CONQUISTAS (Idêntico à Imagem 2) -->
      <div class="quests-top-nav-cluster">
        <button
          type="button"
          class="top-gear-icon-btn"
          onclick={() => appState.openSettings('activity-privacy')}
          title="Configurações de Quests e Atividades"
          aria-label="Configurações de Quests"
        >
          <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="3" />
            <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z" />
          </svg>
        </button>

        <button
          type="button"
          class="top-pill-tab"
          class:active={appState.questsSubTab === 'all'}
          onclick={() => appState.setQuestsSubTab('all')}
        >
          All Quests
        </button>

        <button
          type="button"
          class="top-pill-tab"
          class:active={appState.questsSubTab === 'claimed'}
          onclick={() => appState.setQuestsSubTab('claimed')}
        >
          Claimed Quests
        </button>

        <button
          type="button"
          class="top-pill-tab"
          class:active={appState.questsSubTab === 'achievements'}
          onclick={() => appState.setQuestsSubTab('achievements')}
        >
          🏆 Conquistas
        </button>
      </div>
    {:else if appState.activeServerId === 'home' && appState.homeTab === 'friends'}
      <div class="context-simple-header">
        <span class="context-icon">👥</span>
        <span class="context-title">Friends</span>
      </div>
    {:else if appState.activeServerId === 'home' && appState.homeTab === 'speed'}
      <div class="context-simple-header speed-accent">
        <span class="context-icon">⚡</span>
        <span class="context-title">Loqui Speed Turbo Engine</span>
      </div>
    {:else if appState.activeServerId === 'home' && appState.homeTab === 'shop'}
      <div class="context-simple-header shop-accent">
        <span class="context-icon">🛍️</span>
        <span class="context-title">Shop & Vault</span>
      </div>
    {:else if appState.activeChannel}
      <div class="context-channel-header">
        <span class="chan-hash">{appState.activeChannel.type === 'voice' ? '🔊' : '#'}</span>
        <span class="chan-title">{appState.activeChannel.name}</span>
        {#if appState.activeChannel.topic}
          <span class="chan-sep"></span>
          <span class="chan-topic">{appState.activeChannel.topic}</span>
        {/if}
      </div>
    {/if}
  </div>

  <!-- CANTO DIREITO: TELEMETRIA GAMER + SALDO DO ZIP VAULT (Imagem 2) -->
  <div class="top-right-section">
    <!-- Monitor de Desempenho Ultra-Light -->
    <div class="top-perf-pill" title="Loqui Ultra-light Engine Performance">
      <span class="perf-glow-dot"></span>
      <span class="perf-text">34 MB • 12ms</span>
    </div>

    <!-- Pílula do Zip Vault (Exatamente como na Imagem 2) -->
    <button
      type="button"
      class="top-zip-pill"
      onclick={() => appState.setHomeTab('shop')}
      title="Seu saldo de Zip - Clique para acessar a Loja"
    >
      <ZipGem size={16} glow={true} />
      <span class="zip-amount">{appState.currentUser.zip ?? 0}</span>
      <span class="zip-tag">ZIP</span>
    </button>
  </div>
</header>

<style>
  .loqui-top-header {
    height: 50px;
    width: 100%;
    background-color: #07080b;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 16px;
    flex-shrink: 0;
    user-select: none;
    z-index: 100;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.5);
  }

  /* Seção Esquerda: Logo + Busca */
  .top-left-section {
    display: flex;
    align-items: center;
    gap: 12px;
    min-width: 320px;
  }

  .top-brand-icon-btn {
    background: transparent;
    border: none;
    padding: 0;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .brand-squircle {
    width: 38px;
    height: 38px;
    background: #00f59b;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 0 16px rgba(0, 245, 155, 0.45);
    transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
  }

  .top-brand-icon-btn:hover .brand-squircle {
    transform: scale(1.05);
    box-shadow: 0 0 22px rgba(0, 245, 155, 0.7);
  }

  .top-search-container {
    flex: 1;
    max-width: 260px;
  }

  .top-search-input-mock {
    width: 100%;
    height: 32px;
    background: #11141c;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 6px;
    padding: 0 12px;
    display: flex;
    align-items: center;
    color: #94a3b8;
    font-size: 13px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .top-search-input-mock:hover {
    border-color: rgba(0, 245, 155, 0.3);
    color: #e2e8f0;
    background: #161a24;
  }

  .search-text-placeholder {
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  /* Seção Centro: Abas Ativas */
  .top-center-section {
    display: flex;
    align-items: center;
    gap: 14px;
    flex: 1;
    padding: 0 16px;
  }

  .quests-top-nav-cluster {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .top-gear-icon-btn {
    background: transparent;
    border: none;
    color: #949ba4;
    cursor: pointer;
    padding: 6px;
    border-radius: 6px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.15s;
  }

  .top-gear-icon-btn:hover {
    color: #ffffff;
    background: rgba(255, 255, 255, 0.08);
  }

  .top-pill-tab {
    background: transparent;
    border: none;
    color: #949ba4;
    font-size: 13px;
    font-weight: 600;
    padding: 5px 12px;
    border-radius: 6px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .top-pill-tab:hover {
    color: #ffffff;
    background: rgba(255, 255, 255, 0.05);
  }

  .top-pill-tab.active {
    background: #2b2d31;
    color: #ffffff;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.3);
  }

  .context-simple-header {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 14px;
    font-weight: 700;
    color: #f1f5f9;
  }

  .context-simple-header.speed-accent {
    color: #8b5cf6;
  }

  .context-simple-header.shop-accent {
    color: #06b6d4;
  }

  .context-channel-header {
    display: flex;
    align-items: center;
    gap: 8px;
    min-width: 0;
  }

  .chan-hash {
    font-size: 18px;
    color: #00f59b;
    font-weight: 700;
  }

  .chan-title {
    font-size: 14px;
    font-weight: 700;
    color: #ffffff;
    white-space: nowrap;
  }

  .chan-sep {
    width: 1px;
    height: 14px;
    background: rgba(255, 255, 255, 0.12);
  }

  .chan-topic {
    font-size: 12px;
    color: #94a3b8;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  /* Seção Direita: Saldo Zip + Telemetria */
  .top-right-section {
    display: flex;
    align-items: center;
    gap: 12px;
    flex-shrink: 0;
  }

  .top-perf-pill {
    display: flex;
    align-items: center;
    gap: 6px;
    background: rgba(0, 245, 155, 0.06);
    border: 1px solid rgba(0, 245, 155, 0.2);
    padding: 3px 8px;
    border-radius: 6px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    color: #cbd5e1;
  }

  .perf-glow-dot {
    width: 6px;
    height: 6px;
    background-color: #00f59b;
    border-radius: 50%;
    box-shadow: 0 0 8px #00f59b;
  }

  /* Pílula do Zip (Exatamente como na Imagem 2) */
  .top-zip-pill {
    background: #11141c;
    border: 1px solid rgba(0, 245, 155, 0.4);
    box-shadow: 0 0 14px rgba(0, 245, 155, 0.15);
    border-radius: 20px;
    padding: 4px 12px;
    display: flex;
    align-items: center;
    gap: 6px;
    cursor: pointer;
    transition: all 0.2s ease;
  }

  .top-zip-pill:hover {
    border-color: #00f59b;
    box-shadow: 0 0 20px rgba(0, 245, 155, 0.35);
    transform: scale(1.02);
  }

  .zip-amount {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    font-weight: 800;
    color: #00f59b;
  }

  .zip-tag {
    font-family: 'JetBrains Mono', monospace;
    font-size: 10px;
    font-weight: 700;
    color: #94a3b8;
  }
</style>
