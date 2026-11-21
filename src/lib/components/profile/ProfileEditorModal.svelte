<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import { soundService } from '../../services/sound-service';
  import LoquiLogo from '../common/LoquiLogo.svelte';
  import ZipGem from '../common/ZipGem.svelte';

  let activeTab = $state<'board' | 'activity' | 'wishlist'>('activity');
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

  // IA Neural States
  let isAiNoiseFilterActive = $state(true);
  let isAiOptimizing = $state(false);
  let aiOptimizedMessage = $state('');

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

  // Presets de IA para Bio
  const aiBioPresets = [
    '🎯 Entry Fragger nato no CS2. 100% foco, 0% tilt e fã de áudio 384k no Loqui.',
    '⚡ Gamer competitivo de FPS e simuladores. Setup calibrado e microfone com cancelamento IA.',
    '🎧 Audiófilo exigente & estrategista de clutch. Se não for Opus em baixa latência, nem entro em call.',
    '👑 Colecionador de vitórias e explorador de RPGs de 200h. Cyberpunk, Elden Ring e CS2.',
    '🚀 Streamer e entusiasta de tecnologia de ponta. Testando a engine ultraleve do Loqui.',
  ];
  let aiBioIndex = $state(0);

  function generateAIBio() {
    aiBioIndex = (aiBioIndex + 1) % aiBioPresets.length;
    editBio = aiBioPresets[aiBioIndex];
    soundService.playAchievement();
  }

  // Presets de IA para Status
  const aiStatusPresets = [
    'Jogando CS2 com os guris 🎧',
    '⚡ Loqui AI Engine ativo • 12ms',
    'Focado no clutch (Opus 384k) 🎯',
    'Otimizado pelo Loqui EcoEngine 🚀',
  ];
  let aiStatusIndex = $state(0);

  function generateAIStatus() {
    aiStatusIndex = (aiStatusIndex + 1) % aiStatusPresets.length;
    editCustomStatus = aiStatusPresets[aiStatusIndex];
    soundService.playMessage();
  }

  function handleOptimizeWithAI() {
    isAiOptimizing = true;
    soundService.playMessage();
    setTimeout(() => {
      isAiOptimizing = false;
      aiOptimizedMessage = '✓ Calibrado por IA: Rota otimizada em -4ms e 0% perda de pacotes.';
      soundService.playAchievement();
    }, 900);
  }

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
      soundService.playMessage();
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
          <div class="ai-powered-pill">
            <span class="ai-sparkle">✨</span>
            <span>Loqui AI Engine v2.4</span>
          </div>
        </div>
        <button
          class="close-modal-btn"
          onclick={() => appState.closeProfileEditor()}
          aria-label="Fechar editor"
        >
          ✕
        </button>
      </header>

      <!-- Corpo com 3 Colunas Perfeitamente Proporcionais -->
      <div class="editor-three-columns">
        <!-- COLUNA 1: CUSTOMIZAÇÕES & ESTILOS (290px) -->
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
            <div class="style-title-row">
              <span class="ctrl-title">Avatar & Moldura</span>
              <span class="ai-badge-mini">IA STYLED</span>
            </div>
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

        <!-- COLUNA 2: PREVIEW AO VIVO DO PERFIL (340px) -->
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
                  <button
                    type="button"
                    class="ai-mini-action-btn"
                    onclick={generateAIStatus}
                    title="Sugerir status com IA"
                  >
                    ✨
                  </button>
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

              <!-- Bio com Gerador de IA Integrado -->
              <div class="live-section">
                <div class="section-title-row">
                  <span class="live-section-title">Sobre Mim</span>
                  <button
                    type="button"
                    class="ai-sparkle-btn"
                    onclick={generateAIBio}
                    title="Gerar nova bio gamer com IA"
                  >
                    ✨ Gerar com IA
                  </button>
                </div>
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

        <!-- COLUNA 3: HARDWARE, IA NEURAL & GAMING (1fr - Totalmente Preenchida) -->
        <div class="col-widgets">
          <!-- Abas Superiores -->
          <div class="widgets-tabs-header">
            <button
              class="w-tab-btn"
              class:active={activeTab === 'activity'}
              onclick={() => (activeTab = 'activity')}
            >
              <span>Setup & Hardware</span>
              <span class="tab-ai-dot" title="Recurso IA ativo"></span>
            </button>
            <button
              class="w-tab-btn"
              class:active={activeTab === 'board'}
              onclick={() => (activeTab = 'board')}
            >
              Painel Gamer
            </button>
            <button
              class="w-tab-btn"
              class:active={activeTab === 'wishlist'}
              onclick={() => (activeTab = 'wishlist')}
            >
              Estatísticas de Voz
            </button>
          </div>

          <!-- CONTEÚDO DA ABA SETUP & HARDWARE (COM MONITOR DE IA NEURAL COMPLETO) -->
          {#if activeTab === 'activity'}
            <!-- MÓDULO 1: MONITOR DE IA NEURAL DE ÁUDIO -->
            <div class="ai-neural-monitor-card">
              <div class="neural-header">
                <div class="neural-title-block">
                  <span class="neural-brain-icon">🧠</span>
                  <div>
                    <h3 class="neural-title">Loqui AI Neural Engine</h3>
                    <span class="neural-subtitle">Isolamento Vocal e Redução de Ruído por Deep Learning</span>
                  </div>
                </div>
                <div class="neural-status-badge" class:active={isAiNoiseFilterActive}>
                  <span class="pulse-dot"></span>
                  <span>{isAiNoiseFilterActive ? 'IA ATIVA' : 'DESATIVADA'}</span>
                </div>
              </div>

              <!-- Espectro de Ondas Sonoras da IA Neural -->
              <div class="neural-spectrum-box">
                <div class="spectrum-bars-row">
                  {#each [35, 65, 45, 85, 95, 75, 40, 60, 90, 80, 50, 70, 88, 62, 48, 76] as h, i}
                    <div
                      class="neural-bar"
                      style="height: {isAiNoiseFilterActive ? h : 15}%; animation-delay: {i * 0.06}s;"
                    ></div>
                  {/each}
                </div>
                <div class="spectrum-overlay-tag">
                  <span>-38.4 dB de ruído mecânico eliminado pela IA</span>
                </div>
              </div>

              <!-- Métricas Técnicas da IA -->
              <div class="neural-metrics-row">
                <div class="neural-metric-item">
                  <span class="nm-label">CLAREZA VOCAL IA</span>
                  <span class="nm-val highlight">99.8%</span>
                </div>
                <div class="neural-metric-item">
                  <span class="nm-label">LATÊNCIA DO MODELO</span>
                  <span class="nm-val highlight">&lt; 1.8 ms</span>
                </div>
                <div class="neural-metric-item">
                  <span class="nm-label">ALGORITMO</span>
                  <span class="nm-val">AudioNet v2.4</span>
                </div>
              </div>

              <div class="neural-toggle-action">
                <span class="toggle-desc">Ativar filtro neural contínuo durante a transmissão</span>
                <button
                  type="button"
                  class="neural-switch-btn"
                  class:checked={isAiNoiseFilterActive}
                  onclick={() => {
                    isAiNoiseFilterActive = !isAiNoiseFilterActive;
                    soundService.playMessage();
                  }}
                  role="switch"
                  aria-checked={isAiNoiseFilterActive}
                  aria-label="Ativar cancelamento neural Loqui IA"
                >
                  <span class="switch-handle"></span>
                </button>
              </div>
            </div>

            <!-- MÓDULO 2: ESPECIFICAÇÕES COMPLETAS DO RIG GAMER -->
            <div class="widget-group">
              <div class="widget-group-header">
                <div>
                  <span class="wg-title">Hardware & Periféricos do Rig</span>
                  <span class="wg-sub">Sincronizado automaticamente com o Loqui Desktop</span>
                </div>
                <button
                  type="button"
                  class="ai-optimize-btn"
                  disabled={isAiOptimizing}
                  onclick={handleOptimizeWithAI}
                  title="Otimizar roteamento e latência de hardware com IA"
                >
                  {isAiOptimizing ? 'Otimizando...' : '⚡ Otimizar com IA'}
                </button>
              </div>

              {#if aiOptimizedMessage}
                <div class="ai-feedback-banner">
                  <span>{aiOptimizedMessage}</span>
                </div>
              {/if}

              <!-- Grid Completo de Hardware Sem Espaços Vazios -->
              <div class="rig-specs-grid">
                <div class="rig-spec-box">
                  <div class="rig-spec-icon">🎧</div>
                  <div class="rig-spec-info">
                    <span class="rig-label">HEADSET & ÁUDIO</span>
                    <span class="rig-val">Loqui Studio Pro Wireless</span>
                    <span class="rig-sub">Cancelamento IA Ativo • Opus 384k</span>
                  </div>
                  <span class="rig-chip-status">Ativo</span>
                </div>

                <div class="rig-spec-box">
                  <div class="rig-spec-icon">🎮</div>
                  <div class="rig-spec-info">
                    <span class="rig-label">PLACA DE VÍDEO (GPU)</span>
                    <span class="rig-val">GeForce RTX 4080 Super</span>
                    <span class="rig-sub">16GB GDDR6X • 42°C</span>
                  </div>
                  <span class="rig-chip-status">Otimizada</span>
                </div>

                <div class="rig-spec-box">
                  <div class="rig-spec-icon">⚡</div>
                  <div class="rig-spec-info">
                    <span class="rig-label">PROCESSADOR (CPU)</span>
                    <span class="rig-val">Ryzen 7 7800X3D</span>
                    <span class="rig-sub">8 Cores 5.0GHz • EcoEngine &lt;0.8%</span>
                  </div>
                  <span class="rig-chip-status">Calibrado</span>
                </div>

                <div class="rig-spec-box">
                  <div class="rig-spec-icon">🧠</div>
                  <div class="rig-spec-info">
                    <span class="rig-label">MEMÓRIA RAM</span>
                    <span class="rig-val">32GB Kingston Fury DDR5</span>
                    <span class="rig-sub">6000MHz Dual Channel</span>
                  </div>
                  <span class="rig-chip-status">XMP Ativo</span>
                </div>

                <div class="rig-spec-box">
                  <div class="rig-spec-icon">🖥️</div>
                  <div class="rig-spec-info">
                    <span class="rig-label">MONITOR GAMER</span>
                    <span class="rig-val">240Hz Fast IPS 1ms</span>
                    <span class="rig-sub">G-Sync Compatible Ativo</span>
                  </div>
                  <span class="rig-chip-status">240 FPS</span>
                </div>

                <div class="rig-spec-box">
                  <div class="rig-spec-icon">🌐</div>
                  <div class="rig-spec-info">
                    <span class="rig-label">REDE & ROTA GAMER</span>
                    <span class="rig-val">Fibra 1000Mbps • Rota IA</span>
                    <span class="rig-sub">12ms SP • 0.0% Perda de Pacotes</span>
                  </div>
                  <span class="rig-chip-status highlight-emerald">Ultra Low</span>
                </div>
              </div>
            </div>

          <!-- CONTEÚDO DA ABA PAINEL GAMER -->
          {:else if activeTab === 'board'}
            <div class="widget-group">
              <div class="widget-group-header">
                <div>
                  <span class="wg-title">Jogos Favoritos & Maestria</span>
                  <span class="wg-sub">Títulos exibidos no seu perfil público</span>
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

          <!-- CONTEÚDO DA ABA ESTATÍSTICAS DE VOZ -->
          {:else}
            <div class="widget-group">
              <div class="widget-group-header">
                <span class="wg-title">Estatísticas Loqui Voice & Chamadas</span>
                <span class="wg-sub">Histórico nos servidores e latência</span>
              </div>

              <div class="stats-cards-grid">
                <div class="metric-card">
                  <span class="metric-num">482h</span>
                  <span class="metric-label">Tempo em Chamada</span>
                  <span class="metric-sub">Desde Janeiro de 2024</span>
                </div>
                <div class="metric-card">
                  <span class="metric-num">99.98%</span>
                  <span class="metric-label">Uptime de Conexão</span>
                  <span class="metric-sub">0 quedas registradas</span>
                </div>
                <div class="metric-card">
                  <span class="metric-num">384 kbps</span>
                  <span class="metric-label">Taxa de Bits Opus</span>
                  <span class="metric-sub">Fidelidade Estúdio HD</span>
                </div>
                <div class="metric-card">
                  <span class="metric-num">0.0 ms</span>
                  <span class="metric-label">Jitter Médio</span>
                  <span class="metric-sub">Otimizado pela Rota IA</span>
                </div>
              </div>
            </div>
          {/if}
        </div>
      </div>

      <!-- Rodapé com Botão Salvar -->
      <footer class="editor-footer">
        <div class="footer-left-info">
          <span class="footer-save-tip">Todas as alterações de perfil e calibrações de IA são sincronizadas em tempo real.</span>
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
    background: rgba(0, 0, 0, 0.85);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px;
    backdrop-filter: blur(8px);
  }

  .editor-modal-container {
    width: 100%;
    max-width: 1200px;
    height: 90vh;
    max-height: 850px;
    background: #0f1115;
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
    background: #0b0d10;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
  }

  .header-left {
    display: flex;
    align-items: center;
    gap: 12px;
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

  .ai-powered-pill {
    display: flex;
    align-items: center;
    gap: 6px;
    background: linear-gradient(135deg, rgba(6, 182, 212, 0.15) 0%, rgba(16, 185, 129, 0.15) 100%);
    border: 1px solid rgba(16, 185, 129, 0.3);
    padding: 3px 10px;
    border-radius: 12px;
    font-size: 11px;
    font-weight: 800;
    color: #34d399;
  }

  .ai-sparkle {
    font-size: 12px;
  }

  .close-modal-btn {
    background: transparent;
    border: none;
    color: #949ba4;
    font-size: 18px;
    cursor: pointer;
    width: 32px;
    height: 32px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 6px;
    transition: color 0.15s ease;
  }

  .close-modal-btn:hover {
    color: #ffffff;
    background: rgba(255, 255, 255, 0.08);
  }

  /* 3 Colunas Proporcionais */
  .editor-three-columns {
    flex: 1;
    display: grid;
    grid-template-columns: 280px 340px 1fr;
    overflow-y: auto;
    background: #121419;
  }

  @media (max-width: 1024px) {
    .editor-three-columns {
      grid-template-columns: 1fr;
    }
  }

  /* Coluna 1: Controls */
  .col-controls {
    background: #0f1115;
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
    background: #16181f;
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
    background: #16181f;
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
    background: #0b0d10;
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
    background: #16181f;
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

  .ai-badge-mini {
    background: rgba(6, 182, 212, 0.15);
    color: #06b6d4;
    font-size: 9px;
    font-weight: 800;
    padding: 2px 6px;
    border-radius: 4px;
    border: 1px solid rgba(6, 182, 212, 0.3);
  }

  .font-style-selector {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .font-opt-btn {
    background: #16181f;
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
    padding: 24px 18px;
    display: flex;
    justify-content: center;
    background: #14161c;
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
    background: #181a20;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 16px;
    padding: 4px 8px;
    display: flex;
    align-items: center;
    gap: 4px;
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

  .ai-mini-action-btn {
    background: transparent;
    border: none;
    color: #10b981;
    font-size: 12px;
    cursor: pointer;
    padding: 0 2px;
    transition: transform 0.15s ease;
  }

  .ai-mini-action-btn:hover {
    transform: scale(1.2);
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

  .ai-sparkle-btn {
    background: rgba(16, 185, 129, 0.12);
    border: 1px solid rgba(16, 185, 129, 0.3);
    color: #10b981;
    font-size: 10px;
    font-weight: 800;
    padding: 2px 8px;
    border-radius: 12px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .ai-sparkle-btn:hover {
    background: rgba(16, 185, 129, 0.25);
    box-shadow: 0 0 10px rgba(16, 185, 129, 0.4);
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

  /* Coluna 3: Widgets & Hardware Gamer */
  .col-widgets {
    padding: 20px 24px;
    display: flex;
    flex-direction: column;
    gap: 18px;
    overflow-y: auto;
    background: #0f1115;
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
    display: flex;
    align-items: center;
    gap: 6px;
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

  .tab-ai-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #10b981;
    box-shadow: 0 0 6px #10b981;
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

  .ai-optimize-btn {
    background: rgba(16, 185, 129, 0.12);
    border: 1px solid rgba(16, 185, 129, 0.3);
    color: #10b981;
    font-size: 11px;
    font-weight: 800;
    padding: 4px 12px;
    border-radius: 6px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .ai-optimize-btn:hover {
    background: #10b981;
    color: #000000;
  }

  .ai-feedback-banner {
    background: rgba(16, 185, 129, 0.15);
    border: 1px solid rgba(16, 185, 129, 0.3);
    color: #10b981;
    font-size: 11px;
    font-weight: 700;
    padding: 8px 12px;
    border-radius: 6px;
  }

  /* CARD MONITOR DE IA NEURAL */
  .ai-neural-monitor-card {
    background: linear-gradient(135deg, #131720 0%, #0d1015 100%);
    border: 1px solid rgba(16, 185, 129, 0.25);
    border-radius: 10px;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 12px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.5), inset 0 0 20px rgba(16, 185, 129, 0.04);
  }

  .neural-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .neural-title-block {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .neural-brain-icon {
    font-size: 24px;
  }

  .neural-title {
    font-size: 14px;
    font-weight: 900;
    color: #ffffff;
    margin: 0;
  }

  .neural-subtitle {
    font-size: 11px;
    color: #8b929a;
  }

  .neural-status-badge {
    display: flex;
    align-items: center;
    gap: 6px;
    background: rgba(239, 68, 68, 0.15);
    color: #ef4444;
    border: 1px solid rgba(239, 68, 68, 0.3);
    font-size: 10px;
    font-weight: 900;
    padding: 3px 8px;
    border-radius: 12px;
  }

  .neural-status-badge.active {
    background: rgba(16, 185, 129, 0.15);
    color: #10b981;
    border-color: rgba(16, 185, 129, 0.35);
  }

  .pulse-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: currentColor;
    box-shadow: 0 0 6px currentColor;
  }

  /* Espectro Neural */
  .neural-spectrum-box {
    background: #090b0e;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 8px;
    padding: 12px 16px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .spectrum-bars-row {
    display: flex;
    align-items: flex-end;
    gap: 8px;
    height: 48px;
  }

  .neural-bar {
    flex: 1;
    background: linear-gradient(180deg, #10b981 0%, #0284c7 100%);
    border-radius: 3px;
    transition: height 0.15s ease;
    animation: barPulse 1.8s infinite ease-in-out;
  }

  @keyframes barPulse {
    0%, 100% {
      opacity: 0.6;
    }
    50% {
      opacity: 1;
    }
  }

  .spectrum-overlay-tag {
    font-size: 10px;
    font-weight: 700;
    color: #10b981;
    text-align: right;
  }

  .neural-metrics-row {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
  }

  .neural-metric-item {
    background: #0b0d10;
    border: 1px solid rgba(255, 255, 255, 0.04);
    border-radius: 6px;
    padding: 8px 10px;
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .nm-label {
    font-size: 9px;
    font-weight: 800;
    color: #8b929a;
  }

  .nm-val {
    font-size: 12px;
    font-weight: 700;
    color: #ffffff;
  }

  .nm-val.highlight {
    color: #10b981;
    font-weight: 900;
  }

  .neural-toggle-action {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-top: 6px;
    border-top: 1px solid rgba(255, 255, 255, 0.06);
  }

  .toggle-desc {
    font-size: 11px;
    color: #cbd5e1;
  }

  .neural-switch-btn {
    width: 38px;
    height: 20px;
    background: #252830;
    border-radius: 10px;
    border: none;
    position: relative;
    cursor: pointer;
    transition: background 0.15s ease;
  }

  .neural-switch-btn.checked {
    background: #10b981;
  }

  .switch-handle {
    position: absolute;
    top: 2px;
    left: 2px;
    width: 16px;
    height: 16px;
    border-radius: 50%;
    background: #ffffff;
    transition: transform 0.15s ease;
  }

  .neural-switch-btn.checked .switch-handle {
    transform: translateX(18px);
  }

  /* GRID DE HARDWARE */
  .rig-specs-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 10px;
  }

  .rig-spec-box {
    background: #14161c;
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 8px;
    padding: 10px 12px;
    display: flex;
    align-items: center;
    gap: 10px;
    position: relative;
    transition: border-color 0.15s ease;
  }

  .rig-spec-box:hover {
    border-color: rgba(255, 255, 255, 0.15);
  }

  .rig-spec-icon {
    font-size: 20px;
  }

  .rig-spec-info {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 1px;
  }

  .rig-label {
    font-size: 9px;
    font-weight: 800;
    color: #8b929a;
    letter-spacing: 0.04em;
  }

  .rig-val {
    font-size: 12px;
    font-weight: 800;
    color: #f1f5f9;
  }

  .rig-sub {
    font-size: 10px;
    color: #64748b;
  }

  .rig-chip-status {
    font-size: 9px;
    font-weight: 800;
    padding: 2px 6px;
    border-radius: 4px;
    background: rgba(255, 255, 255, 0.06);
    color: #cbd5e1;
  }

  .rig-chip-status.highlight-emerald {
    background: rgba(16, 185, 129, 0.15);
    color: #10b981;
    border: 1px solid rgba(16, 185, 129, 0.3);
  }

  /* Jogos Favoritos */
  .games-like-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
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

  /* Estatísticas de Voz */
  .stats-cards-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 12px;
  }

  .metric-card {
    background: #14161c;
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

  .metric-sub {
    font-size: 10px;
    color: #64748b;
  }

  /* Rodapé do Modal */
  .editor-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 14px 24px;
    background: #0b0d10;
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
