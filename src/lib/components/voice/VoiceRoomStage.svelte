<script lang="ts">
  import { appState } from '../../services/app-state.svelte';

  let textMessageInput = $state('');
  let showLeaveButton = $state(false);

  // Estados da Barra Inferior Flutuante (Gaming Voice Bottom Dock - Imagens 1 a 5)
  let activeMenu = $state<'none' | 'audio' | 'activities' | 'soundboard' | 'more'>('none');
  let isCameraActive = $state(false);
  let isFullscreen = $state(false);
  let isGridView = $state(true);
  let showMyCamera = $state(true);
  let showNonVideo = $state(true);
  let showNewMsgPreviews = $state(true);

  let inputVolume = $state(85);
  let outputVolume = $state(100);
  let lastPlayedSound = $state<string | null>(null);

  const SUGGESTED_ACTIVITIES = [
    { id: 'bloxd', name: 'bloxd.io', bg: 'linear-gradient(135deg, #10b981, #065f46)', tag: 'Game', icon: '🎮' },
    { id: 'odysse', name: 'HE ODYSSE', bg: 'linear-gradient(135deg, #f59e0b, #78350f)', tag: 'RPG', icon: '⚔️' },
    { id: 'dragonwilds', name: 'RUNESCAPE', bg: 'linear-gradient(135deg, #3b82f6, #1e3a8a)', tag: 'MMO', icon: '🐉' },
    { id: 'resident', name: 'RESIDENT EVIL', bg: 'linear-gradient(135deg, #ef4444, #7f1d1d)', tag: 'Horror', icon: '🧟' },
    { id: 'street', name: 'STREET FIGHTER', bg: 'linear-gradient(135deg, #f97316, #9a3412)', tag: 'Fight', icon: '🥋' },
  ];

  const SUGGESTED_SOUNDS = [
    { id: 'droga', icon: '🚬', label: 'droga' },
    { id: 'brasil', icon: '🇧🇷', label: 'brasil' },
    { id: 'comecou', icon: '🤠', label: 'começoouu' },
    { id: 'ruim', icon: '🤪', label: 'Ruim do jeito que eu sou' },
    { id: 'nao_mato', icon: '😎', label: 'nao mato porra nenhuma' },
    { id: 'tomar_no_cu', icon: '😂', label: 'Tem que tomar no cu' },
  ];

  function toggleMenu(menu: 'audio' | 'activities' | 'soundboard' | 'more') {
    activeMenu = activeMenu === menu ? 'none' : menu;
  }

  function closeMenus() {
    activeMenu = 'none';
  }

  function playSoundboard(soundId: string) {
    lastPlayedSound = soundId;
    setTimeout(() => {
      if (lastPlayedSound === soundId) lastPlayedSound = null;
    }, 1200);

    try {
      const AudioCtx = window.AudioContext || (window as any).webkitAudioContext;
      if (!AudioCtx) return;
      const ctx = new AudioCtx();
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(320, ctx.currentTime);
      osc.frequency.exponentialRampToValueAtTime(640, ctx.currentTime + 0.15);
      gain.gain.setValueAtTime(0.3, ctx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.01, ctx.currentTime + 0.3);
      osc.start();
      osc.stop(ctx.currentTime + 0.35);
    } catch {
      // Audio fallback
    }
  }

  function handleSendVoiceMessage() {
    const text = textMessageInput.trim();
    if (!text) return;
    appState.sendMessage(text);
    textMessageInput = '';
  }

  function handleKeydown(e: KeyboardEvent) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendVoiceMessage();
    }
  }

  function formatTime(date: Date): string {
    return new Intl.DateTimeFormat('pt-BR', {
      hour: '2-digit',
      minute: '2-digit',
    }).format(date);
  }
</script>

