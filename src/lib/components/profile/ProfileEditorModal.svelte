<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import LoquiLogo from '../common/LoquiLogo.svelte';

  let activeTab = $state<'board' | 'activity' | 'wishlist'>('board');
  let editBio = $state(appState.currentUser.bio || 'Describe yourself in a haiku');
  let editNote = $state('');
  let editBannerColor = $state(appState.currentUser.bannerColor || '#111214');
  let editCustomStatus = $state(appState.currentUser.customStatus || 'Hit a high score in...');
  let editDisplayName = $state(appState.currentUser.displayName || 'Moisés');
  let isAccountLinked = $state(false);

  const availableGames = [
    'Counter-Strike 2',
    'Cyberpunk 2077',
    'Grand Theft Auto VI',
    'Valorant',
    'Minecraft',
  ];

  function addGame() {
    const current = appState.currentUser.gamesLiked || [];
    const nextGame = availableGames.find((g) => !current.includes(g));
    if (nextGame) {
      appState.updateProfile({ gamesLiked: [...current, nextGame] });
    }
  }

  function handleSave() {
    appState.updateProfile({
      bio: editBio,
      bannerColor: editBannerColor,
      customStatus: editCustomStatus,
      displayName: editDisplayName,
    });
    appState.closeProfileEditor();
  }
</script>

<svelte:window onkeydown={(e) => e.key === 'Escape' && appState.closeProfileEditor()} />

