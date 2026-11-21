<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import LoquiLogo from '../common/LoquiLogo.svelte';
  import ZipGem from '../common/ZipGem.svelte';

  let activeTab = $state<'board' | 'activity' | 'wishlist'>('board');
  let editBio = $state(
    appState.currentUser.bio ||
      'Gamer competitivo de CS2 & entusiasta de áudio de alta fidelidade no Loqui.'
  );
  let editNote = $state('');
  let editBannerColor = $state(appState.currentUser.bannerColor || '#0a0d14');
  let editCustomStatus = $state(
    appState.currentUser.customStatus || 'Jogando CS2 com os guris 🎧'
  );
  let editDisplayName = $state(appState.currentUser.displayName || 'Moisés');
  let selectedFontStyle = $state<'cyber-neon' | 'speed-gold' | 'emerald-pro' | 'stealth-dark'>('cyber-neon');
  let isSteamLinked = $state(true);
  let isRiotLinked = $state(true);

  const fontStyles = [
    { id: 'cyber-neon', name: 'Cyber Neon', class: 'font-cyber-neon', desc: 'Brilho cyan e esmeralda' },
    { id: 'speed-gold', name: 'Speed Legend', class: 'font-speed-gold', desc: 'Dourado metálico pro' },
    { id: 'emerald-pro', name: 'Loqui Studio', class: 'font-emerald-pro', desc: 'Verde esmeralda ultra-nítido' },
    { id: 'stealth-dark', name: 'Stealth Black', class: 'font-stealth-dark', desc: 'Minimalista fosco' },
  ] as const;

  const presetColors = [
    '#0a0d14',
    '#064e3b',
    '#1e1b4b',
    '#311042',
    '#450a0a',
    '#18181b',
  ];

  interface GameLikedItem {
    id: string;
    title: string;
    tag: string;
    hours: string;
    gradient: string;
    accent: string;
  }

  let favoriteGames = $state<GameLikedItem[]>([
    {
      id: 'cs2',
      title: 'Counter-Strike 2',
      tag: 'Global Elite • 2.150 Elo',
      hours: '1.480h',
      gradient: 'linear-gradient(135deg, #b45309 0%, #1c1917 100%)',
      accent: '#f59e0b',
    },
    {
      id: 'val',
      title: 'Valorant',
      tag: 'Imortal III',
      hours: '620h',
      gradient: 'linear-gradient(135deg, #b91c1c 0%, #1e1b4b 100%)',
      accent: '#ef4444',
    },
    {
      id: 'cp77',
      title: 'Cyberpunk 2077',
      tag: '100% Conquistas',
      hours: '185h',
      gradient: 'linear-gradient(135deg, #0e7490 0%, #0369a1 100%)',
      accent: '#06b6d4',
    },
    {
      id: 'elden',
      title: 'Elden Ring',
      tag: 'Lorde Prateado',
      hours: '310h',
      gradient: 'linear-gradient(135deg, #78350f 0%, #1c1917 100%)',
      accent: '#d97706',
    },
  ]);

  const moreGamesPool = [
    { id: 'r6', title: 'Rainbow Six Siege', tag: 'Diamante', hours: '450h', gradient: 'linear-gradient(135deg, #1e293b 0%, #0f172a 100%)', accent: '#38bdf8' },
    { id: 'apex', title: 'Apex Legends', tag: 'Predator', hours: '890h', gradient: 'linear-gradient(135deg, #991b1b 0%, #18181b 100%)', accent: '#f87171' },
    { id: 'pubg', title: 'PUBG Battlegrounds', tag: 'Top 500 BR', hours: '340h', gradient: 'linear-gradient(135deg, #0284c7 0%, #082f49 100%)', accent: '#38bdf8' },
  ];

  function addMoreGame() {
    const nextGame = moreGamesPool.find((g) => !favoriteGames.some((f) => f.id === g.id));
    if (nextGame) {
      favoriteGames.push(nextGame);
    }
  }

  function removeGame(id: string) {
    favoriteGames = favoriteGames.filter((g) => g.id !== id);
  }

  function handleSave() {
    appState.updateProfile({
      bio: editBio,
      bannerColor: editBannerColor,
      customStatus: editCustomStatus,
      displayName: editDisplayName,
      displayNameStyle: selectedFontStyle,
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
      aria-label="Editor de Perfil Profissional Loqui"
    >
      <!-- Cabeçalho Superior -->
      <header class="editor-header">
        <div class="header-left">
          <div class="profile-title-chip">
            <span class="chip-dot"></span>
            <span class="chip-text">Perfil Principal</span>
          </div>
          <span class="header-breadcrumb">/ Customização Loqui Gamer</span>
        </div>
        <button
          class="close-modal-btn"
          onclick={() => appState.closeProfileEditor()}
          aria-label="Fechar editor"
        >
          ✕
        </button>
      </header>

      <!-- Corpo com 3 Colunas -->
      <div class="editor-three-columns">
        <!-- COLUNA 1: CUSTOMIZAÇÕES & ESTILOS -->
        <div class="col-controls">
          <!-- Nameplate -->
          <div class="ctrl-group">
            <span class="ctrl-title">Placa de Identificação</span>
            <div class="mock-slot-row">
              <div class="slot-badge-placeholder">
                <LoquiLogo size={20} glow={true} />
                <span class="slot-dummy-bar"></span>
                <span class="slot-verified-tag">Loqui Verified</span>
              </div>
              <button
                class="add-slot-btn"
                title="Personalizar Nameplate"
                onclick={() => appState.openBadgesModal()}
              >
                +
              </button>
            </div>
          </div>

          <!-- Avatar & Moldura -->
          <div class="ctrl-group">
            <span class="ctrl-title">Avatar & Moldura</span>
            <div class="avatar-decor-slots">
              <div class="avatar-preview-box">
                <img src={appState.currentUser.avatarUrl} alt="Avatar" class="mini-avatar-img" />
                <span class="avatar-glow-ring"></span>
              </div>
              <button
                class="add-slot-btn decor-slot"
                title="Escolher Moldura Animada"
                onclick={() => appState.openBadgesModal('early-supporter')}
              >
                <span class="slot-icon">✨</span>
              </button>
            </div>
          </div>

          <!-- Banner Color & Paleta -->
          <div class="ctrl-group">
            <span class="ctrl-title">Cor do Banner</span>
            <div class="banner-color-picker-row">
              <input type="color" class="native-color-input" bind:value={editBannerColor} />
              <div class="color-palette-quick">
                {#each presetColors as col}
                  <button
                    type="button"
                    class="palette-btn"
                    style="background: {col};"
                    class:selected={editBannerColor.toLowerCase() === col.toLowerCase()}
                    onclick={() => (editBannerColor = col)}
                    aria-label="Cor {col}"
                  ></button>
                {/each}
              </div>
            </div>
          </div>

          <!-- Efeitos de Perfil -->
          <div class="ctrl-group">
            <span class="ctrl-title">Efeitos de Perfil Loqui</span>
            <div class="effects-slots-row">
              <button
                class="effect-card-btn"
                onclick={() => appState.openBadgesModal('game-time')}
                title="Efeito Eletricidade Verde"
              >
                <span class="effect-icon">⚡</span>
                <span class="effect-label">Speed Glow</span>
              </button>
              <button
                class="effect-card-btn"
                onclick={() => appState.openBadgesModal('streaming')}
                title="Efeito Holográfico"
              >
                <span class="effect-icon">🌌</span>
                <span class="effect-label">Cyber Void</span>
              </button>
            </div>
          </div>

          <!-- Tipografia & Estilo do Nome -->
          <div class="ctrl-group">
            <div class="style-title-row">
              <span class="ctrl-title">Estilo da Tipografia</span>
              <span class="speed-exclusive-pill">Loqui Style</span>
            </div>
            <div class="font-style-selector">
              {#each fontStyles as style}
                <button
                  type="button"
                  class="font-opt-btn"
                  class:active={selectedFontStyle === style.id}
                  onclick={() => (selectedFontStyle = style.id)}
                >
                  <span class="opt-name">{style.name}</span>
                  <span class="opt-desc">{style.desc}</span>
                </button>
              {/each}
            </div>
          </div>

          <!-- Upgrade Speed -->
          <div class="speed-upgrade-box">
            <div class="speed-box-top">
              <span class="speed-badge-mini">LOQUI SPEED</span>
              <span class="speed-perk-text">Desbloqueie áudio Studio 384k, efeitos 4K e temas exclusivos.</span>
            </div>
            <button
              class="preview-speed-btn"
              onclick={() => {
                appState.closeProfileEditor();
                appState.setHomeTab('speed');
              }}
            >
              ⚡ Ver Planos Speed
            </button>
          </div>
        </div>

        <!-- COLUNA 2: PREVIEW AO VIVO DO PERFIL -->
        <div class="col-profile-card">
          <div class="card-inner-box">
            <!-- Banner com cor selecionada e gradiente -->
            <div class="live-banner" style="background: {editBannerColor};">
              <div class="banner-overlay-mesh"></div>
            </div>

            <div class="live-card-body">
              <!-- Avatar e Thought Bubble -->
              <div class="live-avatar-thought-row">
                <div class="live-avatar-wrap">
                  <img src={appState.currentUser.avatarUrl} alt="Avatar" class="live-avatar-img" />
                  <div class="live-status-dot online"></div>
                </div>

                <div class="live-thought-pill">
                  <span class="thought-symbol">💬</span>
                  <input
                    type="text"
                    class="live-thought-text-input"
                    bind:value={editCustomStatus}
                    placeholder="Defina seu status de jogo..."
                  />
                </div>
              </div>

              <!-- Nomes e Título -->
              <div class="live-names-block">
                <input
                  type="text"
                  class="live-name-input {fontStyles.find((f) => f.id === selectedFontStyle)?.class || 'font-cyber-neon'}"
                  bind:value={editDisplayName}
                />
                <div class="live-tag-row">
                  <span class="live-handle">@{appState.currentUser.username}</span>
                  <span class="live-loqui-pill">✦ Loqui Pro</span>
                  <span class="live-cs-pill">CS2 ▾</span>
                </div>
              </div>

              <!-- Faixa de Badges Loqui Profissionais -->
              <div class="live-badges-strip">
                <div class="badge-pill-item" title="Loqui Speed Supporter">
                  <span class="b-icon">⚡</span>
                  <span class="b-text">Speed</span>
                </div>
                <div class="badge-pill-item" title="Pioneiro Loqui">
                  <span class="b-icon">🛡️</span>
                  <span class="b-text">Pioneiro</span>
                </div>
                <div class="badge-pill-item" title="Áudio Studio Opus 384k">
                  <span class="b-icon">🎧</span>
                  <span class="b-text">HD 384k</span>
                </div>
                <div class="badge-pill-item" title="Gamer Competitivo">
                  <span class="b-icon">🎯</span>
                  <span class="b-text">Pro</span>
                </div>
              </div>

              <!-- Botões de Ação do Perfil -->
              <div class="live-action-buttons">
                <button class="profile-action-btn primary-msg-btn"> 💬 Mensagem </button>
                <button class="profile-action-btn icon-only-btn" title="Perfil Steam">
                  🎮
                </button>
                <button class="profile-action-btn icon-only-btn" title="Mais Opções"> ··· </button>
              </div>

              <!-- Bio -->
              <div class="live-section">
                <span class="live-section-title">Sobre Mim</span>
                <textarea
                  class="live-bio-textarea"
                  rows="2"
                  bind:value={editBio}
                  placeholder="Escreva sobre suas preferências e estilo de jogo..."
                ></textarea>
              </div>

              <!-- Member Since -->
              <div class="live-section">
                <span class="live-section-title">Membro Desde</span>
                <span class="live-section-val">Janeiro de 2024 • Fundador Loqui</span>
              </div>

              <!-- Conexões de Contas Oficiais -->
              <div class="live-section">
                <div class="section-title-row">
                  <span class="live-section-title">Contas Conectadas</span>
                  <span class="conn-count-chip">2 ativas</span>
                </div>

                <div class="connections-list">
                  {#if isSteamLinked}
                    <div class="live-conn-item">
                      <div class="conn-icon-box steam">🎮</div>
                      <div class="conn-meta">
                        <div class="conn-user-row">
                          <span class="conn-name">Moises_BR</span>
                          <span class="conn-verified-badge">✓ Steam</span>
                        </div>
                        <span class="conn-sub">Nível 45 • 142 Jogos registrados</span>
                      </div>
                    </div>
                  {/if}

                  {#if isRiotLinked}
                    <div class="live-conn-item">
                      <div class="conn-icon-box riot">⚔️</div>
                      <div class="conn-meta">
                        <div class="conn-user-row">
                          <span class="conn-name">Moises#BR1</span>
                          <span class="conn-verified-badge">✓ Riot</span>
                        </div>
                        <span class="conn-sub">CS2 & Valorant Competitivo</span>
                      </div>
                    </div>
                  {/if}
                </div>

                <button
                  class="add-conn-inline-btn"
                  onclick={() => appState.setSettingsTab('connections')}
                >
                  + Conectar Nova Plataforma (Twitch, Epic, Discord)
                </button>
              </div>

              <!-- Nota Pessoal -->
              <div class="live-section">
                <span class="live-section-title">Nota Privada (Apenas visível por você)</span>
                <input
                  type="text"
                  class="live-note-input"
                  placeholder="Clique para adicionar uma anotação privada..."
                  bind:value={editNote}
                />
              </div>
            </div>
          </div>
        </div>

        <!-- COLUNA 3: WIDGETS & SETUP GAMER -->
        <div class="col-widgets">
          <!-- Abas Superiores -->
          <div class="widgets-tabs-header">
            <button
              class="w-tab-btn"
              class:active={activeTab === 'board'}
              onclick={() => (activeTab = 'board')}
            >
              Painel Gamer
            </button>
            <button
              class="w-tab-btn"
              class:active={activeTab === 'activity'}
              onclick={() => (activeTab = 'activity')}
            >
              Setup & Hardware
            </button>
            <button
              class="w-tab-btn"
              class:active={activeTab === 'wishlist'}
              onclick={() => (activeTab = 'wishlist')}
            >
              Estatísticas de Voz
            </button>
          </div>

          {#if activeTab === 'board'}
            <!-- Seção: Widgets Loqui do Perfil -->
            <div class="widget-group">
              <div class="widget-group-header">
                <div>
                  <span class="wg-title">Widget de Performance Loqui</span>
                  <span class="wg-sub">Telemetria ao vivo da sua máquina</span>
                </div>
                <div class="wg-badge-verified">
                  <span class="verified-dot"></span>
                  <span>Engine Ativa</span>
                </div>
              </div>

              <!-- Card Widget: Loqui Gaming Rig & Telemetria -->
              <div class="game-widget-card">
                <div class="gw-banner-art">
                  <div class="gw-title-badge">
                    <LoquiLogo size={18} glow={true} />
                    <span>Loqui Ultra Engine • Hardware & Rig</span>
                  </div>
                  <div class="gw-speed-badge">⚡ 12ms Ping</div>
                </div>

                <!-- Grid de Estatísticas Técnicas da Máquina -->
                <div class="gw-stats-grid">
                  <div class="gw-stat-item">
                    <span class="gw-stat-label">PLACA DE VÍDEO (GPU)</span>
                    <span class="gw-stat-val">RTX 4080 Super 16GB</span>
                  </div>
                  <div class="gw-stat-item">
                    <span class="gw-stat-label">PROCESSADOR (CPU)</span>
                    <span class="gw-stat-val">Ryzen 7 7800X3D</span>
                  </div>
                  <div class="gw-stat-item">
                    <span class="gw-stat-label">CÓDEC DE ÁUDIO</span>
                    <span class="gw-stat-val highlight-emerald">Opus 384kbps Studio</span>
                  </div>
                  <div class="gw-stat-item">
                    <span class="gw-stat-label">DISPLAY REFRESH</span>
                    <span class="gw-stat-val">240Hz Ultra-Sync</span>
                  </div>
                  <div class="gw-stat-item">
                    <span class="gw-stat-label">USO DA CPU LOQUI</span>
                    <span class="gw-stat-val highlight-emerald">&lt; 0.8% (EcoEngine)</span>
                  </div>
                  <div class="gw-stat-item">
                    <span class="gw-stat-label">PERDA DE PACOTES</span>
                    <span class="gw-stat-val highlight-emerald">0.00% Perfeita</span>
                  </div>
                </div>

                <!-- Barra de Status Sincronizado -->
                <div class="gw-sync-bar">
                  <span class="sync-text">✓ Hardware sincronizado com o Loqui Desktop Client</span>
                  <button
                    class="sync-action-btn"
                    onclick={() => alert('Telemetria atualizada com sucesso!')}
                  >
                    Atualizar Specs
                  </button>
                </div>
              </div>
            </div>

            <!-- Seção: Jogos Favoritos -->
            <div class="widget-group">
              <div class="widget-group-header">
                <div class="games-like-titles">
                  <span class="wg-title">Jogos Favoritos</span>
                  <span class="wg-sub">Exibidos no seu perfil para seus amigos</span>
                </div>
                <button
                  class="add-widget-btn"
                  onclick={addMoreGame}
                  title="Adicionar Jogo aos Favoritos"
                >
                  + Adicionar Jogo
                </button>
              </div>

              <!-- Grade de Capas dos Jogos -->
              <div class="games-like-grid">
                {#each favoriteGames as game}
                  <div
                    class="game-cover-card"
                    style="background: {game.gradient}; border-bottom: 3px solid {game.accent};"
                  >
                    <button
                      class="remove-game-btn"
                      onclick={(e) => {
                        e.stopPropagation();
                        removeGame(game.id);
                      }}
                      title="Remover jogo"
                    >
                      ✕
                    </button>
                    <div class="cover-content">
                      <span class="cover-art-title">{game.title}</span>
                      <span class="cover-art-tag">{game.tag}</span>
                      <span class="cover-art-hours">⏱️ {game.hours} jogadas</span>
                    </div>
                  </div>
                {/each}

                {#if favoriteGames.length < 6}
                  <button class="game-cover-card add-card-placeholder" onclick={addMoreGame}>
                    <span class="add-icon">+</span>
                    <span class="add-text">Adicionar Jogo</span>
                  </button>
                {/if}
              </div>
            </div>
          {:else if activeTab === 'activity'}
            <!-- Tab Setup & Hardware Detalhado -->
            <div class="widget-group">
              <div class="widget-group-header">
                <span class="wg-title">Configuração do Setup Gamer</span>
                <span class="wg-sub">Periféricos e Áudio Conectados</span>
              </div>

              <div class="setup-items-list">
                <div class="setup-item-card">
                  <div class="setup-icon">🎧</div>
                  <div class="setup-details">
                    <span class="setup-title">Headset & Microfone</span>
                    <span class="setup-desc">Loqui Studio Pro Wireless • Cancelamento de Ruído IA Ativo</span>
                  </div>
                  <span class="setup-status active">Conectado</span>
                </div>

                <div class="setup-item-card">
                  <div class="setup-icon">⚡</div>
                  <div class="setup-details">
                    <span class="setup-title">Rede & Latência</span>
                    <span class="setup-desc">Fibra 1000Mbps • Rota Gamer Loqui Otimizada</span>
                  </div>
                  <span class="setup-status active">12ms SP</span>
                </div>

                <div class="setup-item-card">
                  <div class="setup-icon">🖱️</div>
                  <div class="setup-details">
                    <span class="setup-title">Mouse & Teclado</span>
                    <span class="setup-desc">8000Hz Polling Rate • Switch Óptico</span>
                  </div>
                  <span class="setup-status active">Calibrado</span>
                </div>
              </div>
            </div>
          {:else}
            <!-- Tab Estatísticas de Voz Loqui -->
            <div class="widget-group">
              <div class="widget-group-header">
                <span class="wg-title">Estatísticas Loqui Voice</span>
                <span class="wg-sub">Histórico nos servidores</span>
              </div>

              <div class="stats-cards-grid">
                <div class="metric-card">
                  <span class="metric-num">482h</span>
                  <span class="metric-label">Tempo em Chamada</span>
                </div>
                <div class="metric-card">
                  <span class="metric-num">99.98%</span>
                  <span class="metric-label">Uptime de Conexão</span>
                </div>
                <div class="metric-card">
                  <span class="metric-num">384 kbps</span>
                  <span class="metric-label">Taxa de Bits Opus</span>
                </div>
                <div class="metric-card">
                  <span class="metric-num">0.0 ms</span>
                  <span class="metric-label">Jitter Médio</span>
                </div>
              </div>
            </div>
          {/if}
        </div>
      </div>

      <!-- Rodapé com Botão Salvar -->
      <footer class="editor-footer">
        <div class="footer-left-info">
          <span class="footer-save-tip">Todas as alterações de perfil são sincronizadas em tempo real.</span>
        </div>
        <div class="footer-actions">
          <button class="cancel-editor-btn" onclick={() => appState.closeProfileEditor()}>
            Cancelar
          </button>
          <button class="save-editor-btn" onclick={handleSave}>
            Salvar Alterações
          </button>
        </div>
      </footer>
    </div>
  </div>
{/if}

<style>
  /* Custom Scrollbars */
  .col-controls::-webkit-scrollbar,
  .col-profile-card::-webkit-scrollbar,
  .col-widgets::-webkit-scrollbar,
  .editor-three-columns::-webkit-scrollbar {
    width: 6px;
    height: 6px;
  }

  .col-controls::-webkit-scrollbar-track,
  .col-profile-card::-webkit-scrollbar-track,
  .col-widgets::-webkit-scrollbar-track,
  .editor-three-columns::-webkit-scrollbar-track {
    background: transparent;
  }

  .col-controls::-webkit-scrollbar-thumb,
  .col-profile-card::-webkit-scrollbar-thumb,
  .col-widgets::-webkit-scrollbar-thumb,
  .editor-three-columns::-webkit-scrollbar-thumb {
    background: rgba(255, 255, 255, 0.12);
    border-radius: 4px;
  }

  .col-controls::-webkit-scrollbar-thumb:hover,
  .col-widgets::-webkit-scrollbar-thumb:hover {
    background: rgba(16, 185, 129, 0.4);
  }

  .editor-backdrop {
    position: fixed;
    inset: 0;
    z-index: 10000;
    background: rgba(0, 0, 0, 0.82);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px;
    backdrop-filter: blur(8px);
  }

  .editor-modal-container {
    width: 100%;
    max-width: 1140px;
    height: 90vh;
    max-height: 860px;
    background: #111215;
    border-radius: 14px;
    border: 1px solid rgba(255, 255, 255, 0.08);
    display: flex;
    flex-direction: column;
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.9), 0 0 40px rgba(16, 185, 129, 0.05);
    overflow: hidden;
  }

  .editor-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 16px 24px;
    background: #0d0e11;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
  }

  .header-left {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .profile-title-chip {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(16, 185, 129, 0.12);
    border: 1px solid rgba(16, 185, 129, 0.3);
    padding: 4px 10px;
    border-radius: 20px;
  }

  .chip-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #10b981;
    box-shadow: 0 0 8px #10b981;
  }

  .chip-text {
    font-size: 13px;
    font-weight: 700;
    color: #10b981;
  }

  .header-breadcrumb {
    font-size: 13px;
    color: #949ba4;
    font-weight: 500;
  }

  .close-modal-btn {
    background: transparent;
    border: none;
    color: #949ba4;
    font-size: 18px;
    cursor: pointer;
    transition: color 0.15s ease;
    width: 32px;
    height: 32px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 6px;
  }

  .close-modal-btn:hover {
    color: #ffffff;
    background: rgba(255, 255, 255, 0.08);
  }

  /* 3 Colunas */
  .editor-three-columns {
    flex: 1;
    display: grid;
    grid-template-columns: 260px 360px 1fr;
    overflow-y: auto;
    background: #141519;
  }

  @media (max-width: 980px) {
    .editor-three-columns {
      grid-template-columns: 1fr;
    }
  }

  /* Coluna 1: Controls */
  .col-controls {
    background: #111215;
    padding: 20px 16px;
    display: flex;
    flex-direction: column;
    gap: 16px;
    border-right: 1px solid rgba(255, 255, 255, 0.05);
    overflow-y: auto;
  }

  .ctrl-group {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .ctrl-title {
    font-size: 11px;
    font-weight: 800;
    color: #8b929a;
    text-transform: uppercase;
    letter-spacing: 0.06em;
  }

  .mock-slot-row {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .slot-badge-placeholder {
    flex: 1;
    height: 38px;
    background: #1a1c22;
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 6px;
    display: flex;
    align-items: center;
    padding: 0 10px;
    gap: 8px;
  }

  .slot-dummy-bar {
    flex: 1;
    height: 4px;
    background: rgba(255, 255, 255, 0.08);
    border-radius: 2px;
  }

  .slot-verified-tag {
    font-size: 10px;
    font-weight: 700;
    color: #10b981;
  }

  .add-slot-btn {
    width: 38px;
    height: 38px;
    border-radius: 6px;
    background: #1a1c22;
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
    background: #252830;
    border-color: #10b981;
    color: #10b981;
  }

  .avatar-decor-slots {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .avatar-preview-box {
    position: relative;
    width: 48px;
    height: 48px;
    border-radius: 8px;
    background: #0d0e11;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 1px solid rgba(255, 255, 255, 0.08);
  }

  .mini-avatar-img {
    width: 38px;
    height: 38px;
    object-fit: contain;
  }

  .avatar-glow-ring {
    position: absolute;
    inset: -2px;
    border-radius: 10px;
    border: 1px solid #10b981;
    box-shadow: 0 0 10px rgba(16, 185, 129, 0.4);
    pointer-events: none;
  }

  .decor-slot {
    width: 48px;
    height: 48px;
    font-size: 14px;
  }

  .banner-color-picker-row {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .native-color-input {
    width: 36px;
    height: 36px;
    border: none;
    border-radius: 6px;
    cursor: pointer;
    background: transparent;
  }

  .color-palette-quick {
    display: flex;
    gap: 6px;
    flex: 1;
  }

  .palette-btn {
    width: 24px;
    height: 24px;
    border-radius: 5px;
    border: 1px solid rgba(255, 255, 255, 0.15);
    cursor: pointer;
    transition: transform 0.12s ease;
  }

  .palette-btn:hover {
    transform: scale(1.15);
  }

  .palette-btn.selected {
    outline: 2px solid #10b981;
    outline-offset: 1px;
  }

  .effects-slots-row {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
  }

  .effect-card-btn {
    background: #1a1c22;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 6px;
    padding: 8px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .effect-card-btn:hover {
    border-color: #10b981;
    background: rgba(16, 185, 129, 0.06);
  }

  .effect-icon {
    font-size: 16px;
  }

  .effect-label {
    font-size: 10px;
    font-weight: 700;
    color: #e2e8f0;
  }

  .style-title-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .speed-exclusive-pill {
    background: rgba(16, 185, 129, 0.15);
    color: #10b981;
    font-size: 9px;
    font-weight: 800;
    padding: 2px 6px;
    border-radius: 4px;
    border: 1px solid rgba(16, 185, 129, 0.3);
  }

  .font-style-selector {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .font-opt-btn {
    background: #1a1c22;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 6px;
    padding: 8px 10px;
    text-align: left;
    cursor: pointer;
    display: flex;
    flex-direction: column;
    gap: 2px;
    transition: all 0.15s ease;
  }

  .font-opt-btn:hover {
    background: #252830;
    border-color: rgba(255, 255, 255, 0.15);
  }

  .font-opt-btn.active {
    background: rgba(16, 185, 129, 0.12);
    border-color: #10b981;
  }

  .opt-name {
    font-size: 12px;
    font-weight: 700;
    color: #ffffff;
  }

  .opt-desc {
    font-size: 10px;
    color: #8b929a;
  }

  .speed-upgrade-box {
    margin-top: auto;
    background: linear-gradient(135deg, rgba(16, 185, 129, 0.12) 0%, rgba(6, 78, 59, 0.3) 100%);
    border: 1px solid rgba(16, 185, 129, 0.3);
    border-radius: 8px;
    padding: 12px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .speed-badge-mini {
    font-size: 10px;
    font-weight: 900;
    color: #10b981;
    letter-spacing: 0.08em;
  }

  .speed-perk-text {
    font-size: 11px;
    color: #949ba4;
    line-height: 1.4;
    display: block;
    margin-top: 2px;
  }

  .preview-speed-btn {
    background: #10b981;
    color: #000000;
    border: none;
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 12px;
    font-weight: 800;
    cursor: pointer;
    transition: background 0.15s ease;
  }

  .preview-speed-btn:hover {
    background: #34d399;
  }

  /* Coluna 2: Live Profile Card */
  .col-profile-card {
    padding: 24px 20px;
    display: flex;
    justify-content: center;
    background: #16181d;
    border-right: 1px solid rgba(255, 255, 255, 0.05);
    overflow-y: auto;
  }

  .card-inner-box {
    width: 100%;
    max-width: 320px;
    background: #0d0e12;
    border-radius: 12px;
    box-shadow: 0 12px 36px rgba(0, 0, 0, 0.7);
    border: 1px solid rgba(255, 255, 255, 0.07);
    overflow: hidden;
  }

  .live-banner {
    height: 76px;
    position: relative;
  }

  .banner-overlay-mesh {
    position: absolute;
    inset: 0;
    background: linear-gradient(180deg, transparent 40%, rgba(13, 14, 18, 0.95) 100%);
  }

  .live-card-body {
    padding: 0 16px 18px 16px;
  }

  .live-avatar-thought-row {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    margin-top: -38px;
    margin-bottom: 10px;
  }

  .live-avatar-wrap {
    position: relative;
    width: 72px;
    height: 72px;
    border-radius: 50%;
    border: 4px solid #0d0e12;
    background: #1a1c22;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.6);
  }

  .live-avatar-img {
    width: 50px;
    height: 50px;
    object-fit: contain;
  }

  .live-status-dot.online {
    position: absolute;
    bottom: 2px;
    right: 2px;
    width: 16px;
    height: 16px;
    border-radius: 50%;
    background: #10b981;
    border: 3px solid #0d0e12;
    box-shadow: 0 0 6px rgba(16, 185, 129, 0.6);
  }

  .live-thought-pill {
    background: #1a1c22;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 16px;
    padding: 4px 10px;
    display: flex;
    align-items: center;
    gap: 6px;
    flex: 1;
    margin-left: 10px;
    margin-bottom: 6px;
  }

  .thought-symbol {
    font-size: 11px;
  }

  .live-thought-text-input {
    background: transparent;
    border: none;
    outline: none;
    color: #e2e8f0;
    font-size: 11px;
    width: 100%;
  }

  .live-names-block {
    margin-bottom: 10px;
  }

  .live-name-input {
    background: transparent;
    border: none;
    outline: none;
    font-size: 19px;
    font-weight: 900;
    width: 100%;
    margin-bottom: 4px;
  }

  /* Estilos de Tipografia */
  .font-cyber-neon {
    color: #10b981;
    text-shadow: 0 0 12px rgba(16, 185, 129, 0.6), 0 0 24px rgba(6, 182, 212, 0.4);
    letter-spacing: 0.04em;
  }

  .font-speed-gold {
    background: linear-gradient(135deg, #fef08a 0%, #eab308 50%, #ca8a04 100%);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    letter-spacing: 0.05em;
  }

  .font-emerald-pro {
    color: #34d399;
    font-family: monospace;
    letter-spacing: 0.06em;
  }

  .font-stealth-dark {
    color: #ffffff;
    font-weight: 900;
    letter-spacing: -0.02em;
  }

  .live-tag-row {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 12px;
  }

  .live-handle {
    color: #8b929a;
    font-weight: 600;
  }

  .live-loqui-pill {
    background: rgba(16, 185, 129, 0.15);
    color: #10b981;
    font-size: 10px;
    font-weight: 800;
    padding: 1px 6px;
    border-radius: 4px;
    border: 1px solid rgba(16, 185, 129, 0.3);
  }

  .live-cs-pill {
    background: rgba(255, 255, 255, 0.07);
    color: #cbd5e1;
    font-size: 10px;
    font-weight: 700;
    padding: 1px 6px;
    border-radius: 4px;
  }

  .live-badges-strip {
    display: flex;
    gap: 6px;
    background: #14161b;
    border: 1px solid rgba(255, 255, 255, 0.05);
    padding: 6px 8px;
    border-radius: 6px;
    margin-bottom: 12px;
    overflow-x: auto;
  }

  .badge-pill-item {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    background: rgba(255, 255, 255, 0.05);
    padding: 2px 6px;
    border-radius: 4px;
    font-size: 10px;
    font-weight: 700;
    color: #e2e8f0;
    white-space: nowrap;
  }

  .badge-pill-item .b-icon {
    font-size: 11px;
  }

  .live-action-buttons {
    display: flex;
    gap: 6px;
    margin-bottom: 14px;
  }

  .profile-action-btn {
    background: #1a1c22;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 6px;
    color: #e2e8f0;
    font-size: 12px;
    font-weight: 700;
    padding: 7px 12px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .profile-action-btn.primary-msg-btn {
    background: #10b981;
    color: #000000;
    border: none;
    flex: 1;
    font-weight: 800;
  }

  .profile-action-btn.primary-msg-btn:hover {
    background: #34d399;
  }

  .profile-action-btn.icon-only-btn {
    padding: 7px 10px;
  }

  .live-section {
    display: flex;
    flex-direction: column;
    gap: 4px;
    margin-bottom: 12px;
  }

  .section-title-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .live-section-title {
    font-size: 10px;
    font-weight: 800;
    color: #8b929a;
    text-transform: uppercase;
    letter-spacing: 0.05em;
  }

  .conn-count-chip {
    font-size: 9px;
    font-weight: 700;
    color: #10b981;
  }

  .live-section-val {
    font-size: 12px;
    color: #cbd5e1;
  }

  .live-bio-textarea {
    background: #14161b;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 6px;
    color: #e2e8f0;
    font-size: 11px;
    line-height: 1.4;
    padding: 8px 10px;
    resize: none;
    outline: none;
  }

  .live-bio-textarea:focus {
    border-color: #10b981;
  }

  .connections-list {
    display: flex;
    flex-direction: column;
    gap: 6px;
    margin-top: 2px;
  }

  .live-conn-item {
    display: flex;
    align-items: center;
    gap: 8px;
    background: #14161b;
    padding: 8px 10px;
    border-radius: 6px;
    border: 1px solid rgba(255, 255, 255, 0.04);
  }

  .conn-icon-box {
    width: 28px;
    height: 28px;
    border-radius: 6px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 14px;
  }

  .conn-icon-box.steam {
    background: #1e293b;
  }

  .conn-icon-box.riot {
    background: #881337;
  }

  .conn-meta {
    display: flex;
    flex-direction: column;
    gap: 1px;
  }

  .conn-user-row {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .conn-name {
    font-size: 11px;
    font-weight: 700;
    color: #ffffff;
  }

  .conn-verified-badge {
    font-size: 9px;
    font-weight: 700;
    color: #10b981;
    background: rgba(16, 185, 129, 0.1);
    padding: 1px 4px;
    border-radius: 3px;
  }

  .conn-sub {
    font-size: 10px;
    color: #8b929a;
  }

  .add-conn-inline-btn {
    background: transparent;
    border: none;
    color: #10b981;
    font-size: 11px;
    font-weight: 700;
    cursor: pointer;
    text-align: left;
    padding: 6px 0;
    transition: color 0.15s ease;
  }

  .add-conn-inline-btn:hover {
    color: #34d399;
  }

  .live-note-input {
    background: #14161b;
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 6px;
    outline: none;
    color: #8b929a;
    font-size: 11px;
    padding: 6px 10px;
  }

  .live-note-input:focus {
    color: #e2e8f0;
    border-color: rgba(255, 255, 255, 0.2);
  }

  /* Coluna 3: Widgets & Gaming */
  .col-widgets {
    padding: 20px 24px;
    display: flex;
    flex-direction: column;
    gap: 20px;
    overflow-y: auto;
    background: #111215;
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
    color: #8b929a;
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
    padding: 4px 0;
    position: relative;
    transition: color 0.15s ease;
  }

  .w-tab-btn:hover {
    color: #cbd5e1;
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
    background: #10b981;
    box-shadow: 0 0 8px #10b981;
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
    font-weight: 800;
    color: #f1f5f9;
  }

  .wg-sub {
    font-size: 11px;
    color: #8b929a;
    margin-left: 8px;
  }

  .wg-badge-verified {
    display: flex;
    align-items: center;
    gap: 5px;
    background: rgba(16, 185, 129, 0.1);
    border: 1px solid rgba(16, 185, 129, 0.25);
    padding: 3px 8px;
    border-radius: 12px;
    font-size: 10px;
    font-weight: 800;
    color: #10b981;
  }

  .verified-dot {
    width: 5px;
    height: 5px;
    border-radius: 50%;
    background: #10b981;
    box-shadow: 0 0 6px #10b981;
  }

  .add-widget-btn {
    background: #1a1c22;
    border: 1px solid rgba(255, 255, 255, 0.08);
    color: #f1f5f9;
    font-size: 11px;
    font-weight: 700;
    padding: 5px 12px;
    border-radius: 6px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .add-widget-btn:hover {
    background: #252830;
    border-color: #10b981;
    color: #10b981;
  }

  /* Card Widget */
  .game-widget-card {
    background: #16181d;
    border-radius: 10px;
    overflow: hidden;
    border: 1px solid rgba(255, 255, 255, 0.06);
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.4);
  }

  .gw-banner-art {
    height: 60px;
    background: linear-gradient(135deg, #064e3b 0%, #0f172a 100%);
    position: relative;
    padding: 12px 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
  }

  .gw-title-badge {
    display: flex;
    align-items: center;
    gap: 8px;
    background: rgba(0, 0, 0, 0.5);
    color: #ffffff;
    font-size: 12px;
    font-weight: 800;
    padding: 4px 10px;
    border-radius: 6px;
    border: 1px solid rgba(255, 255, 255, 0.1);
  }

  .gw-speed-badge {
    background: #10b981;
    color: #000000;
    font-size: 11px;
    font-weight: 900;
    padding: 4px 8px;
    border-radius: 4px;
  }

  .gw-stats-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
    padding: 16px;
  }

  .gw-stat-item {
    display: flex;
    flex-direction: column;
    gap: 2px;
    background: #111215;
    padding: 8px 10px;
    border-radius: 6px;
    border: 1px solid rgba(255, 255, 255, 0.04);
  }

  .gw-stat-label {
    font-size: 9px;
    font-weight: 800;
    color: #8b929a;
    letter-spacing: 0.04em;
  }

  .gw-stat-val {
    font-size: 12px;
    font-weight: 700;
    color: #f1f5f9;
  }

  .gw-stat-val.highlight-emerald {
    color: #10b981;
  }

  .gw-sync-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #0d0e11;
    padding: 10px 16px;
    border-top: 1px solid rgba(255, 255, 255, 0.04);
  }

  .sync-text {
    font-size: 11px;
    color: #8b929a;
  }

  .sync-action-btn {
    background: #1a1c22;
    border: 1px solid rgba(255, 255, 255, 0.08);
    color: #10b981;
    border-radius: 4px;
    padding: 4px 10px;
    font-size: 11px;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .sync-action-btn:hover {
    background: #10b981;
    color: #000000;
  }

  /* Jogos Favoritos */
  .games-like-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
  }

  @media (max-width: 800px) {
    .games-like-grid {
      grid-template-columns: repeat(2, 1fr);
    }
  }

  .game-cover-card {
    height: 124px;
    border-radius: 8px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 10px;
    position: relative;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.5);
    transition: transform 0.15s ease, box-shadow 0.15s ease;
    overflow: hidden;
  }

  .game-cover-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.7);
  }

  .remove-game-btn {
    align-self: flex-end;
    background: rgba(0, 0, 0, 0.6);
    border: none;
    color: #949ba4;
    font-size: 10px;
    width: 20px;
    height: 20px;
    border-radius: 50%;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    opacity: 0;
    transition: opacity 0.15s ease, color 0.15s ease;
  }

  .game-cover-card:hover .remove-game-btn {
    opacity: 1;
  }

  .remove-game-btn:hover {
    color: #ef4444;
    background: #000000;
  }

  .cover-content {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .cover-art-title {
    font-size: 12px;
    font-weight: 900;
    color: #ffffff;
    line-height: 1.2;
    text-shadow: 0 1px 4px rgba(0, 0, 0, 0.8);
  }

  .cover-art-tag {
    font-size: 10px;
    font-weight: 700;
    color: #cbd5e1;
    text-shadow: 0 1px 3px rgba(0, 0, 0, 0.8);
  }

  .cover-art-hours {
    font-size: 9px;
    color: #94a3b8;
    margin-top: 2px;
  }

  .add-card-placeholder {
    background: #14161b !important;
    border: 1px dashed rgba(255, 255, 255, 0.15) !important;
    align-items: center !important;
    justify-content: center !important;
    cursor: pointer;
  }

  .add-card-placeholder:hover {
    border-color: #10b981 !important;
  }

  .add-icon {
    font-size: 24px;
    color: #8b929a;
  }

  .add-text {
    font-size: 11px;
    font-weight: 700;
    color: #8b929a;
  }

  /* Setup Detalhado */
  .setup-items-list {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .setup-item-card {
    display: flex;
    align-items: center;
    gap: 12px;
    background: #16181d;
    padding: 12px 14px;
    border-radius: 8px;
    border: 1px solid rgba(255, 255, 255, 0.05);
  }

  .setup-icon {
    font-size: 22px;
  }

  .setup-details {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .setup-title {
    font-size: 13px;
    font-weight: 800;
    color: #ffffff;
  }

  .setup-desc {
    font-size: 11px;
    color: #8b929a;
  }

  .setup-status {
    font-size: 11px;
    font-weight: 800;
    padding: 4px 8px;
    border-radius: 4px;
  }

  .setup-status.active {
    background: rgba(16, 185, 129, 0.12);
    color: #10b981;
    border: 1px solid rgba(16, 185, 129, 0.25);
  }

  /* Estatísticas de Voz */
  .stats-cards-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 12px;
  }

  .metric-card {
    background: #16181d;
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 8px;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .metric-num {
    font-size: 24px;
    font-weight: 900;
    color: #10b981;
  }

  .metric-label {
    font-size: 11px;
    font-weight: 700;
    color: #8b929a;
    text-transform: uppercase;
  }

  /* Rodapé do Modal */
  .editor-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 14px 24px;
    background: #0d0e11;
    border-top: 1px solid rgba(255, 255, 255, 0.06);
  }

  .footer-save-tip {
    font-size: 12px;
    color: #8b929a;
  }

  .footer-actions {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .cancel-editor-btn {
    background: transparent;
    border: none;
    color: #949ba4;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    padding: 8px 16px;
    border-radius: 6px;
    transition: all 0.15s ease;
  }

  .cancel-editor-btn:hover {
    color: #ffffff;
    background: rgba(255, 255, 255, 0.06);
  }

  .save-editor-btn {
    background: #10b981;
    color: #000000;
    border: none;
    border-radius: 6px;
    padding: 8px 22px;
    font-size: 13px;
    font-weight: 800;
    cursor: pointer;
    transition: all 0.15s ease;
    box-shadow: 0 0 14px rgba(16, 185, 129, 0.3);
  }

  .save-editor-btn:hover {
    background: #34d399;
    box-shadow: 0 0 20px rgba(16, 185, 129, 0.5);
  }
</style>