<div class="voice-stage-layout">
  <!-- Centro: Palco Principal de Voz & Vídeo (Voice Grid) -->
  <section class="voice-main-stage">
    <!-- Topbar do Canal de Voz com HUD Integrado Gamer -->
    <header class="voice-stage-header">
      <div class="channel-info-col">
        <!-- Trigger de Clique no Nome do Canal de Voz -->
        <button
          type="button"
          class="channel-title-clickable"
          onclick={() => (showLeaveButton = !showLeaveButton)}
          title="Clique para alternar o botão de desconectar do canal de voz"
        >
          <svg class="v-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5" />
            <path d="M15.54 8.46a5 5 0 0 1 0 7.07" />
            <path d="M19.07 4.93a10 10 0 0 1 0 14.14" />
          </svg>
          <h1 class="v-title">{appState.activeVoiceChannel?.name || 'Jogos'}</h1>
          <span class="v-badge">ARENA DE VOZ</span>
          <span class="v-chevron-hint" class:open={showLeaveButton}>▾</span>
        </button>

        {#if showLeaveButton}
          <!-- BOTÃO VERMELHO PARA SAIR DO CANAL DE VOZ (Ao clicar no nome) -->
          <button
            type="button"
            class="header-red-leave-btn"
            onclick={() => appState.leaveVoiceChannel()}
            title="Desconectar do canal de voz agora"
          >
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
              <path d="M10.68 13.31a16 16 0 0 0 3.41 2.6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7 2 2 0 0 1 1.72 2v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.42 19.42 0 0 1-3.33-2.67m-2.67-3.34a19.79 19.79 0 0 1-3.07-8.63A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91" />
              <line x1="2" y1="2" x2="22" y2="22" />
            </svg>
            <span>Desconectar</span>
          </button>
        {/if}
      </div>

      <!-- Gamer Performance Telemetry HUD (Diferencial Exclusivo Loqui) -->
      <div class="voice-telemetry-hud" title="Monitor Gamer Loqui em Tempo Real">
        <span class="hud-item fps">🎮 CS2: 240 FPS</span>
        <span class="hud-sep">•</span>
        <span class="hud-item ram">⚡ Loqui: 34 MB</span>
        <span class="hud-sep">•</span>
        <span class="hud-item ping">📡 12ms</span>
        <span class="hud-sep">•</span>
        <span class="hud-item audio-rate">🔊 48kHz HD</span>
      </div>

      <div class="voice-stage-controls">
        <!-- Botão Vermelho Permanente de Desconectar Chamada -->
        <button
          type="button"
          class="stage-ctrl-btn disconnect-call-btn"
          title="Desconectar do canal de voz"
          onclick={() => appState.leaveVoiceChannel()}
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
            <path d="M10.68 13.31a16 16 0 0 0 3.41 2.6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7 2 2 0 0 1 1.72 2v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.42 19.42 0 0 1-3.33-2.67m-2.67-3.34a19.79 19.79 0 0 1-3.07-8.63A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91" />
            <line x1="2" y1="2" x2="22" y2="22" />
          </svg>
          <span class="disconnect-label">Sair</span>
        </button>

        <button
          type="button"
          class="stage-ctrl-btn"
          title="Compartilhar Tela em 60 FPS"
          onclick={() => alert('Compartilhamento de tela ultra-rápido ativado!')}
        >
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <rect x="2" y="3" width="20" height="14" rx="2" />
            <line x1="8" y1="21" x2="16" y2="21" />
            <line x1="12" y1="17" x2="12" y2="21" />
          </svg>
        </button>

        <button
          type="button"
          class="stage-ctrl-btn"
          title="Ligar Câmera"
          onclick={() => alert('Câmera conectada')}
        >
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M23 7l-7 5 7 5V7z" />
            <rect x="1" y="5" width="15" height="14" rx="2" />
          </svg>
        </button>

        <!-- Botão para alternar Chat de Texto do Lado (Imagem 6) -->
        <button
          type="button"
          class="stage-ctrl-btn chat-toggle"
          class:active={appState.isVoiceChatOpen}
          onclick={() => appState.toggleVoiceChat()}
          title="Alternar Chat de Texto do Canal"
        >
          <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor">
            <path d="M20 2H4c-1.1 0-2 .9-2 2v18l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2z" />
          </svg>
        </button>
      </div>
    </header>

    <!-- Grid de Participantes de Voz com Radar de Áudio e Molduras Cibernéticas -->
    <div class="participants-grid">
      <!-- Participante 1: MACABRO (Falando - com Radar de Áudio Waveform) -->
      <div class="participant-card speaking-card">
        <div class="cyber-corner top-left"></div>
        <div class="cyber-corner top-right"></div>
        <div class="cyber-corner bottom-left"></div>
        <div class="cyber-corner bottom-right"></div>

        <div class="participant-avatar-container">
          <!-- Anéis de Radar de Áudio Ondulante -->
          <div class="audio-radar-ring ring-1"></div>
          <div class="audio-radar-ring ring-2"></div>

          <div class="big-avatar-ring speaking">
            <img
              src="https://api.dicebear.com/7.x/bottts/svg?seed=macabro"
              alt="MACABRO"
              class="stage-big-avatar"
            />
          </div>
        </div>

        <!-- Barras de Equalizador de Áudio em Tempo Real (Visualizador Waveform) -->
        <div class="audio-waveform-bars" title="Detectando voz em tempo real">
          <span class="wave-bar bar-1"></span>
          <span class="wave-bar bar-2"></span>
          <span class="wave-bar bar-3"></span>
          <span class="wave-bar bar-4"></span>
          <span class="wave-bar bar-5"></span>
        </div>

        <div class="participant-bottom-tag">
          <span class="user-display">MACABRO</span>
          <span class="user-role-badge skin-badge">SKIN</span>
          <span class="audio-active-dot"></span>
        </div>
      </div>

      <!-- Participante 2: Moisés (Usuário Conectado) -->
      <div class="participant-card local-user-card" class:speaking-card={appState.currentUser.isSpeaking}>
        <div class="cyber-corner top-left"></div>
        <div class="cyber-corner top-right"></div>
        <div class="cyber-corner bottom-left"></div>
        <div class="cyber-corner bottom-right"></div>

        <div class="participant-avatar-container">
          <div class="big-avatar-ring" class:speaking={appState.currentUser.isSpeaking}>
            <img
              src={appState.currentUser.avatarUrl}
              alt={appState.currentUser.displayName}
              class="stage-big-avatar user-photo"
            />
          </div>
        </div>

        {#if appState.currentUser.isSpeaking}
          <div class="audio-waveform-bars">
            <span class="wave-bar bar-1"></span>
            <span class="wave-bar bar-2"></span>
            <span class="wave-bar bar-3"></span>
            <span class="wave-bar bar-4"></span>
            <span class="wave-bar bar-5"></span>
          </div>
        {/if}

        <div class="participant-bottom-tag">
          <span class="user-display">{appState.currentUser.displayName}</span>
          <span class="user-role-badge cs-badge">CS2</span>
        </div>
      </div>
    </div>

    <!-- 4. BARRA DE CONTROLE INFERIOR FLUTUANTE GAMING DOCK (EXATAMENTE COMO NAS 5 IMAGENS DO USUÁRIO) -->
    <div class="voice-bottom-dock-container">
      {#if activeMenu !== 'none'}
        <div class="dock-backdrop" onclick={closeMenus} role="presentation"></div>
      {/if}

      <!-- Popovers que abrem para cima ao clicar nos botões -->
      {#if activeMenu === 'audio'}
        <!-- Popover 1: Áudio e Dispositivos (Imagem 2) -->
        <div class="dock-popover audio-settings-popover" role="menu">
          <div class="popover-menu-item with-sub">
            <div class="item-text-col">
              <span class="item-title">Input Device</span>
              <span class="item-sub">USB Audio Device Mono</span>
            </div>
            <span class="item-chevron">›</span>
          </div>

          <div class="popover-menu-item with-sub">
            <div class="item-text-col">
              <span class="item-title">Input Profile</span>
              <span class="item-sub">Custom</span>
            </div>
            <span class="item-chevron">›</span>
          </div>

          <div class="popover-menu-item with-sub">
            <div class="item-text-col">
              <span class="item-title">Output Device</span>
              <span class="item-sub">System Default: USB Audio Device Digital Stereo (IEC958)</span>
            </div>
            <span class="item-chevron">›</span>
          </div>

          <div class="popover-divider"></div>

          <!-- Slider Volume de Entrada -->
          <div class="popover-slider-row">
            <div class="slider-header-label">
              <span>Input Volume</span>
              <span class="slider-val">{inputVolume}%</span>
            </div>
            <input type="range" min="0" max="100" bind:value={inputVolume} class="hud-range-slider" />
          </div>

          <!-- Input Level Meter -->
          <div class="popover-meter-row">
            <span class="meter-title">Input Level</span>
            <div class="audio-level-meter-bar">
              {#each Array(24) as _, i}
                <span class="meter-pip" class:lit={i < 15}></span>
              {/each}
            </div>
          </div>

          <!-- Slider Volume de Saída -->
          <div class="popover-slider-row">
            <div class="slider-header-label">
              <span>Output Volume</span>
              <span class="slider-val">{outputVolume}%</span>
            </div>
            <input type="range" min="0" max="100" bind:value={outputVolume} class="hud-range-slider" />
          </div>

          <div class="popover-divider"></div>

          <!-- Deafen Checkbox -->
          <label class="popover-checkbox-row">
            <span>Deafen</span>
            <input
              type="checkbox"
              checked={appState.currentUser.isDeafened}
              onchange={() => appState.toggleDeafen()}
              class="hud-checkbox"
            />
          </label>

          <button
            type="button"
            class="popover-footer-btn"
            onclick={() => {
              closeMenus();
              appState.openSettings('voice');
            }}
          >
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="3" />
              <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z" />
            </svg>
            <span>Voice Settings</span>
          </button>
        </div>
      {:else if activeMenu === 'activities'}
        <!-- Popover 2: Atividades Sugeridas (Imagem 3) -->
        <div class="dock-popover activities-popover" role="menu">
          <div class="popover-header-row">
            <div class="header-title-wrap">
              <span class="popover-icon">🎛️</span>
              <span class="popover-heading">Suggested Activities</span>
            </div>
            <button type="button" class="popover-see-all-link">See All &rsaquo;</button>
          </div>

          <div class="activities-cards-grid">
            {#each SUGGESTED_ACTIVITIES as act (act.id)}
              <button
                type="button"
                class="activity-card-item"
                style="background: {act.bg}"
                onclick={() => {
                  alert(`Iniciando atividade ${act.name}!`);
                  closeMenus();
                }}
              >
                <span class="act-icon">{act.icon}</span>
                <span class="act-name">{act.name}</span>
                <span class="act-tag">{act.tag}</span>
              </button>
            {/each}
          </div>
        </div>
      {:else if activeMenu === 'soundboard'}
        <!-- Popover 3: Soundboard com Sons (Imagem 4) -->
        <div class="dock-popover soundboard-popover" role="menu">
          <div class="popover-header-row">
            <div class="header-title-wrap">
              <span class="popover-icon">💎</span>
              <span class="popover-heading">Suggested Sounds</span>
            </div>
            <button type="button" class="popover-see-all-link">See All</button>
          </div>

          <div class="sounds-grid">
            {#each SUGGESTED_SOUNDS as snd (snd.id)}
              <button
                type="button"
                class="sound-pill-btn"
                class:playing={lastPlayedSound === snd.id}
                onclick={() => playSoundboard(snd.id)}
                title="Tocar som na sala de voz"
              >
                <span class="sound-emoji">{snd.icon}</span>
                <span class="sound-title">{snd.label}</span>
              </button>
            {/each}
          </div>
        </div>
      {:else if activeMenu === 'more'}
        <!-- Popover 4: Mais Opções de Exibição (Imagem 5) -->
        <div class="dock-popover more-options-popover" role="menu">
          <button
            type="button"
            class="popover-action-item"
            onclick={() => {
              closeMenus();
              appState.openInviteModal(appState.activeVoiceChannelId || 'ch_voice_jogos');
            }}
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2" />
              <circle cx="8.5" cy="7" r="4" />
              <line x1="20" y1="8" x2="20" y2="14" />
              <line x1="23" y1="11" x2="17" y2="11" />
            </svg>
            <span>Invite to Voice</span>
          </button>

          <div class="popover-divider"></div>

          <label class="popover-checkbox-row">
            <span>Grid View</span>
            <input type="checkbox" bind:checked={isGridView} class="hud-checkbox" />
          </label>

          <label class="popover-checkbox-row">
            <span>Show My Own Camera</span>
            <input type="checkbox" bind:checked={showMyCamera} class="hud-checkbox" />
          </label>

          <label class="popover-checkbox-row">
            <span>Show Non-Video Participants</span>
            <input type="checkbox" bind:checked={showNonVideo} class="hud-checkbox" />
          </label>

          <label class="popover-checkbox-row">
            <span>Show New Message Previews</span>
            <input type="checkbox" bind:checked={showNewMsgPreviews} class="hud-checkbox" />
          </label>

          <div class="popover-divider"></div>

          <button
            type="button"
            class="popover-footer-btn"
            onclick={() => {
              closeMenus();
              appState.openSettings('voice');
            }}
          >
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="3" />
              <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z" />
            </svg>
            <span>Voice & Video Settings</span>
          </button>
        </div>
      {/if}

      <!-- Pílulas Superiores (Invite to Voice e Choose Activity - Imagem 1) -->
      <div class="dock-upper-pills">
        <button
          type="button"
          class="dock-pill-btn"
          onclick={() => appState.openInviteModal(appState.activeVoiceChannelId || 'ch_voice_jogos')}
          title="Convidar amigos para a sala de voz"
        >
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2" />
            <circle cx="8.5" cy="7" r="4" />
            <line x1="20" y1="8" x2="20" y2="14" />
            <line x1="23" y1="11" x2="17" y2="11" />
          </svg>
          <span>Invite to Voice</span>
        </button>

        <button
          type="button"
          class="dock-pill-btn"
          onclick={() => toggleMenu('activities')}
          title="Escolher uma atividade ou jogo para jogar juntos"
        >
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <rect x="3" y="3" width="7" height="7" rx="1" />
            <rect x="14" y="3" width="7" height="7" rx="1" />
            <rect x="14" y="14" width="7" height="7" rx="1" />
            <rect x="3" y="14" width="7" height="7" rx="1" />
          </svg>
          <span>Choose Activity</span>
        </button>
      </div>

      <!-- Barra Inferior Flutuante Principal (Imagem 1) -->
      <div class="voice-bottom-dock-bar">
        <!-- Esquerda: Convidar Ícone -->
        <div class="dock-side-cluster left">
          <button
            type="button"
            class="dock-icon-circle-btn"
            onclick={() => appState.openInviteModal(appState.activeVoiceChannelId || 'ch_voice_jogos')}
            title="Convidar Pessoas para Voz"
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2" />
              <circle cx="8.5" cy="7" r="4" />
              <line x1="20" y1="8" x2="20" y2="14" />
              <line x1="23" y1="11" x2="17" y2="11" />
            </svg>
          </button>
        </div>

        <!-- Centro: Pods de Controles -->
        <div class="dock-center-cluster">
          <!-- Pod 1: Microfone + Câmera -->
          <div class="dock-pod">
            <!-- Microfone Split com Dropdown -->
            <div class="dock-split-mic-btn" class:muted={appState.currentUser.isMuted}>
              <button
                type="button"
                class="dock-pod-btn mic-main-part"
                onclick={() => appState.toggleMute()}
                title={appState.currentUser.isMuted ? 'Desmutar Microfone' : 'Mutar Microfone'}
              >
                {#if appState.currentUser.isMuted}
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#ef4444" stroke-width="2.2">
                    <line x1="2" y1="2" x2="22" y2="22" />
                    <path d="M18.89 13.23A7.12 7.12 0 0 0 19 12v-2" />
                    <path d="M5 10v2a7 7 0 0 0 12 5" />
                    <line x1="12" y1="19" x2="12" y2="22" />
                    <path d="M9 9v3a3 3 0 0 0 5.12 2.12M15 9.34V5a3 3 0 0 0-5.94-.6" />
                  </svg>
                {:else}
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
                    <path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z" />
                    <path d="M19 10v2a7 7 0 0 1-14 0v-2" />
                    <line x1="12" y1="19" x2="12" y2="22" />
                  </svg>
                {/if}
              </button>
              <button
                type="button"
                class="dock-pod-btn mic-arrow-part"
                class:active={activeMenu === 'audio'}
                onclick={() => toggleMenu('audio')}
                title="Configurações de Áudio e Dispositivos"
              >
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                  <polyline points="6 9 12 15 18 9" />
                </svg>
              </button>
            </div>

            <!-- Câmera com Tooltip Camera Unavailable -->
            <button
              type="button"
              class="dock-pod-btn camera-btn"
              class:active={isCameraActive}
              onclick={() => (isCameraActive = !isCameraActive)}
              title="Camera Unavailable"
            >
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="m16 13 5.223 3.482a.5.5 0 0 0 .777-.416V7.87a.5.5 0 0 0-.752-.432L16 10.5" />
                <rect x="2" y="6" width="14" height="12" rx="2" />
                <line x1="2" y1="2" x2="22" y2="22" />
              </svg>
              <span class="dock-tooltip">Camera Unavailable</span>
            </button>
          </div>

          <!-- Pod 2: Atividades + Soundboard + Mais Opções -->
          <div class="dock-pod">
            <!-- Activities Button -->
            <button
              type="button"
              class="dock-pod-btn"
              class:active={activeMenu === 'activities'}
              onclick={() => toggleMenu('activities')}
              title="Atividades e Jogos"
            >
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <rect x="3" y="3" width="7" height="7" rx="1.5" />
                <rect x="14" y="3" width="7" height="7" rx="1.5" />
                <rect x="14" y="14" width="7" height="7" rx="1.5" />
                <rect x="3" y="14" width="7" height="7" rx="1.5" />
              </svg>
            </button>

            <!-- Soundboard Button -->
            <button
              type="button"
              class="dock-pod-btn soundboard-btn"
              class:active={activeMenu === 'soundboard'}
              onclick={() => toggleMenu('soundboard')}
              title="Open Soundboard"
            >
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polygon points="6 3 18 3 22 9 12 22 2 9" />
              </svg>
              <span class="dock-tooltip">Open Soundboard</span>
            </button>

            <!-- Mais Opções ••• -->
            <button
              type="button"
              class="dock-pod-btn"
              class:active={activeMenu === 'more'}
              onclick={() => toggleMenu('more')}
              title="Mais Opções"
            >
              <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor">
                <circle cx="5" cy="12" r="2" />
                <circle cx="12" cy="12" r="2" />
                <circle cx="19" cy="12" r="2" />
              </svg>
            </button>
          </div>

          <!-- Pod 3: BOTÃO VERMELHO DE DESCONECTAR (DISCORD CALL HANGUP - EXATAMENTE COMO NA IMAGEM!) -->
          <div class="dock-pod red-hangup-pod">
            <button
              type="button"
              class="dock-red-disconnect-btn"
              onclick={() => appState.leaveVoiceChannel()}
              title="Desconectar da chamada de voz"
            >
              <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
                <path d="M12 9c-1.6 0-3.15.25-4.6.72v3.1c0 .39-.23.74-.56.9-.98.49-1.87 1.12-2.66 1.85-.18.18-.43.28-.7.28-.28 0-.53-.11-.71-.29L.29 13.08a.99.99 0 0 1 0-1.41C3.28 8.7 7.42 7 12 7s8.72 1.7 11.71 4.67c.39.39.39 1.02 0 1.41l-2.48 2.48c-.18.18-.43.29-.71.29-.27 0-.52-.1-.7-.28-.79-.74-1.69-1.36-2.67-1.85-.33-.16-.56-.5-.56-.9v-3.1C15.15 9.25 13.6 9 12 9z"/>
              </svg>
            </button>
          </div>
        </div>

        <!-- Direita: Janela Popout e Tela Cheia -->
        <div class="dock-side-cluster right">
          <button
            type="button"
            class="dock-icon-circle-btn"
            title="Abrir em Janela Flutuante (Popout)"
            onclick={() => alert('Janela Popout aberta!')}
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6" />
              <polyline points="15 3 21 3 21 9" />
              <line x1="10" y1="14" x2="21" y2="3" />
            </svg>
          </button>

          <button
            type="button"
            class="dock-icon-circle-btn"
            title="Tela Inteira (Fullscreen)"
            onclick={() => (isFullscreen = !isFullscreen)}
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M8 3H5a2 2 0 0 0-2 2v3m18 0V5a2 2 0 0 0-2-2h-3m0 18h3a2 2 0 0 0 2-2v-3M3 16v3a2 2 0 0 0 2 2h3" />
            </svg>
          </button>
        </div>
      </div>
    </div>
  </section>

  <!-- Painel Lateral: Chat de Texto do Canal ("E UM TEXTO DO LADO" - Imagem 6) -->
  {#if appState.isVoiceChatOpen}
    <aside class="voice-side-chat" aria-label="Chat de Texto do Canal">
      <!-- Header do Chat Lateral -->
      <header class="side-chat-header">
        <div class="side-title-wrap">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" class="chat-hash">
            <path d="M20 2H4c-1.1 0-2 .9-2 2v18l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2z" />
          </svg>
          <h2 class="side-chat-title">{appState.activeVoiceChannel?.name || 'Jogos'}</h2>
        </div>

        <button
          type="button"
          class="close-side-chat-btn"
          onclick={() => appState.toggleVoiceChat(false)}
          title="Fechar Chat Lateral"
        >
          ✕
        </button>
      </header>

      <!-- Lista de Mensagens do Chat Lateral com Estilização da Imagem 6 -->
      <div class="side-messages-scroll">
        <!-- Separador: March 14, 2026 -->
        <div class="date-divider">
          <span class="divider-line"></span>
          <span class="divider-pill">March 14, 2026</span>
          <span class="divider-line"></span>
        </div>

        <!-- Mensagem 1: Link do Threads por Anderson Silva -->
        <div class="side-msg-row">
          <img
            src="https://api.dicebear.com/7.x/bottts/svg?seed=anderson"
            alt="Anderson Silva"
            class="side-msg-avatar"
          />
          <div class="side-msg-body">
            <div class="side-msg-meta">
              <span class="author-name">Anderson Silva</span>
              <span class="msg-timestamp">5:32 PM</span>
            </div>
            <div class="side-msg-text">
              <a
                href="https://www.threads.com/@yasmin_cu_3/post/DV2GHwTKeLv"
                target="_blank"
                rel="noreferrer"
                class="threads-link"
              >
                https://www.threads.com/@yasmin_cu_3/post/DV2GHwTKeLv?xmt=AQF0Bmbc2yLBJs0kUqxurPdpb1Z5TsvtL4ATat rH1lJ1EbRBMp7qbcsm3kYKiB3QZhAuvbo&slof=1
              </a>
            </div>
          </div>
        </div>

        <!-- Separador: May 20, 2026 -->
        <div class="date-divider">
          <span class="divider-line"></span>
          <span class="divider-pill">May 20, 2026</span>
          <span class="divider-line"></span>
        </div>

        <!-- Mensagem 2: Card de Vídeo TikTok com Play Button (Imagem 6) -->
        <div class="side-msg-row">
          <img
            src="https://api.dicebear.com/7.x/bottts/svg?seed=anderson"
            alt="Anderson Silva"
            class="side-msg-avatar"
          />
          <div class="side-msg-body">
            <div class="side-msg-meta">
              <span class="author-name">Anderson Silva</span>
              <span class="msg-timestamp">5:45 PM</span>
            </div>

            <!-- Reações da mensagem -->
            <div class="msg-reactions-bar">
              <span class="reaction-tag">😂 1</span>
              <span class="reaction-tag">❤️ 1</span>
              <span class="reaction-tag">🔥 2</span>
            </div>

            <!-- Card de Prévia de Vídeo TikTok -->
            <div class="tiktok-video-preview">
              <div class="tiktok-thumb-container">
                <img
                  src="https://images.unsplash.com/photo-1579783902614-a3fb3927b675?w=500&auto=format&fit=crop&q=80"
                  alt="TikTok Video"
                  class="tiktok-thumb-img"
                />
                <button type="button" class="video-play-overlay-btn" title="Reproduzir Vídeo">
                  <span class="play-triangle">▶</span>
                </button>
                <div class="tiktok-watermark">
                  <span>TikTok</span>
                </div>
                <button type="button" class="download-icon-btn" title="Baixar">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                    <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
                    <polyline points="7 10 12 15 17 10" />
                    <line x1="12" y1="15" x2="12" y2="3" />
                  </svg>
                </button>
              </div>
            </div>
          </div>
        </div>

        <!-- Separador: August 21, 2026 -->
        <div class="date-divider">
          <span class="divider-line"></span>
          <span class="divider-pill">August 21, 2026</span>
          <span class="divider-line"></span>
        </div>

        <!-- Mensagem 3: Stream Request Card de MACABRO (Imagem 6) -->
        <div class="side-msg-row">
          <img
            src="https://api.dicebear.com/7.x/bottts/svg?seed=macabro"
            alt="MACABRO"
            class="side-msg-avatar"
          />
          <div class="side-msg-body">
            <div class="side-msg-meta">
              <span class="author-name">MACABRO</span>
              <span class="user-role-badge skin-badge">SKIN</span>
              <span class="mention-pill">@Moisés</span>
              <span class="msg-timestamp">10:26 PM</span>
            </div>

            <!-- Card de Pedido de Transmissão (Stream Request) -->
            <div class="stream-request-card">
              <div class="sr-header-tag">Stream Request</div>
              <div class="sr-game-row">
                <div class="sr-game-icon">
                  <span class="cs-soldier-art">🔫</span>
                </div>
                <div class="sr-game-meta">
                  <span class="sr-game-title">Counter-Strike 2</span>
                  <span class="sr-game-desc">MACABRO asked you to stream</span>
                </div>
              </div>
              <button type="button" class="sr-expired-btn">
                Request expired
              </button>
            </div>
          </div>
        </div>

        <!-- Mensagens dinâmicas enviadas pelo usuário -->
        {#each appState.messages[appState.activeVoiceChannel?.id || 'ch_voice_jogos'] || [] as msg (msg.id)}
          {#if !['msg_v1', 'msg_v2', 'msg_v3'].includes(msg.id)}
            <div class="side-msg-row">
              <img
                src={msg.author.avatarUrl}
                alt={msg.author.displayName}
                class="side-msg-avatar"
              />
              <div class="side-msg-body">
                <div class="side-msg-meta">
                  <span class="author-name">{msg.author.displayName}</span>
                  <span class="msg-timestamp">{formatTime(msg.createdAt)}</span>
                </div>
                <div class="side-msg-text">{msg.content}</div>
              </div>
            </div>
          {/if}
        {/each}
      </div>

      <!-- Barra de Mensagem Inferior ("+ Message Jogos" - Imagem 6) -->
      <footer class="side-chat-input-bar">
        <div class="input-inner-shell">
          <button type="button" class="input-plus-circle" title="Adicionar arquivo">+</button>
          <input
            type="text"
            placeholder="Message {appState.activeVoiceChannel?.name || 'Jogos'}"
            bind:value={textMessageInput}
            onkeydown={handleKeydown}
            class="side-text-input"
          />
          <div class="input-icons-strip">
            <button type="button" class="input-sub-icon" title="Enviar Presente">🎁</button>
            <button type="button" class="input-sub-icon gif" title="GIF">GIF</button>
            <button type="button" class="input-sub-icon" title="Emoji">😊</button>
            <button type="button" class="input-sub-icon" title="Apps">❖</button>
          </div>
        </div>
      </footer>
    </aside>
  {/if}
</div>

<style>
  .voice-stage-layout {
    flex: 1;
    display: flex;
    height: 100%;
    background: #111214;
    overflow: hidden;
  }

  /* Centro */
  .voice-main-stage {
    flex: 1;
    display: flex;
    flex-direction: column;
    background: #18191c;
    position: relative;
    overflow: hidden;
  }

  .voice-stage-header {
    height: 48px;
    padding: 0 16px;
    background: #090b0f;
    border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  /* Telemetria HUD Gamer Integrada */
  .voice-telemetry-hud {
    display: flex;
    align-items: center;
    gap: 8px;
    background: rgba(13, 17, 23, 0.85);
    border: 1px solid rgba(0, 245, 155, 0.25);
    border-radius: 20px;
    padding: 4px 14px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 700;
    box-shadow: 0 0 16px rgba(0, 245, 155, 0.1);
  }

  .hud-item.fps {
    color: #f59e0b;
  }

  .hud-item.ram {
    color: #00f59b;
  }

  .hud-item.ping {
    color: #38bdf8;
  }

  .hud-item.audio-rate {
    color: #a855f7;
  }

  .hud-sep {
    color: rgba(255, 255, 255, 0.2);
  }

  .channel-info-col {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .channel-title-clickable {
    display: flex;
    align-items: center;
    gap: 8px;
    background: transparent;
    border: 1px solid transparent;
    border-radius: 8px;
    padding: 4px 8px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .channel-title-clickable:hover {
    background: rgba(255, 255, 255, 0.06);
    border-color: rgba(255, 255, 255, 0.1);
  }

  .v-chevron-hint {
    font-size: 11px;
    color: #64748b;
    transition: transform 0.2s ease;
  }

  .v-chevron-hint.open {
    transform: rotate(180deg);
    color: #ef4444;
  }

  /* BOTÃO VERMELHO AO CLICAR NO NOME */
  .header-red-leave-btn {
    display: flex;
    align-items: center;
    gap: 6px;
    background: rgba(239, 68, 68, 0.2);
    border: 1px solid rgba(239, 68, 68, 0.6);
    color: #f87171;
    font-size: 12px;
    font-weight: 700;
    padding: 5px 12px;
    border-radius: 6px;
    cursor: pointer;
    box-shadow: 0 0 14px rgba(239, 68, 68, 0.3);
    animation: leaveBtnPop 0.2s cubic-bezier(0.16, 1, 0.3, 1);
    transition: all 0.15s ease;
  }

  @keyframes leaveBtnPop {
    from {
      opacity: 0;
      transform: scale(0.92) translateX(-4px);
    }
    to {
      opacity: 1;
      transform: scale(1) translateX(0);
    }
  }

  .header-red-leave-btn:hover {
    background: #ef4444;
    border-color: #ef4444;
    color: #ffffff;
    box-shadow: 0 0 20px rgba(239, 68, 68, 0.6);
    transform: translateY(-1px);
  }

  .disconnect-call-btn {
    width: auto !important;
    padding: 0 10px !important;
    gap: 6px !important;
    background: rgba(239, 68, 68, 0.15) !important;
    border-color: rgba(239, 68, 68, 0.4) !important;
    color: #f87171 !important;
  }

  .disconnect-call-btn:hover {
    background: #ef4444 !important;
    border-color: #ef4444 !important;
    color: #ffffff !important;
    box-shadow: 0 0 14px rgba(239, 68, 68, 0.5) !important;
  }

  .disconnect-label {
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 0.05em;
    text-transform: uppercase;
  }

  .v-icon {
    color: #00f59b;
  }

  .v-title {
    font-size: 15px;
    font-weight: 800;
    color: #f2f3f5;
    margin: 0;
  }

  .v-badge {
    font-size: 9px;
    color: #00f59b;
    background: rgba(0, 245, 155, 0.1);
    border: 1px solid rgba(0, 245, 155, 0.3);
    padding: 2px 6px;
    border-radius: 4px;
    font-weight: 800;
    letter-spacing: 0.05em;
  }

  .voice-stage-controls {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .stage-ctrl-btn {
    width: 32px;
    height: 32px;
    border-radius: 6px;
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.06);
    color: #b5bac1;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .stage-ctrl-btn:hover {
    background: rgba(0, 245, 155, 0.15);
    border-color: rgba(0, 245, 155, 0.4);
    color: #00f59b;
  }

  .stage-ctrl-btn.chat-toggle.active {
    background: rgba(0, 245, 155, 0.2);
    border-color: #00f59b;
    color: #00f59b;
    box-shadow: 0 0 10px rgba(0, 245, 155, 0.3);
  }

  /* Grid de Vídeo / Voz */
  .participants-grid {
    flex: 1;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 12px;
    overflow-y: auto;
  }

  .participant-card {
    flex: 1;
    min-height: 220px;
    background: #0c0e14;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 8px;
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.6);
    overflow: hidden;
  }

  .participant-card.speaking-card {
    border-color: rgba(0, 245, 155, 0.5);
    box-shadow: 0 0 30px rgba(0, 245, 155, 0.15), inset 0 0 40px rgba(0, 245, 155, 0.04);
  }

  /* Cantoneiras Estilo HUD Gamer */
  .cyber-corner {
    position: absolute;
    width: 10px;
    height: 10px;
    pointer-events: none;
    border-color: rgba(0, 245, 155, 0.5);
  }

  .cyber-corner.top-left {
    top: 6px;
    left: 6px;
    border-top: 2px solid #00f59b;
    border-left: 2px solid #00f59b;
  }

  .cyber-corner.top-right {
    top: 6px;
    right: 6px;
    border-top: 2px solid #00f59b;
    border-right: 2px solid #00f59b;
  }

  .cyber-corner.bottom-left {
    bottom: 6px;
    left: 6px;
    border-bottom: 2px solid #00f59b;
    border-left: 2px solid #00f59b;
  }

  .cyber-corner.bottom-right {
    bottom: 6px;
    right: 6px;
    border-bottom: 2px solid #00f59b;
    border-right: 2px solid #00f59b;
  }

  .participant-avatar-container {
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  /* Radar de Áudio Ondulante */
  .audio-radar-ring {
    position: absolute;
    border-radius: 50%;
    border: 1.5px solid #00f59b;
    animation: radarPulse 2s cubic-bezier(0.2, 0.8, 0.2, 1) infinite;
    pointer-events: none;
  }

  .audio-radar-ring.ring-1 {
    width: 110px;
    height: 110px;
    animation-delay: 0s;
  }

  .audio-radar-ring.ring-2 {
    width: 140px;
    height: 140px;
    animation-delay: 0.8s;
  }

  @keyframes radarPulse {
    0% {
      transform: scale(0.85);
      opacity: 0.8;
    }
    100% {
      transform: scale(1.35);
      opacity: 0;
    }
  }

  .big-avatar-ring {
    width: 88px;
    height: 88px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #181d26;
    transition: all 0.2s ease;
    z-index: 2;
  }

  .big-avatar-ring.speaking {
    box-shadow: 0 0 0 3px #00f59b, 0 0 24px rgba(0, 245, 155, 0.7);
  }

  .stage-big-avatar {
    width: 80px;
    height: 80px;
    border-radius: 50%;
    object-fit: cover;
  }

  .user-photo {
    border: 2px solid #00f59b;
  }

  /* Barras Equalizadoras Waveform de Áudio */
  .audio-waveform-bars {
    position: absolute;
    bottom: 48px;
    display: flex;
    align-items: flex-end;
    gap: 3px;
    height: 20px;
    z-index: 3;
  }

  .wave-bar {
    width: 3px;
    background: linear-gradient(180deg, #00f59b, #06b6d4);
    border-radius: 2px;
    animation: waveBounce 0.8s ease-in-out infinite alternate;
  }

  .wave-bar.bar-1 { height: 8px; animation-delay: 0.1s; }
  .wave-bar.bar-2 { height: 16px; animation-delay: 0.3s; }
  .wave-bar.bar-3 { height: 20px; animation-delay: 0.05s; }
  .wave-bar.bar-4 { height: 12px; animation-delay: 0.25s; }
  .wave-bar.bar-5 { height: 6px; animation-delay: 0.4s; }

  @keyframes waveBounce {
    0% { height: 4px; }
    100% { height: 18px; }
  }

  .audio-active-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #00f59b;
    box-shadow: 0 0 6px #00f59b;
    animation: blink 1s infinite alternate;
  }

  @keyframes blink {
    from { opacity: 0.4; }
    to { opacity: 1; }
  }

  .participant-bottom-tag {
    position: absolute;
    bottom: 12px;
    left: 14px;
    background: rgba(0, 0, 0, 0.65);
    padding: 4px 8px;
    border-radius: 4px;
    display: flex;
    align-items: center;
    gap: 6px;
    backdrop-filter: blur(4px);
  }

  .user-display {
    font-size: 13px;
    font-weight: 700;
    color: #f2f3f5;
  }

  .user-role-badge {
    font-size: 10px;
    font-weight: 800;
    padding: 1px 6px;
    border-radius: 3px;
    letter-spacing: 0.05em;
  }

  .skin-badge {
    background: linear-gradient(135deg, #06b6d4, #3b82f6);
    color: #ffffff;
  }

  .cs-badge {
    background: #f59e0b;
    color: #000000;
  }

  /* Painel Lateral de Chat ("E UM TEXTO DO LADO" - Imagem 6) */
  .voice-side-chat {
    width: 420px;
    max-width: 45vw;
    background: #313338;
    border-left: 1px solid #1f2023;
    display: flex;
    flex-direction: column;
    animation: sideChatSlideIn 0.2s cubic-bezier(0.16, 1, 0.3, 1);
  }

  @keyframes sideChatSlideIn {
    from {
      transform: translateX(40px);
      opacity: 0;
    }
    to {
      transform: translateX(0);
      opacity: 1;
    }
  }

  .side-chat-header {
    height: 48px;
    padding: 0 14px;
    border-bottom: 1px solid rgba(0, 0, 0, 0.3);
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .side-title-wrap {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .chat-hash {
    color: #949ba4;
  }

  .side-chat-title {
    font-size: 15px;
    font-weight: 700;
    color: #f2f3f5;
    margin: 0;
  }

  .close-side-chat-btn {
    background: transparent;
    border: none;
    color: #949ba4;
    font-size: 15px;
    cursor: pointer;
    padding: 4px;
    border-radius: 4px;
    transition: color 0.15s;
  }

  .close-side-chat-btn:hover {
    color: #ffffff;
  }

  .side-messages-scroll {
    flex: 1;
    overflow-y: auto;
    padding: 16px 14px;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .date-divider {
    display: flex;
    align-items: center;
    gap: 8px;
    margin: 8px 0;
  }

  .divider-line {
    flex: 1;
    height: 1px;
    background: rgba(255, 255, 255, 0.08);
  }

  .divider-pill {
    font-size: 11px;
    font-weight: 700;
    color: #949ba4;
  }

  .side-msg-row {
    display: flex;
    gap: 12px;
  }

  .side-msg-avatar {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    flex-shrink: 0;
    background: #1e1f22;
  }

  .side-msg-body {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .side-msg-meta {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .author-name {
    font-size: 13px;
    font-weight: 700;
    color: #f2f3f5;
  }

  .msg-timestamp {
    font-size: 10px;
    color: #949ba4;
  }

  .mention-pill {
    background: rgba(88, 101, 242, 0.3);
    color: #c9cdfb;
    font-size: 11px;
    font-weight: 600;
    padding: 1px 4px;
    border-radius: 3px;
  }

  .side-msg-text {
    font-size: 13px;
    color: #dbdee1;
    line-height: 1.4;
    word-break: break-all;
  }

  .threads-link {
    color: #00a8fc;
    text-decoration: underline;
  }

  .msg-reactions-bar {
    display: flex;
    gap: 4px;
    margin-top: 4px;
  }

  .reaction-tag {
    background: #2b2d31;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 6px;
    padding: 2px 6px;
    font-size: 11px;
    color: #dbdee1;
  }

  /* Card Vídeo TikTok */
  .tiktok-video-preview {
    margin-top: 6px;
    max-width: 260px;
    border-radius: 8px;
    overflow: hidden;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.4);
    position: relative;
  }

  .tiktok-thumb-container {
    position: relative;
    width: 100%;
    height: 320px;
    background: #111214;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .tiktok-thumb-img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }

  .video-play-overlay-btn {
    position: absolute;
    width: 48px;
    height: 48px;
    border-radius: 50%;
    background: rgba(0, 0, 0, 0.6);
    border: 2px solid #ffffff;
    color: #ffffff;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: transform 0.15s ease;
  }

  .video-play-overlay-btn:hover {
    transform: scale(1.1);
  }

  .play-triangle {
    font-size: 16px;
    margin-left: 3px;
  }

  .tiktok-watermark {
    position: absolute;
    bottom: 12px;
    left: 12px;
    font-size: 11px;
    font-weight: 800;
    color: #ffffff;
    text-shadow: 0 1px 3px rgba(0, 0, 0, 0.8);
  }

  .download-icon-btn {
    position: absolute;
    top: 10px;
    right: 10px;
    background: rgba(0, 0, 0, 0.5);
    border: none;
    color: #ffffff;
    border-radius: 4px;
    padding: 4px;
    cursor: pointer;
  }

  /* Stream Request Card */
  .stream-request-card {
    background: #2b2d31;
    border-radius: 6px;
    padding: 12px;
    margin-top: 6px;
    display: flex;
    flex-direction: column;
    gap: 8px;
    border: 1px solid rgba(255, 255, 255, 0.06);
  }

  .sr-header-tag {
    font-size: 11px;
    font-weight: 800;
    text-transform: uppercase;
    color: #b5bac1;
  }

  .sr-game-row {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .sr-game-icon {
    width: 36px;
    height: 36px;
    background: #f59e0b;
    border-radius: 6px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 18px;
  }

  .sr-game-meta {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .sr-game-title {
    font-size: 13px;
    font-weight: 700;
    color: #f2f3f5;
  }

  .sr-game-desc {
    font-size: 11px;
    color: #949ba4;
  }

  .sr-expired-btn {
    width: 100%;
    background: #3b82f6;
    color: #ffffff;
    border: none;
    border-radius: 4px;
    padding: 8px;
    font-size: 12px;
    font-weight: 700;
    cursor: not-allowed;
    opacity: 0.8;
  }

  /* Input Inferior */
  .side-chat-input-bar {
    padding: 0 14px 16px;
    background: #313338;
  }

  .input-inner-shell {
    background: #383a40;
    border-radius: 8px;
    padding: 2px 8px;
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .input-plus-circle {
    width: 24px;
    height: 24px;
    border-radius: 50%;
    background: #4e5058;
    color: #dbdee1;
    border: none;
    font-size: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
  }

  .side-text-input {
    flex: 1;
    background: transparent;
    border: none;
    color: #dbdee1;
    font-size: 13px;
    padding: 10px 4px;
    outline: none;
  }

  .input-icons-strip {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .input-sub-icon {
    background: transparent;
    border: none;
    color: #b5bac1;
    font-size: 15px;
    cursor: pointer;
    padding: 2px;
  }

  .input-sub-icon.gif {
    font-size: 11px;
    font-weight: 800;
    border: 1px solid #b5bac1;
    border-radius: 3px;
    padding: 1px 3px;
  }

  /* ========================================================
     BARRA INFERIOR FLUTUANTE GAMING DOCK (IMAGENS 1 A 5)
     ======================================================== */
  .voice-bottom-dock-container {
    position: absolute;
    bottom: 24px;
    left: 0;
    right: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 14px;
    z-index: 100;
    pointer-events: none;
  }

  .dock-backdrop {
    position: fixed;
    inset: 0;
    z-index: 90;
    pointer-events: auto;
  }

  /* Pílulas Superiores (Invite to Voice e Choose Activity - Imagem 1) */
  .dock-upper-pills {
    display: flex;
    align-items: center;
    gap: 12px;
    pointer-events: auto;
  }

  .dock-pill-btn {
    display: flex;
    align-items: center;
    gap: 8px;
    background: rgba(30, 31, 34, 0.92);
    border: 1px solid rgba(255, 255, 255, 0.08);
    backdrop-filter: blur(16px);
    color: #f2f3f5;
    font-size: 13px;
    font-weight: 700;
    padding: 8px 18px;
    border-radius: 999px;
    cursor: pointer;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.5);
    transition: all 0.15s ease;
  }

  .dock-pill-btn:hover {
    background: #2b2d31;
    border-color: rgba(255, 255, 255, 0.15);
    transform: translateY(-1px);
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.6);
  }

  /* Barra Principal Inferior */
  .voice-bottom-dock-bar {
    width: 100%;
    max-width: 96%;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 24px;
    pointer-events: none;
  }

  .dock-side-cluster {
    display: flex;
    align-items: center;
    gap: 12px;
    pointer-events: auto;
  }

  .dock-icon-circle-btn {
    width: 44px;
    height: 44px;
    border-radius: 50%;
    background: rgba(43, 45, 49, 0.92);
    backdrop-filter: blur(16px);
    border: 1px solid rgba(255, 255, 255, 0.07);
    color: #dbdee1;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.5);
    transition: all 0.15s ease;
  }

  .dock-icon-circle-btn:hover {
    background: #35373c;
    color: #ffffff;
    transform: scale(1.06);
  }

  /* Cluster Central de Pods */
  .dock-center-cluster {
    display: flex;
    align-items: center;
    gap: 12px;
    pointer-events: auto;
  }

  .dock-pod {
    display: flex;
    align-items: center;
    background: #1e1f22;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 12px;
    padding: 4px;
    box-shadow: 0 6px 24px rgba(0, 0, 0, 0.65);
    position: relative;
  }

  .dock-pod-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    background: transparent;
    border: none;
    color: #dbdee1;
    width: 44px;
    height: 44px;
    border-radius: 8px;
    cursor: pointer;
    position: relative;
    transition: all 0.15s ease;
  }

  .dock-pod-btn:hover {
    background: #35373c;
    color: #ffffff;
  }

  .dock-pod-btn.active {
    background: #35373c;
    color: #00f59b;
  }

  /* Split Mic Button */
  .dock-split-mic-btn {
    display: flex;
    align-items: center;
    border-radius: 8px;
    transition: background-color 0.15s;
  }

  .dock-split-mic-btn.muted {
    background: rgba(239, 68, 68, 0.15);
  }

  .mic-main-part {
    width: 42px;
    border-top-right-radius: 0;
    border-bottom-right-radius: 0;
  }

  .mic-arrow-part {
    width: 22px;
    padding: 0;
    border-top-left-radius: 0;
    border-bottom-left-radius: 0;
    border-left: 1px solid rgba(255, 255, 255, 0.08);
    color: #949ba4;
  }

  .mic-arrow-part:hover,
  .mic-arrow-part.active {
    color: #ffffff;
    background: rgba(255, 255, 255, 0.08);
  }

  /* Tooltip no Hover (Camera Unavailable / Open Soundboard - Imagem 1 e 4) */
  .dock-tooltip {
    position: absolute;
    bottom: 56px;
    left: 50%;
    transform: translateX(-50%);
    background: #111214;
    color: #dbdee1;
    font-size: 12px;
    font-weight: 700;
    white-space: nowrap;
    padding: 6px 12px;
    border-radius: 6px;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.6);
    pointer-events: none;
    opacity: 0;
    visibility: hidden;
    transition: all 0.15s ease;
  }

  .camera-btn:hover .dock-tooltip,
  .soundboard-btn:hover .dock-tooltip {
    opacity: 1;
    visibility: visible;
    transform: translateX(-50%) translateY(-2px);
  }

  /* BOTÃO VERMELHO DE DESCONECTAR (DISCORD CALL HANGUP - O BOTÃO PRINCIPAL!) */
  .red-hangup-pod {
    background: transparent;
    border: none;
    padding: 0;
    box-shadow: none;
  }

  .dock-red-disconnect-btn {
    width: 64px;
    height: 52px;
    background: #da373c;
    color: #ffffff;
    border: none;
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    box-shadow: 0 6px 20px rgba(218, 55, 60, 0.45);
    transition: all 0.15s ease;
  }

  .dock-red-disconnect-btn:hover {
    background: #a1282c;
    box-shadow: 0 8px 24px rgba(218, 55, 60, 0.65);
    transform: translateY(-2px) scale(1.02);
  }

  .dock-red-disconnect-btn:active {
    transform: translateY(1px) scale(0.98);
  }

  /* ========================================================
     POPOVERS FLUTUANTES SUPERIORES (IMAGENS 2, 3, 4 E 5)
     ======================================================== */
  .dock-popover {
    position: absolute;
    bottom: 84px;
    background: #18191c;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 12px;
    box-shadow: 0 16px 48px rgba(0, 0, 0, 0.85);
    z-index: 100;
    pointer-events: auto;
    animation: popoverSlideUp 0.18s cubic-bezier(0.16, 1, 0.3, 1);
  }

  @keyframes popoverSlideUp {
    from {
      opacity: 0;
      transform: translateY(12px) scale(0.97);
    }
    to {
      opacity: 1;
      transform: translateY(0) scale(1);
    }
  }

  .popover-divider {
    height: 1px;
    background: rgba(255, 255, 255, 0.08);
    margin: 8px 0;
  }

  /* 1. Popover de Áudio (Imagem 2) */
  .audio-settings-popover {
    width: 330px;
    padding: 12px;
    left: 50%;
    transform: translateX(-65%);
  }

  .popover-menu-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 8px 10px;
    border-radius: 6px;
    cursor: pointer;
    transition: background-color 0.12s ease;
  }

  .popover-menu-item:hover {
    background: #2b2d31;
  }

  .item-text-col {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .item-title {
    font-size: 13px;
    font-weight: 700;
    color: #f2f3f5;
  }

  .item-sub {
    font-size: 11px;
    color: #949ba4;
    max-width: 260px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .item-chevron {
    color: #949ba4;
    font-size: 18px;
    font-weight: 700;
  }

  .popover-slider-row {
    display: flex;
    flex-direction: column;
    gap: 6px;
    padding: 6px 10px;
  }

  .slider-header-label {
    display: flex;
    justify-content: space-between;
    font-size: 12px;
    font-weight: 700;
    color: #dbdee1;
  }

  .slider-val {
    color: #949ba4;
    font-family: monospace;
  }

  .hud-range-slider {
    width: 100%;
    accent-color: #5865f2;
    cursor: pointer;
  }

  .popover-meter-row {
    padding: 6px 10px;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .meter-title {
    font-size: 12px;
    font-weight: 700;
    color: #dbdee1;
  }

  .audio-level-meter-bar {
    display: flex;
    gap: 3px;
    height: 10px;
    background: #111214;
    border-radius: 4px;
    padding: 2px;
  }

  .meter-pip {
    flex: 1;
    border-radius: 2px;
    background: #2b2d31;
    transition: background-color 0.1s;
  }

  .meter-pip.lit {
    background: #23a55a;
  }

  .popover-checkbox-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 8px 10px;
    border-radius: 6px;
    font-size: 13px;
    font-weight: 700;
    color: #dbdee1;
    cursor: pointer;
  }

  .popover-checkbox-row:hover {
    background: #2b2d31;
  }

  .hud-checkbox {
    width: 18px;
    height: 18px;
    accent-color: #5865f2;
    cursor: pointer;
  }

  .popover-footer-btn {
    display: flex;
    align-items: center;
    gap: 8px;
    width: 100%;
    background: transparent;
    border: none;
    color: #dbdee1;
    font-size: 13px;
    font-weight: 700;
    padding: 9px 10px;
    border-radius: 6px;
    cursor: pointer;
    transition: all 0.12s;
    margin-top: 4px;
  }

  .popover-footer-btn:hover {
    background: #2b2d31;
    color: #ffffff;
  }

  /* 2. Popover de Atividades (Imagem 3) */
  .activities-popover {
    width: 420px;
    padding: 16px;
    left: 50%;
    transform: translateX(-50%);
  }

  .popover-header-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 14px;
  }

  .header-title-wrap {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .popover-heading {
    font-size: 14px;
    font-weight: 800;
    color: #f2f3f5;
  }

  .popover-see-all-link {
    background: transparent;
    border: none;
    color: #949ba4;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
    transition: color 0.12s;
  }

  .popover-see-all-link:hover {
    color: #ffffff;
  }

  .activities-cards-grid {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 8px;
  }

  .activity-card-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 6px;
    height: 90px;
    border-radius: 8px;
    border: none;
    color: #ffffff;
    cursor: pointer;
    padding: 6px;
    text-align: center;
    transition: all 0.15s ease;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.4);
  }

  .activity-card-item:hover {
    transform: translateY(-3px) scale(1.04);
    box-shadow: 0 8px 18px rgba(0, 0, 0, 0.6);
  }

  .act-icon {
    font-size: 22px;
  }

  .act-name {
    font-size: 10px;
    font-weight: 800;
    line-height: 1.1;
    max-width: 100%;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .act-tag {
    font-size: 8px;
    font-weight: 900;
    background: rgba(0, 0, 0, 0.35);
    padding: 1px 4px;
    border-radius: 4px;
    text-transform: uppercase;
  }

  /* 3. Popover Soundboard (Imagem 4) */
  .soundboard-popover {
    width: 380px;
    padding: 16px;
    left: 50%;
    transform: translateX(-40%);
  }

  .sounds-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
  }

  .sound-pill-btn {
    display: flex;
    align-items: center;
    gap: 6px;
    background: #2b2d31;
    border: 1px solid rgba(255, 255, 255, 0.05);
    padding: 8px 10px;
    border-radius: 8px;
    color: #dbdee1;
    font-size: 11px;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.15s ease;
    text-align: left;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .sound-pill-btn:hover {
    background: #35373c;
    color: #ffffff;
    transform: translateY(-1px);
    border-color: rgba(255, 255, 255, 0.15);
  }

  .sound-pill-btn.playing {
    background: rgba(0, 245, 155, 0.2);
    border-color: #00f59b;
    color: #00f59b;
    box-shadow: 0 0 12px rgba(0, 245, 155, 0.3);
  }

  .sound-emoji {
    font-size: 14px;
    flex-shrink: 0;
  }

  .sound-title {
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  /* 4. Popover Mais Opções (Imagem 5) */
  .more-options-popover {
    width: 270px;
    padding: 10px;
    left: 50%;
    transform: translateX(-20%);
  }

  .popover-action-item {
    display: flex;
    align-items: center;
    gap: 10px;
    width: 100%;
    background: transparent;
    border: none;
    color: #dbdee1;
    font-size: 13px;
    font-weight: 700;
    padding: 8px 10px;
    border-radius: 6px;
    cursor: pointer;
    transition: all 0.12s;
  }

  .popover-action-item:hover {
    background: #2b2d31;
    color: #ffffff;
  }
</style>
