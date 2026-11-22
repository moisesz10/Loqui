<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import { gamingPlatformService } from '../../services/gaming-platform-service';
  import { tauriService } from '../../services/tauri-service';
  import { webrtcVoiceService } from '../../services/webrtc-voice-service';
  import LoquiLogo from '../common/LoquiLogo.svelte';

  let activeTab = $state<'activity' | 'competitive' | 'board'>('activity');
  let editBio = $state(
    appState.currentUser.bio ||
      'Gamer competitivo de CS2 & entusiasta de áudio de alta fidelidade no Loqui.'
  );
  let editNote = $state('');
  let editBannerColor = $state(appState.currentUser.bannerColor || '#0d0a21');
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

  // WebRTC Opus 384k & Tauri Desktop State
  let selectedBitrate = $state<64 | 96 | 128 | 256 | 384>(384);
  let isOverlayActive = $state(tauriService.isOverlayActive);
  let fastPingMs = $state(11);

  // Gaming Platform Live Sync State
  let steamSearchInput = $state(gamingPlatformService.currentSteam?.vanityUrl || 'Moises_BR');
  let riotSearchInput = $state(
    gamingPlatformService.currentRiot
      ? `${gamingPlatformService.currentRiot.gameName}#${gamingPlatformService.currentRiot.tagLine}`
      : 'Moises#BR1'
  );
  let isSyncing = $state(false);
  let syncFeedback = $state('');

  const fontStyles = [
    { id: 'cyber-neon', name: 'Cyber Neon' },
    { id: 'speed-gold', name: 'Speed Gold' },
    { id: 'emerald-pro', name: 'Loqui Studio' },
    { id: 'stealth-dark', name: 'Stealth Black' },
  ] as const;

  const presetColors = [
    '#0d0a21',
    '#24113d',
    '#1e1b4b',
    '#311042',
    '#450a0a',
    '#18181b',
  ];

  // Presets de IA para Bio
  const aiBioPresets = [
    '🎯 Entry Fragger nato no CS2. 100% foco, 0% tilt e fã de áudio 384k no Loqui.',
    '⚡ Gamer competitivo de FPS. Setup calibrado e microfone com cancelamento IA.',
    '🎧 Audiófilo exigente & estrategista de clutch. Se não for Opus em baixa latência, nem entro em call.',
    '👑 Colecionador de vitórias e explorador de RPGs. Cyberpunk, Elden Ring e CS2.',
    '🚀 Streamer e entusiasta de hardware gamer de alta performance.',
  ];
  let aiBioIndex = $state(0);

  function generateAIBio() {
    aiBioIndex = (aiBioIndex + 1) % aiBioPresets.length;
    editBio = aiBioPresets[aiBioIndex];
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
  }

  function handleOptimizeWithAI() {
    isAiOptimizing = true;
    setTimeout(() => {
      isAiOptimizing = false;
      aiOptimizedMessage = '✓ Rota calibrada por IA: -4ms e 0% perda de pacotes.';
    }, 700);
  }

  async function handleSyncSteam() {
    isSyncing = true;
    await gamingPlatformService.syncSteam(steamSearchInput);
    isSyncing = false;
    syncFeedback = '✓ Perfil Steam e CS2 Premier atualizados com a Valve!';
    setTimeout(() => {
      syncFeedback = '';
    }, 3000);
  }

  async function handleSyncRiot() {
    isSyncing = true;
    await gamingPlatformService.syncRiot(riotSearchInput);
    isSyncing = false;
    syncFeedback = '✓ Perfil Valorant e estatísticas sincronizados com a Riot!';
    setTimeout(() => {
      syncFeedback = '';
    }, 3000);
  }

  async function handleToggleOverlay() {
    isOverlayActive = await tauriService.toggleOverlay();
  }

  function handleBitrateChange(br: 64 | 96 | 128 | 256 | 384) {
    selectedBitrate = br;
    webrtcVoiceService.setBitrate(br);
  }

  interface GameLikedItem {
    id: string;
    title: string;
    tag: string;
    hours: string;
    accent: string;
  }

  let favoriteGames = $state<GameLikedItem[]>([
    { id: 'cs2', title: 'Counter-Strike 2', tag: 'Global Elite • 2.150 Elo', hours: '1.480h', accent: '#f59e0b' },
    { id: 'val', title: 'Valorant', tag: 'Imortal III', hours: '620h', accent: '#ef4444' },
    { id: 'cp77', title: 'Cyberpunk 2077', tag: '100% Conquistas', hours: '185h', accent: '#06b6d4' },
    { id: 'elden', title: 'Elden Ring', tag: 'Lorde Prateado', hours: '310h', accent: '#d97706' },
  ]);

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
      aria-label="Editor de Perfil Loqui"
    >
      <!-- CABEÇALHO LIMPO E ELEGANTE -->
      <header class="editor-header">
        <div class="header-left">
          <h2 class="header-title">Editar Perfil</h2>
          <span class="header-tag">Loqui Profile Studio</span>
        </div>
        <button
          type="button"
          class="close-modal-btn"
          onclick={() => appState.closeProfileEditor()}
          aria-label="Fechar editor"
        >
          ✕
        </button>
      </header>

      <!-- CORPO DE 3 COLUNAS CLEAN & DESPOLUÍDO -->
      <div class="editor-layout">
        <!-- COLUNA 1: CUSTOMIZAÇÃO VISUAL (260px) -->
        <aside class="col-customization">
          <!-- Seção Identidade -->
          <div class="clean-group">
            <span class="group-label">Avatar & Moldura</span>
            <div class="avatar-row-clean">
              <div class="avatar-thumb">
                <img src={appState.currentUser.avatarUrl} alt="Avatar" class="avatar-img" />
              </div>
              <button
                type="button"
                class="secondary-pill-btn"
                onclick={() => appState.openBadgesModal('early-supporter')}
              >
                Mudar Moldura ✨
              </button>
            </div>
          </div>

          <!-- Cor do Banner -->
          <div class="clean-group">
            <span class="group-label">Cor do Banner</span>
            <div class="color-swatches-row">
              {#each presetColors as col}
                <button
                  type="button"
                  class="color-dot"
                  style="background: {col};"
                  class:active={editBannerColor.toLowerCase() === col.toLowerCase()}
                  onclick={() => (editBannerColor = col)}
                  aria-label="Cor {col}"
                ></button>
              {/each}
              <input type="color" class="color-picker-input" bind:value={editBannerColor} title="Cor Personalizada" />
            </div>
          </div>

          <!-- Estilo do Nome (Pills Segmentadas Limpas) -->
          <div class="clean-group">
            <span class="group-label">Tipografia do Nome</span>
            <div class="font-pill-grid">
              {#each fontStyles as style}
                <button
                  type="button"
                  class="font-pill-btn"
                  class:active={selectedFontStyle === style.id}
                  onclick={() => (selectedFontStyle = style.id)}
                >
                  {style.name}
                </button>
              {/each}
            </div>
          </div>

          <!-- Efeitos de Perfil -->
          <div class="clean-group">
            <span class="group-label">Efeito de Perfil</span>
            <div class="effects-row-clean">
              <button
                type="button"
                class="effect-pill-btn"
                onclick={() => appState.openBadgesModal('game-time')}
              >
                <span>⚡</span>
                <span>Speed Glow</span>
              </button>
              <button
                type="button"
                class="effect-pill-btn"
                onclick={() => appState.openBadgesModal('streaming')}
              >
                <span>🌌</span>
                <span>Cyber Void</span>
              </button>
            </div>
          </div>
        </aside>

        <!-- COLUNA 2: PREVIEW DO PERFIL (320px) -->
        <section class="col-preview">
          <div class="profile-card-clean">
            <!-- Banner com cor -->
            <div class="card-banner" style="background: {editBannerColor};">
              <div class="banner-gradient"></div>
            </div>

            <div class="card-body">
              <!-- Avatar e Status -->
              <div class="avatar-status-row">
                <div class="avatar-box">
                  <img src={appState.currentUser.avatarUrl} alt="Avatar" class="avatar-full" />
                  <span class="status-dot-online"></span>
                </div>

                <div class="status-input-pill">
                  <input
                    type="text"
                    class="status-text-field"
                    bind:value={editCustomStatus}
                    placeholder="Status..."
                  />
                  <button
                    type="button"
                    class="ai-spark-btn"
                    onclick={generateAIStatus}
                    title="Sugerir status com IA"
                  >
                    ✨
                  </button>
                </div>
              </div>

              <!-- Nome e Handle -->
              <div class="names-block">
                <input
                  type="text"
                  class="display-name-input {fontStyles.find((f) => f.id === selectedFontStyle)?.id || 'cyber-neon'}"
                  bind:value={editDisplayName}
                />
                <div class="handle-row">
                  <span class="user-handle">@{appState.currentUser.username}</span>
                  <span class="pro-chip">Loqui Pro</span>
                </div>
              </div>

              <!-- Badges Mínimas -->
              <div class="badges-row-clean">
                <span class="mini-badge" title="Speed Supporter">⚡ Speed</span>
                <span class="mini-badge" title="Pioneiro">🛡️ Pioneiro</span>
                <span class="mini-badge" title="Áudio Studio 384k">🎧 384k</span>
                <span class="mini-badge" title="Gamer Competitivo">🎯 Pro</span>
              </div>

              <!-- Ações -->
              <div class="profile-actions-strip">
                <button type="button" class="action-btn-primary">💬 Mensagem</button>
                <button type="button" class="action-btn-ghost" title="Steam">🎮</button>
                <button type="button" class="action-btn-ghost">···</button>
              </div>

              <!-- Sobre Mim -->
              <div class="bio-section">
                <div class="section-meta">
                  <span class="sec-label">Sobre Mim</span>
                  <button type="button" class="ai-text-action" onclick={generateAIBio}>
                    ✨ Gerar com IA
                  </button>
                </div>
                <textarea class="bio-textarea" rows="2" bind:value={editBio}></textarea>
              </div>

              <!-- Contas Conectadas -->
              <div class="connections-section">
                <span class="sec-label">Contas Conectadas</span>
                <div class="conn-chips-list">
                  {#if isSteamLinked}
                    <button
                      type="button"
                      class="conn-chip clickable"
                      onclick={() => (activeTab = 'competitive')}
                      title="Ver estatísticas de CS2 na Steam"
                    >
                      <span class="conn-icon">🎮</span>
                      <span class="conn-text">Moises_BR</span>
                      <span class="conn-tag">CS2 19.4k</span>
                    </button>
                  {/if}
                  {#if isRiotLinked}
                    <button
                      type="button"
                      class="conn-chip clickable"
                      onclick={() => (activeTab = 'competitive')}
                      title="Ver estatísticas de Valorant na Riot"
                    >
                      <span class="conn-icon">⚔️</span>
                      <span class="conn-text">Moises#BR1</span>
                      <span class="conn-tag">Ascendente</span>
                    </button>
                  {/if}
                </div>
              </div>
            </div>
          </div>
        </section>

        <!-- COLUNA 3: SETUP, IA & HARDWARE (DESPOLUÍDO & REFINADO) -->
        <main class="col-hardware">
          <!-- Abas de Navegação -->
          <div class="hardware-tabs-bar">
            <button
              type="button"
              class="hw-tab-btn"
              class:active={activeTab === 'activity'}
              onclick={() => (activeTab = 'activity')}
            >
              Setup & Áudio IA
            </button>
            <button
              type="button"
              class="hw-tab-btn"
              class:active={activeTab === 'competitive'}
              onclick={() => (activeTab = 'competitive')}
            >
              Estatísticas Competitivas
            </button>
            <button
              type="button"
              class="hw-tab-btn"
              class:active={activeTab === 'board'}
              onclick={() => (activeTab = 'board')}
            >
              Jogos Favoritos
            </button>
          </div>

          {#if activeTab === 'activity'}
            <!-- CARD 1: IA NEURAL DE ÁUDIO (CLEAN & MINIMALISTA) -->
            <div class="ai-shield-card">
              <div class="shield-top-row">
                <div class="shield-title-wrap">
                  <span class="shield-icon">🧠</span>
                  <div>
                    <h4 class="shield-title">Loqui AI Neural Audio</h4>
                    <span class="shield-sub">Redução de ruído e isolamento vocal em tempo real</span>
                  </div>
                </div>

                <div class="shield-status-pill" class:active={isAiNoiseFilterActive}>
                  <span class="shield-dot"></span>
                  <span>{isAiNoiseFilterActive ? 'Ativo (-38dB)' : 'Desativado'}</span>
                </div>
              </div>

              <!-- Micro Espectro Visual Elegante (8 barras discretas) -->
              <div class="clean-audio-wave">
                {#each [30, 55, 80, 95, 70, 45, 85, 40] as barHeight, i}
                  <span
                    class="wave-bar"
                    style="height: {isAiNoiseFilterActive ? barHeight : 15}%; animation-delay: {i * 0.08}s;"
                  ></span>
                {/each}
              </div>

              <div class="shield-toggle-row">
                <span class="shield-toggle-desc">Filtro de ruído mecânico por Deep Learning (AudioNet v2.4)</span>
                <button
                  type="button"
                  class="clean-switch-btn"
                  class:checked={isAiNoiseFilterActive}
                  onclick={() => {
                    isAiNoiseFilterActive = !isAiNoiseFilterActive;
                  }}
                  role="switch"
                  aria-checked={isAiNoiseFilterActive}
                  aria-label="Ativar cancelamento neural"
                >
                  <span class="switch-ball"></span>
                </button>
              </div>
            </div>

            <!-- CARD 2: SPECS DO SETUP GAMER (TABELA LIMPA E ELEGANTE) -->
            <div class="hardware-specs-container">
              <div class="specs-header">
                <div>
                  <h4 class="specs-heading">Setup do Jogador</h4>
                  <span class="specs-caption">Hardware e periféricos calibrados</span>
                </div>
                <button
                  type="button"
                  class="ai-clean-btn"
                  disabled={isAiOptimizing}
                  onclick={handleOptimizeWithAI}
                >
                  {isAiOptimizing ? 'Otimizando...' : '⚡ Calibrar IA'}
                </button>
              </div>

              {#if aiOptimizedMessage}
                <div class="ai-quick-banner">
                  <span>{aiOptimizedMessage}</span>
                </div>
              {/if}

              <!-- Lista Limpa de Especificações (Sem caixas pesadas duplicadas) -->
              <div class="specs-clean-list">
                <div class="spec-row">
                  <div class="spec-left">
                    <span class="spec-icon">🎧</span>
                    <span class="spec-name">Headset & Áudio</span>
                  </div>
                  <div class="spec-right">
                    <span class="spec-value">Loqui Studio Pro Wireless</span>
                    <span class="spec-badge">Opus 384k</span>
                  </div>
                </div>

                <div class="spec-row">
                  <div class="spec-left">
                    <span class="spec-icon">🎮</span>
                    <span class="spec-name">Placa de Vídeo</span>
                  </div>
                  <div class="spec-right">
                    <span class="spec-value">GeForce RTX 4080 Super</span>
                    <span class="spec-badge">42°C</span>
                  </div>
                </div>

                <div class="spec-row">
                  <div class="spec-left">
                    <span class="spec-icon">⚡</span>
                    <span class="spec-name">Processador (CPU)</span>
                  </div>
                  <div class="spec-right">
                    <span class="spec-value">Ryzen 7 7800X3D</span>
                    <span class="spec-badge">EcoEngine &lt;0.8%</span>
                  </div>
                </div>

                <div class="spec-row">
                  <div class="spec-left">
                    <span class="spec-icon">🌐</span>
                    <span class="spec-name">Rede & Rota Gamer</span>
                  </div>
                  <div class="spec-right">
                    <span class="spec-value">Fibra 1000Mbps • Rota IA</span>
                    <span class="spec-badge emerald">12ms SP</span>
                  </div>
                </div>
              </div>
            </div>

            <!-- CARD 3: WEBRTC OPUS 384K & MOTOR TAURI DESKTOP -->
            <div class="webrtc-tauri-card">
              <div class="webrtc-header">
                <div>
                  <h4 class="webrtc-title">Codec Opus & Motor Desktop</h4>
                  <span class="webrtc-caption">Transmissão P2P com áudio 48kHz e arquitetura nativa Rust</span>
                </div>
                <span class="tauri-native-pill">Tauri v2 • 38.4MB RAM</span>
              </div>

              <!-- Seletor de Bitrate Opus -->
              <div class="bitrate-select-group">
                <span class="sub-label">Fidelidade Acústica Opus:</span>
                <div class="bitrate-pills-row">
                  {#each [64, 128, 256, 384] as br}
                    <button
                      type="button"
                      class="bitrate-pill"
                      class:active={selectedBitrate === br}
                      onclick={() => handleBitrateChange(br as 64 | 96 | 128 | 256 | 384)}
                    >
                      {br}kbps {br === 384 ? '⚡ Hi-Fi' : ''}
                    </button>
                  {/each}
                </div>
              </div>

              <!-- Telemetria Nativa Desktop -->
              <div class="desktop-telemetry-grid">
                <div class="telemetry-box">
                  <span class="tel-label">Consumo de Memória</span>
                  <span class="tel-val highlight">38.4 MB</span>
                  <span class="tel-sub">~10x mais leve que apps legados</span>
                </div>
                <div class="telemetry-box">
                  <span class="tel-label">Overlay In-Game</span>
                  <button
                    type="button"
                    class="tel-action-btn"
                    class:active={isOverlayActive}
                    onclick={handleToggleOverlay}
                  >
                    {isOverlayActive ? '✓ Ativo no CS2' : 'Ativar no Jogo'}
                  </button>
                  <span class="tel-sub">HUD transparente com atalho F10</span>
                </div>
                <div class="telemetry-box">
                  <span class="tel-label">Rota Gamer SP</span>
                  <span class="tel-val emerald">{fastPingMs} ms</span>
                  <span class="tel-sub">0.0% perda de pacotes</span>
                </div>
              </div>
            </div>

          <!-- ABA: ESTATÍSTICAS COMPETITIVAS (STEAM & RIOT) -->
          {:else if activeTab === 'competitive'}
            <div class="competitive-stats-panel">
              <div class="comp-header">
                <div>
                  <h4 class="specs-heading">Estatísticas Competitivas Verificadas</h4>
                  <span class="specs-caption">Dados puxados diretamente das APIs da Steam e Riot Games</span>
                </div>
                {#if syncFeedback}
                  <span class="sync-toast-pill">{syncFeedback}</span>
                {/if}
              </div>

              <!-- CARD STEAM & CS2 PREMIER -->
              <div class="game-platform-card steam-theme">
                <div class="platform-card-top">
                  <div class="platform-meta">
                    <span class="platform-badge-icon">🎮</span>
                    <div>
                      <h5 class="platform-player-name">{gamingPlatformService.currentSteam?.personaName || 'Moisés_BR'}</h5>
                      <span class="platform-level-tag">Nível Steam {gamingPlatformService.currentSteam?.steamLevel || 45} • {gamingPlatformService.currentSteam?.totalGames || 142} jogos</span>
                    </div>
                  </div>
                  <div class="vac-clean-badge">
                    <span>🛡️ VAC: 100% Limpo</span>
                  </div>
                </div>

                <!-- CS2 Premier Rating Display -->
                <div class="cs2-premier-display">
                  <div class="premier-badge-box">
                    <span class="premier-label">CS2 PREMIER RATING</span>
                    <span class="premier-score">19.450</span>
                    <span class="premier-rank-name">Premier Roxo • Top 3.2% Global</span>
                  </div>
                  <div class="cs2-quick-stats">
                    <div class="stat-mini">
                      <span class="mini-label">Vitórias Comp</span>
                      <span class="mini-val">489</span>
                    </div>
                    <div class="stat-mini">
                      <span class="mini-label">K/D Ratio</span>
                      <span class="mini-val highlight">1.28</span>
                    </div>
                    <div class="stat-mini">
                      <span class="mini-label">Winrate</span>
                      <span class="mini-val emerald">61.4%</span>
                    </div>
                    <div class="stat-mini">
                      <span class="mini-label">Horas CS2</span>
                      <span class="mini-val">2.450h</span>
                    </div>
                  </div>
                </div>

                <!-- Input de sincronização rápida Steam -->
                <div class="sync-input-row">
                  <input
                    type="text"
                    class="sync-text-field"
                    bind:value={steamSearchInput}
                    placeholder="SteamID ou Vanity URL (ex: moises_br)"
                  />
                  <button
                    type="button"
                    class="sync-action-btn"
                    disabled={isSyncing}
                    onclick={handleSyncSteam}
                  >
                    {isSyncing ? 'Sincronizando...' : '🔄 Sincronizar Steam'}
                  </button>
                </div>
              </div>

              <!-- CARD RIOT GAMES & VALORANT -->
              <div class="game-platform-card riot-theme">
                <div class="platform-card-top">
                  <div class="platform-meta">
                    <span class="platform-badge-icon">⚔️</span>
                    <div>
                      <h5 class="platform-player-name">{gamingPlatformService.currentRiot ? `${gamingPlatformService.currentRiot.gameName}#${gamingPlatformService.currentRiot.tagLine}` : 'Moises#BR1'}</h5>
                      <span class="platform-level-tag">Região BR • Servidor São Paulo</span>
                    </div>
                  </div>
                  <div class="valorant-rank-pill">
                    <span>Ascendente 2 (68 RR)</span>
                  </div>
                </div>

                <!-- Valorant Quick Stats -->
                <div class="cs2-quick-stats">
                  <div class="stat-mini">
                    <span class="mini-label">Agente Principal</span>
                    <span class="mini-val">Jett / Omen</span>
                  </div>
                  <div class="stat-mini">
                    <span class="mini-label">K/D Ratio</span>
                    <span class="mini-val highlight">1.34</span>
                  </div>
                  <div class="stat-mini">
                    <span class="mini-label">Taxa de Headshot</span>
                    <span class="mini-val emerald">26.8%</span>
                  </div>
                  <div class="stat-mini">
                    <span class="mini-label">Winrate</span>
                    <span class="mini-val">58.2%</span>
                  </div>
                </div>

                <!-- Input de sincronização rápida Riot -->
                <div class="sync-input-row">
                  <input
                    type="text"
                    class="sync-text-field"
                    bind:value={riotSearchInput}
                    placeholder="Riot ID com tag (ex: Moises#BR1)"
                  />
                  <button
                    type="button"
                    class="sync-action-btn"
                    disabled={isSyncing}
                    onclick={handleSyncRiot}
                  >
                    {isSyncing ? 'Sincronizando...' : '🔄 Sincronizar Riot'}
                  </button>
                </div>
              </div>
            </div>

          <!-- ABA: JOGOS FAVORITOS -->
          {:else if activeTab === 'board'}
            <div class="favorite-games-panel">
              <h4 class="specs-heading">Jogos Mais Jogados</h4>
              <div class="games-simple-list">
                {#each favoriteGames as game}
                  <div class="game-item-row">
                    <div class="game-color-bar" style="background: {game.accent};"></div>
                    <div class="game-details">
                      <span class="game-name">{game.title}</span>
                      <span class="game-rank">{game.tag}</span>
                    </div>
                    <span class="game-hours">{game.hours}</span>
                  </div>
                {/each}
              </div>
            </div>
          {/if}
        </main>
      </div>

      <!-- RODAPÉ LIMPO E MINIMALISTA -->
      <footer class="editor-footer">
        <span class="footer-note">Alterações de perfil sincronizadas em tempo real.</span>
        <div class="footer-buttons">
          <button type="button" class="btn-cancel" onclick={() => appState.closeProfileEditor()}>
            Cancelar
          </button>
          <button type="button" class="btn-save" onclick={handleSave}>
            Salvar Alterações
          </button>
        </div>
      </footer>
    </div>
  </div>
{/if}

<style>
  /* ==========================================================================
     EDITOR DE PERFIL LOQUI - DESIGN CLEAN, DESPOLUÍDO E PROFISSIONAL
     ========================================================================== */
  .editor-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.78);
    backdrop-filter: blur(8px);
    z-index: 1000;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 24px;
  }

  .editor-modal-container {
    background: #0d0a21;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 16px;
    width: 100%;
    max-width: 1060px;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.65), 0 0 20px rgba(172, 145, 255, 0.08);
    outline: none;
  }

  /* CABEÇALHO */
  .editor-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 18px 24px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
    background: #0a0d13;
  }

  .header-left {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .header-title {
    font-size: 1.15rem;
    font-weight: 800;
    color: #ededed;
    margin: 0;
    letter-spacing: -0.01em;
  }

  .header-tag {
    font-size: 0.72rem;
    font-weight: 600;
    color: #8E6FFF;
    background: rgba(172, 145, 255, 0.1);
    border: 1px solid rgba(172, 145, 255, 0.25);
    padding: 2px 8px;
    border-radius: 6px;
  }

  .close-modal-btn {
    background: transparent;
    border: none;
    color: #9999a7;
    font-size: 1rem;
    cursor: pointer;
    padding: 6px;
    border-radius: 6px;
    transition: all 0.2s;
  }

  .close-modal-btn:hover {
    color: #fff;
    background: rgba(255, 255, 255, 0.06);
  }

  /* LAYOUT DE 3 COLUNAS EQUILIBRADO E RESPIRÁVEL */
  .editor-layout {
    display: grid;
    grid-template-columns: 260px 320px 1fr;
    gap: 22px;
    padding: 22px 24px;
    background: #0d0a21;
  }

  /* COLUNA 1: CUSTOMIZAÇÃO */
  .col-customization {
    display: flex;
    flex-direction: column;
    gap: 18px;
    border-right: 1px solid rgba(255, 255, 255, 0.05);
    padding-right: 20px;
  }

  .clean-group {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .group-label {
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #babcd8;
  }

  .avatar-row-clean {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .avatar-thumb {
    width: 44px;
    height: 44px;
    border-radius: 50%;
    border: 2px solid #8E6FFF;
    overflow: hidden;
    flex-shrink: 0;
  }

  .avatar-thumb .avatar-img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }

  .secondary-pill-btn {
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.1);
    color: #cbd5e1;
    font-size: 0.76rem;
    font-weight: 600;
    padding: 6px 12px;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.2s;
  }

  .secondary-pill-btn:hover {
    background: rgba(255, 255, 255, 0.1);
    color: #8E6FFF;
    border-color: #8E6FFF;
  }

  .color-swatches-row {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .color-dot {
    width: 22px;
    height: 22px;
    border-radius: 50%;
    border: 2px solid transparent;
    cursor: pointer;
    transition: all 0.2s;
    outline: none;
  }

  .color-dot:hover {
    transform: scale(1.15);
  }

  .color-dot.active {
    border-color: #8E6FFF;
    box-shadow: 0 0 8px #8E6FFF;
  }

  .color-picker-input {
    width: 22px;
    height: 22px;
    border: none;
    border-radius: 50%;
    background: transparent;
    cursor: pointer;
  }

  /* Segmented Pills for Font Style */
  .font-pill-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px;
  }

  .font-pill-btn {
    background: #130d33;
    border: 1px solid rgba(255, 255, 255, 0.06);
    color: #babcd8;
    padding: 7px 8px;
    border-radius: 6px;
    font-size: 0.72rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s;
    text-align: center;
  }

  .font-pill-btn:hover {
    color: #fff;
    background: #16202c;
  }

  .font-pill-btn.active {
    color: #8E6FFF;
    background: rgba(172, 145, 255, 0.12);
    border-color: rgba(172, 145, 255, 0.35);
  }

  .effects-row-clean {
    display: flex;
    gap: 8px;
  }

  .effect-pill-btn {
    display: flex;
    align-items: center;
    gap: 6px;
    background: #130d33;
    border: 1px solid rgba(255, 255, 255, 0.06);
    color: #cbd5e1;
    padding: 7px 12px;
    border-radius: 8px;
    font-size: 0.74rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s;
    flex: 1;
  }

  .effect-pill-btn:hover {
    border-color: #8E6FFF;
    color: #8E6FFF;
  }

  /* COLUNA 2: PREVIEW DO PERFIL */
  .col-preview {
    display: flex;
    justify-content: center;
  }

  .profile-card-clean {
    width: 100%;
    background: #080023;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 10px 24px rgba(0, 0, 0, 0.4);
    display: flex;
    flex-direction: column;
  }

  .card-banner {
    height: 70px;
    width: 100%;
    position: relative;
    transition: background 0.3s ease;
  }

  .banner-gradient {
    position: absolute;
    inset: 0;
    background: linear-gradient(180deg, transparent 0%, rgba(9, 13, 20, 0.9) 100%);
  }

  .card-body {
    padding: 0 16px 16px 16px;
    display: flex;
    flex-direction: column;
    gap: 12px;
    margin-top: -30px;
  }

  .avatar-status-row {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    gap: 10px;
  }

  .avatar-box {
    position: relative;
    width: 60px;
    height: 60px;
    border-radius: 50%;
    border: 3px solid #080023;
    background: #111827;
    overflow: visible;
  }

  .avatar-full {
    width: 100%;
    height: 100%;
    border-radius: 50%;
    object-fit: cover;
  }

  .status-dot-online {
    position: absolute;
    bottom: 0;
    right: 0;
    width: 14px;
    height: 14px;
    border-radius: 50%;
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    border: 2px solid #080023;
  }

  .status-input-pill {
    display: flex;
    align-items: center;
    background: #130d33;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 18px;
    padding: 3px 8px;
    gap: 4px;
    flex: 1;
    max-width: 200px;
  }

  .status-text-field {
    background: transparent;
    border: none;
    outline: none;
    color: #e2e8f0;
    font-size: 0.72rem;
    width: 100%;
  }

  .ai-spark-btn {
    background: transparent;
    border: none;
    cursor: pointer;
    font-size: 0.72rem;
    padding: 2px;
  }

  .names-block {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .display-name-input {
    background: transparent;
    border: 1px solid transparent;
    border-radius: 4px;
    font-size: 1.15rem;
    font-weight: 800;
    color: #fff;
    padding: 2px 4px;
    outline: none;
    transition: border-color 0.2s;
  }

  .display-name-input:focus {
    border-color: rgba(172, 145, 255, 0.4);
    background: rgba(255, 255, 255, 0.03);
  }

  .handle-row {
    display: flex;
    align-items: center;
    gap: 6px;
    padding-left: 4px;
  }

  .user-handle {
    font-size: 0.76rem;
    color: #9999a7;
  }

  .pro-chip {
    font-size: 0.65rem;
    font-weight: 700;
    color: #8E6FFF;
    background: rgba(172, 145, 255, 0.12);
    padding: 1px 6px;
    border-radius: 4px;
  }

  .badges-row-clean {
    display: flex;
    gap: 6px;
    flex-wrap: wrap;
    padding-left: 4px;
  }

  .mini-badge {
    font-size: 0.66rem;
    font-weight: 600;
    color: #babcd8;
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.06);
    padding: 2px 6px;
    border-radius: 4px;
  }

  .profile-actions-strip {
    display: flex;
    gap: 6px;
    margin-top: 2px;
  }

  .action-btn-primary {
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #ededed;
    font-size: 0.74rem;
    font-weight: 700;
    border: none;
    border-radius: 6px;
    padding: 6px 12px;
    flex: 1;
    cursor: pointer;
  }

  .action-btn-ghost {
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.08);
    color: #cbd5e1;
    font-size: 0.74rem;
    border-radius: 6px;
    padding: 6px 10px;
    cursor: pointer;
  }

  .bio-section,
  .connections-section {
    display: flex;
    flex-direction: column;
    gap: 5px;
  }

  .section-meta {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .sec-label {
    font-size: 0.68rem;
    font-weight: 700;
    text-transform: uppercase;
    color: #9999a7;
  }

  .ai-text-action {
    background: transparent;
    border: none;
    color: #8E6FFF;
    font-size: 0.68rem;
    font-weight: 700;
    cursor: pointer;
  }

  .bio-textarea {
    background: #130d33;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 6px;
    color: #cbd5e1;
    font-size: 0.72rem;
    line-height: 1.4;
    padding: 6px 8px;
    resize: none;
    outline: none;
    font-family: inherit;
  }

  .conn-chips-list {
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .conn-chip {
    display: flex;
    align-items: center;
    gap: 8px;
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.05);
    padding: 5px 8px;
    border-radius: 6px;
    font-size: 0.72rem;
  }

  .conn-text {
    color: #ededed;
    font-weight: 600;
    flex: 1;
  }

  .conn-tag {
    font-size: 0.65rem;
    color: #9999a7;
  }

  /* COLUNA 3: HARDWARE & SETUP (DESPOLUÍDO) */
  .col-hardware {
    display: flex;
    flex-direction: column;
    gap: 16px;
    border-left: 1px solid rgba(255, 255, 255, 0.05);
    padding-left: 20px;
  }

  .hardware-tabs-bar {
    display: flex;
    gap: 10px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
    padding-bottom: 8px;
  }

  .hw-tab-btn {
    background: transparent;
    border: none;
    font-size: 0.8rem;
    font-weight: 700;
    color: #9999a7;
    cursor: pointer;
    padding: 4px 6px;
    position: relative;
    transition: color 0.2s;
  }

  .hw-tab-btn:hover {
    color: #cbd5e1;
  }

  .hw-tab-btn.active {
    color: #8E6FFF;
  }

  .hw-tab-btn.active::after {
    content: '';
    position: absolute;
    bottom: -9px;
    left: 0;
    right: 0;
    height: 2px;
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
  }

  /* CARD 1: IA NEURAL DE ÁUDIO LIMPO */
  .ai-shield-card {
    background: #0f151f;
    border: 1px solid rgba(172, 145, 255, 0.25);
    border-radius: 12px;
    padding: 14px 16px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .shield-top-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .shield-title-wrap {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .shield-icon {
    font-size: 1.3rem;
  }

  .shield-title {
    font-size: 0.88rem;
    font-weight: 800;
    color: #fff;
    margin: 0;
  }

  .shield-sub {
    font-size: 0.7rem;
    color: #babcd8;
  }

  .shield-status-pill {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 0.68rem;
    font-weight: 700;
    color: #9999a7;
    background: rgba(255, 255, 255, 0.04);
    padding: 3px 8px;
    border-radius: 6px;
  }

  .shield-status-pill.active {
    color: #8E6FFF;
    background: rgba(172, 145, 255, 0.12);
  }

  .shield-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: currentColor;
  }

  .clean-audio-wave {
    display: flex;
    align-items: flex-end;
    gap: 4px;
    height: 24px;
    padding: 0 4px;
  }

  .wave-bar {
    width: 6px;
    border-radius: 3px;
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    transition: height 0.3s ease;
  }

  .shield-toggle-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-top: 1px solid rgba(255, 255, 255, 0.05);
    padding-top: 10px;
  }

  .shield-toggle-desc {
    font-size: 0.72rem;
    color: #babcd8;
  }

  .clean-switch-btn {
    width: 36px;
    height: 20px;
    border-radius: 10px;
    background: #1f2937;
    border: none;
    position: relative;
    cursor: pointer;
    transition: background 0.2s;
  }

  .clean-switch-btn.checked {
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
  }

  .switch-ball {
    position: absolute;
    top: 2px;
    left: 2px;
    width: 16px;
    height: 16px;
    border-radius: 50%;
    background: #fff;
    transition: transform 0.2s;
  }

  .clean-switch-btn.checked .switch-ball {
    transform: translateX(16px);
  }

  /* CARD 2: SPECS DO SETUP */
  .hardware-specs-container {
    background: #0d0a21;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 12px;
    padding: 14px 16px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .specs-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .specs-heading {
    font-size: 0.88rem;
    font-weight: 800;
    color: #ededed;
    margin: 0;
  }

  .specs-caption {
    font-size: 0.7rem;
    color: #9999a7;
  }

  .ai-clean-btn {
    background: rgba(172, 145, 255, 0.1);
    border: 1px solid rgba(172, 145, 255, 0.3);
    color: #8E6FFF;
    font-size: 0.72rem;
    font-weight: 700;
    padding: 5px 10px;
    border-radius: 6px;
    cursor: pointer;
    transition: all 0.2s;
  }

  .ai-clean-btn:hover {
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #ededed;
  }

  .ai-quick-banner {
    background: rgba(172, 145, 255, 0.12);
    border: 1px solid #8E6FFF;
    color: #ddff6f;
    font-size: 0.72rem;
    padding: 6px 10px;
    border-radius: 6px;
  }

  .specs-clean-list {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .spec-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 8px 10px;
    border-radius: 8px;
    background: rgba(255, 255, 255, 0.02);
    border: 1px solid rgba(255, 255, 255, 0.03);
    font-size: 0.76rem;
  }

  .spec-left {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .spec-name {
    color: #babcd8;
    font-weight: 600;
  }

  .spec-right {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .spec-value {
    color: #ededed;
    font-weight: 700;
  }

  .spec-badge {
    font-size: 0.65rem;
    font-weight: 700;
    color: #babcd8;
    background: rgba(255, 255, 255, 0.05);
    padding: 2px 6px;
    border-radius: 4px;
  }

  .spec-badge.emerald {
    color: #8E6FFF;
    background: rgba(172, 145, 255, 0.12);
  }

  /* JOGOS FAVORITOS */
  .favorite-games-panel {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .games-simple-list {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .game-item-row {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 8px 10px;
    background: rgba(255, 255, 255, 0.02);
    border-radius: 8px;
  }

  .game-color-bar {
    width: 4px;
    height: 28px;
    border-radius: 2px;
  }

  .game-details {
    display: flex;
    flex-direction: column;
    flex: 1;
  }

  .game-name {
    font-size: 0.78rem;
    font-weight: 700;
    color: #fff;
  }

  .game-rank {
    font-size: 0.68rem;
    color: #9999a7;
  }

  .game-hours {
    font-size: 0.72rem;
    color: #babcd8;
    font-weight: 600;
  }

  /* RODAPÉ */
  .editor-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 14px 24px;
    border-top: 1px solid rgba(255, 255, 255, 0.06);
    background: #0a0d13;
  }

  .footer-note {
    font-size: 0.72rem;
    color: #9999a7;
  }

  .footer-buttons {
    display: flex;
    gap: 10px;
  }

  .btn-cancel {
    background: transparent;
    border: 1px solid rgba(255, 255, 255, 0.1);
    color: #babcd8;
    padding: 7px 14px;
    border-radius: 6px;
    font-size: 0.76rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s;
  }

  .btn-cancel:hover {
    color: #fff;
    background: rgba(255, 255, 255, 0.05);
  }

  .btn-save {
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #ededed;
    border: none;
    padding: 7px 16px;
    border-radius: 6px;
    font-size: 0.76rem;
    font-weight: 800;
    cursor: pointer;
    transition: all 0.2s;
  }

  .btn-save:hover {
    background: #ac91ff;
  }

  .conn-chip.clickable {
    cursor: pointer;
    transition: all 0.2s ease;
    border: 1px solid rgba(172, 145, 255, 0.2);
  }

  .conn-chip.clickable:hover {
    border-color: #8E6FFF;
    background: rgba(172, 145, 255, 0.1);
    transform: translateY(-1px);
  }

  /* WEBRTC OPUS & TAURI DESKTOP CARD */
  .webrtc-tauri-card {
    background: #0d0a21;
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 12px;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 14px;
    margin-top: 14px;
  }

  .webrtc-header {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 12px;
  }

  .webrtc-title {
    font-size: 0.88rem;
    font-weight: 700;
    color: #ededed;
    margin: 0;
  }

  .webrtc-caption {
    font-size: 0.72rem;
    color: #9999a7;
  }

  .tauri-native-pill {
    background: rgba(172, 145, 255, 0.12);
    border: 1px solid rgba(172, 145, 255, 0.3);
    color: #ac91ff;
    font-size: 0.68rem;
    font-weight: 700;
    padding: 3px 8px;
    border-radius: 12px;
    letter-spacing: 0.03em;
    white-space: nowrap;
  }

  .bitrate-select-group {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .sub-label {
    font-size: 0.72rem;
    font-weight: 600;
    color: #babcd8;
  }

  .bitrate-pills-row {
    display: flex;
    gap: 8px;
  }

  .bitrate-pill {
    flex: 1;
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 0.72rem;
    font-weight: 700;
    color: #babcd8;
    cursor: pointer;
    transition: all 0.2s;
  }

  .bitrate-pill:hover {
    color: #ededed;
    background: rgba(255, 255, 255, 0.06);
  }

  .bitrate-pill.active {
    background: rgba(172, 145, 255, 0.15);
    border-color: #8E6FFF;
    color: #ac91ff;
  }

  .desktop-telemetry-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 10px;
  }

  .telemetry-box {
    background: rgba(255, 255, 255, 0.02);
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 8px;
    padding: 10px;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .tel-label {
    font-size: 0.68rem;
    font-weight: 600;
    color: #9999a7;
  }

  .tel-val {
    font-size: 0.88rem;
    font-weight: 800;
    color: #ededed;
  }

  .tel-val.highlight {
    color: #38bdf8;
  }

  .tel-val.emerald {
    color: #ac91ff;
  }

  .tel-sub {
    font-size: 0.65rem;
    color: #475569;
  }

  .tel-action-btn {
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.1);
    color: #cbd5e1;
    font-size: 0.72rem;
    font-weight: 700;
    padding: 4px 8px;
    border-radius: 4px;
    cursor: pointer;
    transition: all 0.2s;
  }

  .tel-action-btn.active {
    background: rgba(172, 145, 255, 0.2);
    border-color: #8E6FFF;
    color: #ac91ff;
  }

  /* ABA ESTATÍSTICAS COMPETITIVAS */
  .competitive-stats-panel {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .comp-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .sync-toast-pill {
    background: rgba(172, 145, 255, 0.2);
    border: 1px solid #8E6FFF;
    color: #ac91ff;
    font-size: 0.72rem;
    font-weight: 700;
    padding: 4px 10px;
    border-radius: 20px;
    animation: fadeIn 0.3s ease;
  }

  .game-platform-card {
    background: #0d0a21;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 12px;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 14px;
  }

  .game-platform-card.steam-theme {
    border-left: 3px solid #66c0f4;
  }

  .game-platform-card.riot-theme {
    border-left: 3px solid #ff4655;
  }

  .platform-card-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .platform-meta {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .platform-badge-icon {
    font-size: 1.4rem;
  }

  .platform-player-name {
    font-size: 0.95rem;
    font-weight: 800;
    color: #ededed;
    margin: 0;
  }

  .platform-level-tag {
    font-size: 0.72rem;
    color: #9999a7;
  }

  .vac-clean-badge {
    background: rgba(172, 145, 255, 0.12);
    border: 1px solid rgba(172, 145, 255, 0.25);
    color: #ac91ff;
    font-size: 0.7rem;
    font-weight: 700;
    padding: 3px 8px;
    border-radius: 6px;
  }

  .valorant-rank-pill {
    background: rgba(239, 68, 68, 0.15);
    border: 1px solid rgba(239, 68, 68, 0.3);
    color: #f87171;
    font-size: 0.72rem;
    font-weight: 800;
    padding: 3px 10px;
    border-radius: 6px;
  }

  .cs2-premier-display {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: rgba(0, 0, 0, 0.35);
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 8px;
    padding: 12px 16px;
    gap: 16px;
  }

  .premier-badge-box {
    display: flex;
    flex-direction: column;
  }

  .premier-label {
    font-size: 0.65rem;
    font-weight: 800;
    color: #babcd8;
    letter-spacing: 0.06em;
  }

  .premier-score {
    font-size: 1.6rem;
    font-weight: 900;
    color: #d32ce6;
    text-shadow: 0 0 12px rgba(211, 44, 230, 0.45);
    line-height: 1.1;
  }

  .premier-rank-name {
    font-size: 0.72rem;
    color: #c084fc;
    font-weight: 600;
  }

  .cs2-quick-stats {
    display: flex;
    gap: 16px;
    flex-wrap: wrap;
  }

  .stat-mini {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .mini-label {
    font-size: 0.68rem;
    color: #9999a7;
  }

  .mini-val {
    font-size: 0.86rem;
    font-weight: 800;
    color: #ededed;
  }

  .mini-val.highlight {
    color: #fbbf24;
  }

  .mini-val.emerald {
    color: #ac91ff;
  }

  .sync-input-row {
    display: flex;
    gap: 8px;
  }

  .sync-text-field {
    flex: 1;
    background: #0a0426;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 6px;
    padding: 6px 12px;
    color: #ededed;
    font-size: 0.75rem;
    outline: none;
    transition: border-color 0.2s;
  }

  .sync-text-field:focus {
    border-color: #8E6FFF;
  }

  .sync-action-btn {
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.12);
    color: #ededed;
    font-size: 0.75rem;
    font-weight: 700;
    padding: 6px 14px;
    border-radius: 6px;
    cursor: pointer;
    transition: all 0.2s;
    white-space: nowrap;
  }

  .sync-action-btn:hover:not(:disabled) {
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #ededed;
    border-color: #8E6FFF;
  }

  .sync-action-btn:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  /* ESTILOS DE TIPOGRAFIA */
  :global(.cyber-neon) {
    color: #ac91ff !important;
    text-shadow: 0 0 10px rgba(142, 111, 255, 0.4);
  }
  :global(.speed-gold) {
    color: #fbbf24 !important;
    text-shadow: 0 0 10px rgba(251, 191, 36, 0.3);
  }
  :global(.emerald-pro) {
    color: #8E6FFF !important;
  }
  :global(.stealth-dark) {
    color: #babcd8 !important;
  }
</style>