{#if appState.isProfileEditorOpen}
  <div class="editor-backdrop" onclick={() => appState.closeProfileEditor()} role="presentation">
    <!-- svelte-ignore a11y_click_events_have_key_events -->
    <div
      class="editor-modal-container"
      onclick={(e) => e.stopPropagation()}
      role="dialog"
      tabindex="-1"
      aria-modal="true"
      aria-label="Editor de Perfil"
    >
      <!-- Cabeçalho Superior -->
      <header class="editor-header">
        <div class="header-left">
          <button class="profile-select-dropdown">
            <span>Main Profile</span>
            <span class="dropdown-chevron">▾</span>
          </button>
        </div>
        <button
          class="close-modal-btn"
          onclick={() => appState.closeProfileEditor()}
          aria-label="Fechar editor"
        >
          ✕
        </button>
      </header>

      <!-- Corpo com 3 Colunas (Conforme Captura 2) -->
      <div class="editor-three-columns">
        <!-- COLUNA 1: CUSTOMIZAÇÕES & ESTILOS -->
        <div class="col-controls">
          <!-- Nameplate -->
          <div class="ctrl-group">
            <span class="ctrl-title">Nameplate</span>
            <div class="mock-slot-row">
              <div class="slot-badge-placeholder">
                <LoquiLogo size={20} />
                <span class="slot-dummy-bar"></span>
              </div>
              <button
                class="add-slot-btn"
                title="Adicionar Nameplate"
                onclick={() => appState.openBadgesModal()}
              >
                +
              </button>
            </div>
          </div>

          <!-- Avatar & Decoration -->
          <div class="ctrl-group">
            <span class="ctrl-title">Avatar & Decoration</span>
            <div class="avatar-decor-slots">
              <div class="avatar-preview-box">
                <img src={appState.currentUser.avatarUrl} alt="Avatar" class="mini-avatar-img" />
              </div>
              <button
                class="add-slot-btn decor-slot"
                title="Adicionar Decoração"
                onclick={() => appState.openBadgesModal()}
              >
                +
              </button>
            </div>
          </div>

          <!-- Banner Color -->
          <div class="ctrl-group">
            <span class="ctrl-title">Banner Color</span>
            <div class="banner-color-picker-row">
              <input type="color" class="native-color-input" bind:value={editBannerColor} />
              <div class="color-swatch-box" style="background-color: {editBannerColor};"></div>
            </div>
          </div>

          <!-- Profile Effect & Frame -->
          <div class="ctrl-group">
            <span class="ctrl-title">Profile Effect & Frame</span>
            <div class="effects-slots-row">
              <button
                class="add-slot-btn large-slot"
                title="Efeito de Perfil"
                onclick={() => appState.openBadgesModal('game-time')}
              >
                +
              </button>
              <button
                class="add-slot-btn large-slot"
                title="Moldura de Perfil"
                onclick={() => appState.openBadgesModal('early-supporter')}
              >
                +
              </button>
            </div>
          </div>

          <!-- Display Name Style (NEW) -->
          <div class="ctrl-group">
            <div class="style-title-row">
              <span class="ctrl-title">Display Name Style</span>
              <span class="new-pill">NEW</span>
            </div>
            <span class="ctrl-subtext">Try Grand Theft Auto's Font</span>
            <div class="font-preview-box gta-font-preview">
              <span class="gta-style-text">{editDisplayName}</span>
            </div>
          </div>

          <!-- Banner de Upgrade Speed -->
          <div class="speed-upgrade-box">
            <span class="speed-box-title">Level up your look, only with Speed</span>
            <button
              class="preview-speed-btn"
              onclick={() => {
                appState.closeProfileEditor();
                appState.setHomeTab('speed');
              }}
            >
              ⚡ Preview Speed
            </button>
          </div>
        </div>

        <!-- COLUNA 2: PREVIEW AO VIVO DO PERFIL -->
        <div class="col-profile-card">
          <div class="card-inner-box">
            <!-- Banner -->
            <div class="live-banner" style="background-color: {editBannerColor};"></div>

            <div class="live-card-body">
              <!-- Avatar e Thought Bubble -->
              <div class="live-avatar-thought-row">
                <div class="live-avatar-wrap">
                  <img src={appState.currentUser.avatarUrl} alt="Avatar" class="live-avatar-img" />
                  <div class="live-status-dot dnd">
                    <span class="dnd-dash"></span>
                  </div>
                </div>

                <div class="live-thought-pill">
                  <span class="thought-symbol">+</span>
                  <input
                    type="text"
                    class="live-thought-text-input"
                    bind:value={editCustomStatus}
                  />
                </div>
              </div>

              <!-- Nomes e Título -->
              <div class="live-names-block">
                <input type="text" class="live-name-input" bind:value={editDisplayName} />
                <div class="live-tag-row">
                  <span class="live-handle">{appState.currentUser.username} • Z</span>
                  <span class="live-cs-pill">✦ CS2 ▾</span>
                </div>
              </div>

              <!-- Faixa de Badges -->
              <div class="live-badges-strip">
                <span title="Game Time">⚔️</span>
                <span title="Game Variety">🎮</span>
                <span title="Streaming">🖥️</span>
                <span title="Account Age">🌱</span>
                <span title="Legacy Username">＃</span>
                <span title="Quests">🎖️</span>
              </div>

              <!-- Botões de Ação do Perfil -->
              <div class="live-action-buttons">
                <button class="profile-action-btn primary-msg-btn"> 💬 Message </button>
                <button class="profile-action-btn icon-only-btn" title="Adicionar Amigo">
                  🎮
                </button>
                <button class="profile-action-btn icon-only-btn" title="Mais opções"> ··· </button>
              </div>

              <!-- Bio -->
              <div class="live-section">
                <span class="live-section-title">Bio</span>
                <textarea class="live-bio-textarea" rows="2" bind:value={editBio}></textarea>
              </div>

              <!-- Member Since -->
              <div class="live-section">
                <span class="live-section-title">Member Since</span>
                <span class="live-section-val">Jan 25, 2022</span>
              </div>

              <!-- Connections -->
              <div class="live-section">
                <span class="live-section-title">Connections</span>
                <div class="live-conn-item">
                  <div class="conn-icon">🎮</div>
                  <div class="conn-meta">
                    <div class="conn-user-row">
                      <span class="conn-name">honey dick</span>
                      <span class="conn-ext">↗</span>
                    </div>
                    <span class="conn-sub">Member since Oct 17, 2021</span>
                    <div class="conn-badges-row">
                      <span class="item-chip">11 items</span>
                      <span class="item-chip">9 items</span>
                    </div>
                  </div>
                </div>
                <button
                  class="add-conn-inline-btn"
                  onclick={() => appState.setSettingsTab('connections')}
                >
                  + Add Connection
                </button>
              </div>

              <!-- Note -->
              <div class="live-section">
                <span class="live-section-title">Note (only visible to you)</span>
                <input
                  type="text"
                  class="live-note-input"
                  placeholder="Click to add a note"
                  bind:value={editNote}
                />
              </div>
            </div>
          </div>
        </div>

        <!-- COLUNA 3: WIDGETS & GAMING (Conforme Captura 2) -->
        <div class="col-widgets">
          <!-- Abas Superiores: Board | Activity | Wishlist -->
          <div class="widgets-tabs-header">
            <button
              class="w-tab-btn"
              class:active={activeTab === 'board'}
              onclick={() => (activeTab = 'board')}
            >
              Board
            </button>
            <button
              class="w-tab-btn"
              class:active={activeTab === 'activity'}
              onclick={() => (activeTab = 'activity')}
            >
              Activity
            </button>
            <button
              class="w-tab-btn"
              class:active={activeTab === 'wishlist'}
              onclick={() => (activeTab = 'wishlist')}
            >
              Wishlist
            </button>
          </div>

          <!-- Seção: Your Widgets -->
          <div class="widget-group">
            <div class="widget-group-header">
              <span class="wg-title">Your Widgets</span>
              <button class="add-widget-btn">+ Add Widget</button>
            </div>

            <!-- Card Widget: Arknights Endfield (Conforme Captura 2) -->
            <div class="game-widget-card">
              <div class="gw-banner-art">
                <div class="gw-title-badge">
                  <span>🦊 Arknights Endfield</span>
                </div>
                <div class="gw-art-overlay"></div>
              </div>

              <div class="gw-server-row">
                <span class="gw-server-text">Server: -</span>
              </div>

              <!-- Grid de Estatísticas do Jogo -->
              <div class="gw-stats-grid">
                <div class="gw-stat-item">
                  <span class="gw-stat-label">Authority Level</span>
                  <span class="gw-stat-val">-</span>
                </div>
                <div class="gw-stat-item">
                  <span class="gw-stat-label">Operators</span>
                  <span class="gw-stat-val">-</span>
                </div>
                <div class="gw-stat-item">
                  <span class="gw-stat-label">Path of Glory</span>
                  <span class="gw-stat-val">-</span>
                </div>
                <div class="gw-stat-item">
                  <span class="gw-stat-label">Awakening Day</span>
                  <span class="gw-stat-val">-</span>
                </div>
                <div class="gw-stat-item">
                  <span class="gw-stat-label">Valley IV Regional</span>
                  <span class="gw-stat-val">-</span>
                </div>
                <div class="gw-stat-item">
                  <span class="gw-stat-label">Wuling Regional</span>
                  <span class="gw-stat-val">-</span>
                </div>
              </div>

              <!-- Banner de Conexão -->
              <div class="gw-connect-banner">
                <div class="gw-conn-texts">
                  <span class="conn-banner-title">Link your account to get your stats</span>
                  <span class="conn-banner-sub">
                    This widget won't appear on your profile until you connect your account
                  </span>
                </div>
                <button
                  class="connect-action-btn"
                  onclick={() => (isAccountLinked = !isAccountLinked)}
                >
                  {isAccountLinked ? 'Connected ✓' : 'Connect'}
                </button>
              </div>
            </div>
          </div>

          <!-- Seção: Games I Like (Conforme Captura 2) -->
          <div class="widget-group">
            <div class="widget-group-header">
              <div class="games-like-titles">
                <span class="wg-title">Games I Like</span>
                <span class="wg-sub">Add up to 20 games</span>
              </div>
              <button
                class="add-widget-btn"
                onclick={addGame}
                title="Adicionar Jogo aos Favoritos"
              >
                +
              </button>
            </div>

            <!-- Grade de Capas dos Jogos -->
            <div class="games-like-grid">
              <div class="game-cover-card elden">
                <span class="cover-art-text">ELDEN RING</span>
              </div>
              <div class="game-cover-card pubg">
                <span class="cover-art-text">PUBG</span>
              </div>
              <div class="game-cover-card siege">
                <span class="cover-art-text">SIEGE</span>
              </div>
              <div class="game-cover-card mw3">
                <span class="cover-art-text">MW III</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Rodapé com Botão Salvar -->
      <footer class="editor-footer">
        <button class="cancel-editor-btn" onclick={() => appState.closeProfileEditor()}>
          Cancelar
        </button>
        <button class="save-editor-btn" onclick={handleSave}> Salvar Alterações </button>
      </footer>
    </div>
  </div>
{/if}

<style>
  .editor-backdrop {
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

  .editor-modal-container {
    width: 100%;
    max-width: 1100px;
    height: 90vh;
    max-height: 860px;
    background: #1e1f22;
    border-radius: 12px;
    border: 1px solid rgba(255, 255, 255, 0.08);
    display: flex;
    flex-direction: column;
    box-shadow: 0 16px 48px rgba(0, 0, 0, 0.8);
    overflow: hidden;
  }

  .editor-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 16px 20px;
    background: #18191c;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
  }

  .profile-select-dropdown {
    background: transparent;
    border: none;
    color: #f2f3f5;
    font-size: 15px;
    font-weight: 700;
    display: flex;
    align-items: center;
    gap: 8px;
    cursor: pointer;
  }

  .close-modal-btn {
    background: transparent;
    border: none;
    color: #949ba4;
    font-size: 18px;
    cursor: pointer;
    transition: color 0.15s ease;
  }

  .close-modal-btn:hover {
    color: #ffffff;
  }

  /* 3 Colunas */
  .editor-three-columns {
    flex: 1;
    display: grid;
    grid-template-columns: 240px 340px 1fr;
    overflow-y: auto;
    background: #2b2d31;
  }

  @media (max-width: 900px) {
    .editor-three-columns {
      grid-template-columns: 1fr;
    }
  }

  /* Coluna 1: Controls */
  .col-controls {
    background: #1e1f22;
    padding: 20px 16px;
    display: flex;
    flex-direction: column;
    gap: 16px;
    border-right: 1px solid rgba(255, 255, 255, 0.04);
    overflow-y: auto;
  }

  .ctrl-group {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .ctrl-title {
    font-size: 12px;
    font-weight: 800;
    color: #b5bac1;
    text-transform: uppercase;
    letter-spacing: 0.04em;
  }

  .ctrl-subtext {
    font-size: 12px;
    color: #949ba4;
  }

  .mock-slot-row {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .slot-badge-placeholder {
    flex: 1;
    height: 38px;
    background: #2b2d31;
    border-radius: 6px;
    display: flex;
    align-items: center;
    padding: 0 10px;
    gap: 8px;
  }

  .slot-dummy-bar {
    flex: 1;
    height: 8px;
    background: rgba(255, 255, 255, 0.1);
    border-radius: 4px;
  }

  .add-slot-btn {
    width: 38px;
    height: 38px;
    border-radius: 6px;
    background: #2b2d31;
    border: 1px dashed rgba(255, 255, 255, 0.2);
    color: #f2f3f5;
    font-size: 18px;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.15s ease;
  }

  .add-slot-btn:hover {
    background: #35373c;
    border-color: #5865f2;
    color: #5865f2;
  }

  .avatar-decor-slots {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .avatar-preview-box {
    width: 48px;
    height: 48px;
    border-radius: 8px;
    background: #111214;
    overflow: hidden;
  }

  .mini-avatar-img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }

  .decor-slot {
    width: 48px;
    height: 48px;
  }

  .banner-color-picker-row {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .native-color-input {
    width: 38px;
    height: 38px;
    border: none;
    border-radius: 6px;
    cursor: pointer;
    background: transparent;
  }

  .color-swatch-box {
    flex: 1;
    height: 38px;
    border-radius: 6px;
    border: 1px solid rgba(255, 255, 255, 0.1);
  }

  .effects-slots-row {
    display: flex;
    gap: 10px;
  }

  .large-slot {
    flex: 1;
    height: 56px;
  }

  .style-title-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .new-pill {
    background: #5865f2;
    color: white;
    font-size: 9px;
    font-weight: 800;
    padding: 2px 6px;
    border-radius: 9999px;
  }

  .font-preview-box {
    background: #2b2d31;
    padding: 12px;
    border-radius: 8px;
    text-align: center;
  }

  .gta-style-text {
    font-family: 'Impact', 'Arial Black', sans-serif;
    font-size: 18px;
    letter-spacing: 0.08em;
    color: #ffffff;
    text-shadow:
      2px 2px 0 #000,
      -2px -2px 0 #000,
      2px -2px 0 #000,
      -2px 2px 0 #000;
  }

  .speed-upgrade-box {
    margin-top: auto;
    background: linear-gradient(135deg, rgba(88, 101, 242, 0.15), rgba(235, 69, 158, 0.15));
    border: 1px solid rgba(88, 101, 242, 0.3);
    border-radius: 8px;
    padding: 12px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .speed-box-title {
    font-size: 12px;
    font-weight: 700;
    color: #f2f3f5;
  }

  .preview-speed-btn {
    background: #5865f2;
    color: white;
    border: none;
    border-radius: 4px;
    padding: 8px 12px;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
  }

  /* Coluna 2: Live Profile Card */
  .col-profile-card {
    padding: 24px 18px;
    display: flex;
    justify-content: center;
    background: #232428;
    overflow-y: auto;
  }

  .card-inner-box {
    width: 100%;
    max-width: 310px;
    background: #111214;
    border-radius: 12px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.5);
    overflow: hidden;
  }

  .live-banner {
    height: 70px;
  }

  .live-card-body {
    padding: 0 14px 16px 14px;
  }

  .live-avatar-thought-row {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    margin-top: -36px;
    margin-bottom: 8px;
  }

  .live-avatar-wrap {
    position: relative;
    width: 68px;
    height: 68px;
    border-radius: 50%;
    border: 4px solid #111214;
    background: #1e1f22;
  }

  .live-avatar-img {
    width: 100%;
    height: 100%;
    border-radius: 50%;
    object-fit: cover;
  }

  .live-status-dot.dnd {
    position: absolute;
    bottom: 0;
    right: 0;
    width: 18px;
    height: 18px;
    border-radius: 50%;
    background: #f23f43;
    border: 3px solid #111214;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .dnd-dash {
    width: 8px;
    height: 2px;
    background: white;
    border-radius: 1px;
  }

  .live-thought-pill {
    background: #2b2d31;
    border-radius: 16px;
    padding: 4px 10px;
    display: flex;
    align-items: center;
    gap: 4px;
    flex: 1;
    margin-left: 10px;
    margin-bottom: 6px;
  }

  .thought-symbol {
    font-size: 12px;
    color: #949ba4;
  }

  .live-thought-text-input {
    background: transparent;
    border: none;
    outline: none;
    color: #f2f3f5;
    font-size: 11px;
    width: 100%;
  }

  .live-names-block {
    margin-bottom: 8px;
  }

  .live-name-input {
    background: transparent;
    border: none;
    outline: none;
    color: #ffffff;
    font-size: 18px;
    font-weight: 800;
    width: 100%;
  }

  .live-tag-row {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 12px;
    color: #949ba4;
  }

  .live-cs-pill {
    background: rgba(255, 255, 255, 0.08);
    color: white;
    font-size: 10px;
    font-weight: 700;
    padding: 1px 6px;
    border-radius: 4px;
  }

  .live-badges-strip {
    display: flex;
    gap: 6px;
    font-size: 16px;
    background: #1e1f22;
    padding: 6px 10px;
    border-radius: 6px;
    margin-bottom: 12px;
  }

  .live-action-buttons {
    display: flex;
    gap: 6px;
    margin-bottom: 14px;
  }

  .profile-action-btn {
    background: #2b2d31;
    border: none;
    border-radius: 4px;
    color: #f2f3f5;
    font-size: 12px;
    font-weight: 600;
    padding: 6px 12px;
    cursor: pointer;
  }

  .profile-action-btn.primary-msg-btn {
    background: #5865f2;
    color: white;
    flex: 1;
  }

  .profile-action-btn.icon-only-btn {
    padding: 6px 10px;
  }

  .live-section {
    display: flex;
    flex-direction: column;
    gap: 4px;
    margin-bottom: 12px;
  }

  .live-section-title {
    font-size: 10px;
    font-weight: 800;
    color: #b5bac1;
    text-transform: uppercase;
  }

  .live-section-val {
    font-size: 12px;
    color: #dbdee1;
  }

  .live-bio-textarea {
    background: #1e1f22;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 4px;
    color: #dbdee1;
    font-size: 12px;
    padding: 6px 8px;
    resize: none;
    outline: none;
  }

  .live-conn-item {
    display: flex;
    align-items: flex-start;
    gap: 8px;
    background: #1e1f22;
    padding: 8px 10px;
    border-radius: 6px;
  }

  .conn-icon {
    font-size: 18px;
  }

  .conn-meta {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .conn-user-row {
    display: flex;
    align-items: center;
    gap: 4px;
  }

  .conn-name {
    font-size: 12px;
    font-weight: 700;
    color: #f2f3f5;
  }

  .conn-ext {
    font-size: 11px;
    color: #949ba4;
  }

  .conn-sub {
    font-size: 10px;
    color: #949ba4;
  }

  .conn-badges-row {
    display: flex;
    gap: 4px;
    margin-top: 2px;
  }

  .item-chip {
    font-size: 9px;
    background: rgba(255, 255, 255, 0.08);
    color: #dbdee1;
    padding: 1px 4px;
    border-radius: 3px;
  }

  .add-conn-inline-btn {
    background: transparent;
    border: none;
    color: #00a8fc;
    font-size: 11px;
    font-weight: 600;
    cursor: pointer;
    text-align: left;
    padding: 4px 0;
  }

  .live-note-input {
    background: transparent;
    border: none;
    outline: none;
    color: #949ba4;
    font-size: 11px;
  }

  /* Coluna 3: Widgets & Gaming */
  .col-widgets {
    padding: 20px 24px;
    display: flex;
    flex-direction: column;
    gap: 20px;
    overflow-y: auto;
    background: #1e1f22;
  }

  .widgets-tabs-header {
    display: flex;
    gap: 20px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
    padding-bottom: 8px;
  }

  .w-tab-btn {
    background: transparent;
    border: none;
    color: #949ba4;
    font-size: 14px;
    font-weight: 700;
    cursor: pointer;
    padding: 4px 0;
    position: relative;
  }

  .w-tab-btn.active {
    color: #ffffff;
  }

  .w-tab-btn.active::after {
    content: '';
    position: absolute;
    bottom: -9px;
    left: 0;
    right: 0;
    height: 2px;
    background: #5865f2;
    border-radius: 2px;
  }

  .widget-group {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .widget-group-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .wg-title {
    font-size: 13px;
    font-weight: 700;
    color: #f2f3f5;
  }

  .wg-sub {
    font-size: 11px;
    color: #949ba4;
    margin-left: 6px;
  }

  .add-widget-btn {
    background: #2b2d31;
    border: none;
    color: #f2f3f5;
    font-size: 12px;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 4px;
    cursor: pointer;
  }

  .game-widget-card {
    background: #2b2d31;
    border-radius: 10px;
    overflow: hidden;
    border: 1px solid rgba(255, 255, 255, 0.04);
  }

  .gw-banner-art {
    height: 100px;
    background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
    position: relative;
    padding: 12px;
  }

  .gw-title-badge {
    background: rgba(0, 0, 0, 0.6);
    color: white;
    font-size: 13px;
    font-weight: 700;
    padding: 4px 8px;
    border-radius: 4px;
    display: inline-block;
  }

  .gw-server-row {
    padding: 8px 14px;
    font-size: 12px;
    color: #949ba4;
    border-bottom: 1px solid rgba(255, 255, 255, 0.04);
  }

  .gw-stats-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 10px;
    padding: 14px;
  }

  .gw-stat-item {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .gw-stat-label {
    font-size: 10px;
    color: #949ba4;
  }

  .gw-stat-val {
    font-size: 13px;
    font-weight: 700;
    color: #f2f3f5;
  }

  .gw-connect-banner {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #111214;
    padding: 12px 14px;
    margin: 10px 14px 14px 14px;
    border-radius: 8px;
  }

  .gw-conn-texts {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .conn-banner-title {
    font-size: 13px;
    font-weight: 700;
    color: #f2f3f5;
  }

  .conn-banner-sub {
    font-size: 11px;
    color: #949ba4;
  }

  .connect-action-btn {
    background: #5865f2;
    color: white;
    border: none;
    border-radius: 4px;
    padding: 6px 14px;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
  }

  .games-like-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
  }

  .game-cover-card {
    height: 120px;
    border-radius: 8px;
    display: flex;
    align-items: flex-end;
    padding: 10px;
    box-shadow: 0 4px 10px rgba(0, 0, 0, 0.4);
    cursor: pointer;
    transition: transform 0.15s ease;
  }

  .game-cover-card:hover {
    transform: translateY(-2px);
  }

  .game-cover-card.elden {
    background: linear-gradient(180deg, #78350f, #1c1917);
  }
  .game-cover-card.pubg {
    background: linear-gradient(180deg, #0369a1, #082f49);
  }
  .game-cover-card.siege {
    background: linear-gradient(180deg, #475569, #0f172a);
  }
  .game-cover-card.mw3 {
    background: linear-gradient(180deg, #991b1b, #450a0a);
  }

  .cover-art-text {
    font-size: 10px;
    font-weight: 900;
    color: white;
    text-shadow: 0 1px 4px black;
  }

  /* Rodapé do Modal */
  .editor-footer {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
    padding: 14px 20px;
    background: #18191c;
    border-top: 1px solid rgba(255, 255, 255, 0.06);
  }

  .cancel-editor-btn {
    background: transparent;
    border: none;
    color: #949ba4;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    padding: 8px 16px;
  }

  .cancel-editor-btn:hover {
    color: white;
  }

  .save-editor-btn {
    background: #23a55a;
    color: white;
    border: none;
    border-radius: 4px;
    padding: 8px 20px;
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
    transition: background 0.15s ease;
  }

  .save-editor-btn:hover {
    background: #1b8747;
  }
</style>
