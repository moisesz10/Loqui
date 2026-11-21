<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import { DEFAULT_AUDIO_SETTINGS, type InputMode } from '../../domain/models/audio-settings';
  import type { SocialPlatform } from '../../domain/models/user';
  import LoquiAppIcon from '../common/LoquiAppIcon.svelte';
  import { APP_ICONS } from '../../domain/models/app-icons';

  let searchQuery = $state('');
  let isRecordingKey = $state(false);
  let isTestingMic = $state(false);
  let isEmailRevealed = $state(false);
  let micVolumeMeter = $state(0);
  let testIntervalId: number | null = null;

  // Estados dos Links do Perfil
  let newLinkPlatform = $state<SocialPlatform>('steam');
  let newLinkLabel = $state('');
  let newLinkUrl = $state('');
  let linkFeedbackMsg = $state<{ type: 'error' | 'success'; text: string } | null>(null);

  function handleAddProfileLink() {
    if (!newLinkLabel.trim() || !newLinkUrl.trim()) {
      linkFeedbackMsg = { type: 'error', text: 'Preencha o rótulo e a URL do link.' };
      return;
    }
    const res = appState.addProfileLink({
      platform: newLinkPlatform,
      label: newLinkLabel.trim(),
      url: newLinkUrl.trim(),
    });
    if (!res.success) {
      linkFeedbackMsg = {
        type: 'error',
        text: res.reason || 'Limite de links atingido.',
      };
    } else {
      newLinkLabel = '';
      newLinkUrl = '';
      linkFeedbackMsg = { type: 'success', text: 'Link adicionado com sucesso!' };
      setTimeout(() => {
        linkFeedbackMsg = null;
      }, 3000);
    }
  }

  function handleRemoveProfileLink(id: string) {
    appState.removeProfileLink(id);
    linkFeedbackMsg = null;
  }

  function getPlatformIcon(platform: SocialPlatform): string {
    switch (platform) {
      case 'steam':
        return '🎮';
      case 'twitch':
        return '🟣';
      case 'youtube':
        return '🔴';
      case 'kick':
        return '🟢';
      case 'twitter':
        return '🐦';
      case 'instagram':
        return '📷';
      case 'github':
        return '🐙';
      default:
        return '🔗';
    }
  }

  // Estados dos controles de áudio (das capturas de tela)
  let selectedInputProfile = $state<'isolation' | 'studio' | 'custom'>('custom');
  let autoAdjustSensitivity = $state(true);
  let noiseSuppressionProvider = $state('krisp');
  let showStreamPreviews = $state(true);
  let openH264Enabled = $state(true);
  let soundboardVolume = $state(75);
  let entranceServer = $state('all');
  let soundsState = $state({
    deafen: true,
    undeafen: true,
    mute: true,
    unmute: true,
  });

  // Estados dos accordions expansíveis
  let showAdvancedVoice = $state(false);
  let showAdvancedStream = $state(false);
  let showMoreSounds = $state(false);
  let showDiagnosticSettings = $state(false);

  // Estados de Permissões de Mensagens (Messaging Permissions - Capturas de Tela)
  type MessagingSubSection =
    'content-filters' | 'spam-filters' | 'direct-messages' | 'friend-requests' | 'connected-games';

  let activeMessagingSection = $state<MessagingSubSection>('content-filters');
  let mediaFilterType = $state<'mature' | 'graphic'>('mature');
  let dmFriendsMediaAction = $state<'show' | 'block'>('show');
  let dmOthersMediaAction = $state<'show' | 'block'>('block');
  let serverChannelsMediaAction = $state<'show' | 'block'>('show');

  let allowAgeRestrictedCommandsInDMs = $state(false);
  let allowAgeRestrictedServersIOS = $state(false);

  let spamFilterOption = $state<'all' | 'non-friends' | 'none'>('non-friends');

  let dmPermissionsServer = $state('all');
  let allowDMsFromServerMembers = $state(true);
  let filterMessageRequests = $state(true);

  let friendRequestsFromEveryone = $state(true);
  let friendRequestsFromFriendsOfFriends = $state(true);
  let friendRequestsFromServerMembers = $state(true);
  let showPersonalizedFriendMessages = $state(true);

  function navigateToMessagingSection(section: MessagingSubSection) {
    activeMessagingSection = section;
    appState.setSettingsTab('messaging');
    const el = document.getElementById(section);
    if (el) {
      el.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }

  // Estados de Acessibilidade (Accessibility - Capturas de Tela)
  type AccessibilitySubSection =
    | 'text-readability'
    | 'visual-density'
    | 'color-contrast'
    | 'reduced-motion'
    | 'audio-screen-reader';

  let activeAccessibilitySection = $state<AccessibilitySubSection>('text-readability');

  // 1. Text Readability
  let chatFontSize = $state<number>(16);
  let alwaysUnderlineLinks = $state(false);
  let displayNameStyles = $state(true);

  // 2. Visual Density
  let uiDensity = $state<'compact' | 'default' | 'spacious'>('default');
  let chatMessageDisplay = $state<'default' | 'compact'>('compact');
  let spaceBetweenMessageGroups = $state<number>(0);
  let zoomLevel = $state<number>(100);

  // 3. Color & Contrast
  let saturationLevel = $state<number>(100);
  let applySaturationToCustomColors = $state(false);
  let highContrastMode = $state(false);
  let roleColorsDisplay = $state<'names' | 'none'>('names');

  // 4. Reduced Motion
  let enableReducedMotion = $state(false);
  let syncReducedMotionWithComputer = $state(true);
  let minNotificationDuration = $state<number>(3);
  let playGifsWhenFocused = $state(true);
  let playAnimatedEmoji = $state(true);
  let playStickerAnimations = $state<'always' | 'interaction' | 'never'>('never');

  // 5. Audio & Screen Reader
  let ttsRate = $state<number>(1.0);
  let showImageDescriptions = $state(false);
  let useLegacyChatInput = $state(false);

  function playTtsPreview() {
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(
        'Aqui está uma demonstração da velocidade de leitura em voz alta no Loqui.',
      );
      utterance.rate = ttsRate;
      window.speechSynthesis.speak(utterance);
    } else {
      alert(`Velocidade de leitura TTS configurada para x${ttsRate.toFixed(1)}`);
    }
  }

  function navigateToAccessibilitySection(section: AccessibilitySubSection) {
    activeAccessibilitySection = section;
    appState.setSettingsTab('accessibility');
    const el = document.getElementById(section);
    if (el) {
      el.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }

  // Estados de Keybinds e Sistema (Capturas de Tela)
  let autoStartOnBoot = $state(false);
  let minimizeToTray = $state(true);
  let hardwareAcceleration = $state(true);
  let isCapturingTrace = $state(false);
  let traceCaptured = $state(false);

  interface CustomKeybind {
    id: string;
    action: string;
    key: string;
  }

  let customKeybinds = $state<CustomKeybind[]>([]);
  let isAddingCustomKeybind = $state(false);
  let newKeybindAction = $state('Push to Talk');
  let newKeybindKey = $state('');

  function handleAddCustomKeybind() {
    if (!newKeybindKey) return;
    customKeybinds.push({
      id: `kb_${Date.now()}`,
      action: newKeybindAction,
      key: newKeybindKey,
    });
    newKeybindKey = '';
    isAddingCustomKeybind = false;
  }

  function handleCaptureTrace() {
    isCapturingTrace = true;
    setTimeout(() => {
      isCapturingTrace = false;
      traceCaptured = true;
      setTimeout(() => {
        traceCaptured = false;
      }, 4000);
    }, 2500);
  }

  // Estados de Idioma & Hora (Language & Time - 8 Capturas de Tela)
  interface LanguageOption {
    code: string;
    flag: string;
    nativeName: string;
    englishName: string;
  }

  const AVAILABLE_LANGUAGES: LanguageOption[] = [
    { code: 'da', flag: '🇩🇰', nativeName: 'Dansk', englishName: 'Danish' },
    { code: 'de', flag: '🇩🇪', nativeName: 'Deutsch', englishName: 'German' },
    { code: 'en-GB', flag: '🇬🇧', nativeName: 'English, UK', englishName: 'English, UK' },
    { code: 'en-US', flag: '🇺🇸', nativeName: 'English, US', englishName: 'English, US' },
    { code: 'es-ES', flag: '🇪🇸', nativeName: 'Español', englishName: 'Spanish' },
    { code: 'es-419', flag: '🇲🇽', nativeName: 'Español, LATAM', englishName: 'Spanish, LATAM' },
    { code: 'fr', flag: '🇫🇷', nativeName: 'Français', englishName: 'French' },
    { code: 'hr', flag: '🇭🇷', nativeName: 'Hrvatski', englishName: 'Croatian' },
    { code: 'it', flag: '🇮🇹', nativeName: 'Italiano', englishName: 'Italian' },
    { code: 'lt', flag: '🇱🇹', nativeName: 'Lietuviškai', englishName: 'Lithuanian' },
    { code: 'hu', flag: '🇭🇺', nativeName: 'Magyar', englishName: 'Hungarian' },
    { code: 'nl', flag: '🇳🇱', nativeName: 'Nederlands', englishName: 'Dutch' },
    { code: 'no', flag: '🇳🇴', nativeName: 'Norsk', englishName: 'Norwegian' },
    { code: 'pl', flag: '🇵🇱', nativeName: 'Polski', englishName: 'Polish' },
    {
      code: 'pt-BR',
      flag: '🇧🇷',
      nativeName: 'Português do Brasil',
      englishName: 'Portuguese, Brazilian',
    },
    { code: 'ro', flag: '🇷🇴', nativeName: 'Română', englishName: 'Romanian, Romania' },
    { code: 'fi', flag: '🇫🇮', nativeName: 'Suomi', englishName: 'Finnish' },
    { code: 'sv-SE', flag: '🇸🇪', nativeName: 'Svenska', englishName: 'Swedish' },
    { code: 'vi', flag: '🇻🇳', nativeName: 'Tiếng Việt', englishName: 'Vietnamese' },
    { code: 'tr', flag: '🇹🇷', nativeName: 'Türkçe', englishName: 'Turkish' },
    { code: 'cs', flag: '🇨🇿', nativeName: 'Čeština', englishName: 'Czech' },
    { code: 'el', flag: '🇬🇷', nativeName: 'Ελληνικά', englishName: 'Greek' },
    { code: 'bg', flag: '🇧🇬', nativeName: 'български', englishName: 'Bulgarian' },
    { code: 'ru', flag: '🇷🇺', nativeName: 'Русский', englishName: 'Russian' },
    { code: 'uk', flag: '🇺🇦', nativeName: 'Українська', englishName: 'Ukrainian' },
    { code: 'hi', flag: '🇮🇳', nativeName: 'हिंदी', englishName: 'Hindi' },
    { code: 'th', flag: '🇹🇭', nativeName: 'ไทย', englishName: 'Thai' },
    { code: 'zh-CN', flag: '🇨🇳', nativeName: '中文', englishName: 'Chinese, China' },
    { code: 'ja', flag: '🇯🇵', nativeName: '日本語', englishName: 'Japanese' },
    { code: 'zh-TW', flag: '🇹🇼', nativeName: '繁體中文', englishName: 'Chinese, Taiwan' },
    { code: 'ko', flag: '🇰🇷', nativeName: '한국어', englishName: 'Korean' },
  ];

  let selectedLanguageCode = $state('en-US');
  let isLanguageDropdownOpen = $state(false);
  let timeFormat = $state<'auto' | '12h' | '24h'>('auto');

  let selectedLanguage = $derived(
    AVAILABLE_LANGUAGES.find((l) => l.code === selectedLanguageCode) || AVAILABLE_LANGUAGES[3],
  );

  function selectLanguage(code: string) {
    selectedLanguageCode = code;
    isLanguageDropdownOpen = false;
  }

  // Estados de Jogos Registrados (Registered Games - Captura de Tela)
  interface RegisteredGame {
    id: string;
    name: string;
    lastPlayed: string;
    enabled: boolean;
  }

  let addedGames = $state<RegisteredGame[]>([
    {
      id: 'rg_1',
      name: 'TaskBarHero',
      lastPlayed: '3 months ago',
      enabled: true,
    },
  ]);
  let isAddGameDialogOpen = $state(false);
  let newGameNameInput = $state('');

  function handleAddGame() {
    if (!newGameNameInput.trim()) return;
    addedGames.push({
      id: `rg_${Date.now()}`,
      name: newGameNameInput.trim(),
      lastPlayed: 'Just now',
      enabled: true,
    });
    newGameNameInput = '';
    isAddGameDialogOpen = false;
  }

  function handleToggleGame(id: string) {
    const game = addedGames.find((g) => g.id === id);
    if (game) {
      game.enabled = !game.enabled;
    }
  }

  function handleRemoveGame(id: string) {
    addedGames = addedGames.filter((g) => g.id !== id);
  }

  // Estados de Privacidade de Atividade (Activity Privacy - Capturas de Tela)
  let shareMyActivity = $state(true);
  let shareWhenComeOnline = $state(true);
  let shareWhenStartStreaming = $state(true);

  type ShareModeOption = 'all' | 'small' | 'none';
  let shareMode = $state<ShareModeOption>('all');
  let serverSearchQuery = $state('');

  interface ActivityServer {
    id: string;
    name: string;
    members: string;
    enabled: boolean;
    initials: string;
    bg?: string;
  }

  let activityServers = $state<ActivityServer[]>([
    {
      id: 'as_1',
      name: 'Stardew Valley',
      members: '316,795 members',
      enabled: true,
      initials: 'SDV',
      bg: '#c9783e',
    },
    {
      id: 'as_2',
      name: 'Kc AI Labs',
      members: '1,282 members',
      enabled: false,
      initials: 'KC',
      bg: '#3a3a3c',
    },
    {
      id: 'as_3',
      name: 'KICK Streaming',
      members: '138,720 members',
      enabled: false,
      initials: 'K',
      bg: '#53fc18',
    },
    {
      id: 'as_4',
      name: 'MACABRO_PRO',
      members: '9 members',
      enabled: false,
      initials: 'MP',
      bg: '#2f3136',
    },
    {
      id: 'as_5',
      name: 'The Hunter Live.',
      members: '5 members',
      enabled: true,
      initials: 'TH',
      bg: '#4a6741',
    },
    {
      id: 'as_6',
      name: 'Square Cloud #100k',
      members: '103,704 members',
      enabled: false,
      initials: 'SC',
      bg: '#1e1e24',
    },
    {
      id: 'as_7',
      name: 'Counter-Strike Discord | CSGO & CS2',
      members: '471,894 members',
      enabled: true,
      initials: 'CS',
      bg: '#de9b35',
    },
    {
      id: 'as_8',
      name: 'Hora de Codar',
      members: '16,980 members',
      enabled: true,
      initials: 'HC',
      bg: '#0070f3',
    },
    {
      id: 'as_9',
      name: 'Call of Duty Brasil: WARZONE',
      members: '72,293 members',
      enabled: true,
      initials: 'WZ',
      bg: '#101010',
    },
    {
      id: 'as_10',
      name: 'English',
      members: '84,102 members',
      enabled: true,
      initials: 'EN',
      bg: '#cf142b',
    },
    {
      id: 'as_11',
      name: 'Rocketseat',
      members: '241,500 members',
      enabled: false,
      initials: 'RS',
      bg: '#8257e5',
    },
    {
      id: 'as_12',
      name: 'Autodidatas em Inglês',
      members: '34,120 members',
      enabled: false,
      initials: 'AI',
      bg: '#3498db',
    },
  ]);

  let showAllActivityServers = $state(false);

  let filteredActivityServers = $derived(
    activityServers.filter((s) => s.name.toLowerCase().includes(serverSearchQuery.toLowerCase())),
  );

  let visibleActivityServers = $derived(
    showAllActivityServers ? filteredActivityServers : filteredActivityServers.slice(0, 9),
  );

  function handleToggleAllActivityServers() {
    const allOn = activityServers.every((s) => s.enabled);
    activityServers.forEach((s) => {
      s.enabled = !allOn;
    });
  }

  let allowFriendsJoinGame = $state(true);
  let allowVoiceChannelParticipantsJoinGame = $state(true);

  // Estados de Conexões e Aplicativos Autorizados (Connections & Authorized Apps - Capturas)
  interface SocialConnectionPlatform {
    id: string;
    name: string;
    color: string;
    icon: string;
  }

  const CONNECTION_PLATFORMS: SocialConnectionPlatform[] = [
    { id: 'riot', name: 'Riot Games', color: '#d13639', icon: '🎮' },
    { id: 'battlenet', name: 'Battle.net', color: '#00aeff', icon: '❄️' },
    { id: 'bluesky', name: 'Bluesky', color: '#1185fe', icon: '🦋' },
    { id: 'domain', name: 'Domain', color: '#5865f2', icon: '🌐' },
    { id: 'paypal', name: 'PayPal', color: '#003087', icon: '🅿️' },
    { id: 'reddit', name: 'Reddit', color: '#ff4500', icon: '🤖' },
    { id: 'twitter', name: 'X', color: '#000000', icon: '𝕏' },
    { id: 'ebay', name: 'eBay', color: '#e53238', icon: '🛍️' },
    { id: 'crunchyroll', name: 'Crunchyroll', color: '#f47521', icon: '🍥' },
    { id: 'playstation', name: 'PlayStation Network', color: '#003791', icon: '🎮' },
    { id: 'spotify', name: 'Spotify', color: '#1ed760', icon: '🟢' },
    { id: 'xbox', name: 'Xbox', color: '#107c10', icon: '🎮' },
    { id: 'amazonmusic', name: 'Amazon Music', color: '#00a8e1', icon: '🎵' },
    { id: 'faceit', name: 'Faceit', color: '#ff5500', icon: '🎯' },
    { id: 'epicgames', name: 'Epic Games', color: '#313131', icon: '⚡' },
    { id: 'facebook', name: 'Facebook', color: '#1877f2', icon: '👥' },
    { id: 'github', name: 'GitHub', color: '#24292e', icon: '🐙' },
    { id: 'roblox', name: 'Roblox', color: '#000000', icon: '🟥' },
    { id: 'twitch', name: 'Twitch', color: '#9146ff', icon: '🟣' },
    { id: 'youtube', name: 'YouTube', color: '#ff0000', icon: '🔴' },
    { id: 'steam', name: 'Steam', color: '#171a21', icon: '🎮' },
  ];

  interface ConnectedAccount {
    id: string;
    platform: string;
    username: string;
    subtext: string;
    detailsBadge: string;
    displayOnProfile: boolean;
    displayDetailsOnProfile: boolean;
  }

  let connectedAccounts = $state<ConnectedAccount[]>([
    {
      id: 'ca_steam',
      platform: 'Steam',
      username: 'honey dick',
      subtext: 'Steam',
      detailsBadge: '11 items • 9 items • Member since Oct 17, 2021',
      displayOnProfile: true,
      displayDetailsOnProfile: true,
    },
  ]);

  let connectionNotification = $state<string | null>(null);

  function handleConnectPlatform(p: SocialConnectionPlatform) {
    if (connectedAccounts.some((c) => c.platform.toLowerCase() === p.name.toLowerCase())) {
      connectionNotification = `Você já possui uma conta de ${p.name} conectada!`;
    } else {
      connectedAccounts.push({
        id: `ca_${p.id}_${Date.now()}`,
        platform: p.name,
        username: `${appState.currentUser.username}_${p.id}`,
        subtext: p.name,
        detailsBadge: 'Conectado agora • Conta verificada',
        displayOnProfile: true,
        displayDetailsOnProfile: true,
      });
      connectionNotification = `Conta de ${p.name} vinculada com sucesso!`;
    }
    setTimeout(() => {
      connectionNotification = null;
    }, 3500);
  }

  function handleDisconnectAccount(id: string) {
    connectedAccounts = connectedAccounts.filter((c) => c.id !== id);
  }

  interface AuthorizedApp {
    id: string;
    name: string;
    description: string;
    icon: string;
    permissions: string[];
  }

  let authorizedAppsSearch = $state('');
  let authorizedApps = $state<AuthorizedApp[]>([
    {
      id: 'app_1',
      name: 'monza',
      description: 'A bot for fast racing stats, leaderboards, and car setups.',
      icon: '🏎️',
      permissions: ['Access your username and avatar', 'Know what servers you are in'],
    },
    {
      id: 'app_2',
      name: 'Wordle',
      description: 'Daily word puzzle game companion for voice channels and DMs.',
      icon: '🟩',
      permissions: ['Access your basic profile', 'Create activities in voice channels'],
    },
  ]);

  let filteredAuthorizedApps = $derived(
    authorizedApps.filter((a) => a.name.toLowerCase().includes(authorizedAppsSearch.toLowerCase())),
  );

  function handleDeauthorizeApp(id: string) {
    authorizedApps = authorizedApps.filter((a) => a.id !== id);
  }

  // Estados de Desenvolvedor (Developer Mode - Captura de Tela)
  let developerMode = $state(true);
  let applicationTestMode = $state(false);
  let developerAppId = $state('');
  let devFeedback = $state<string | null>(null);

  function handleSaveAppTestMode() {
    if (!developerAppId.trim()) return;
    devFeedback = `Modo de teste ativado para a aplicação ID: ${developerAppId}`;
    setTimeout(() => {
      devFeedback = null;
    }, 3500);
  }

  function playAudioCue(sound: 'deafen' | 'undeafen' | 'mute' | 'unmute') {
    try {
      const ctx = new (
        window.AudioContext ||
        (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext
      )();
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.connect(gain);
      gain.connect(ctx.destination);

      if (sound === 'mute') {
        osc.frequency.setValueAtTime(460, ctx.currentTime);
        osc.frequency.exponentialRampToValueAtTime(320, ctx.currentTime + 0.12);
      } else if (sound === 'unmute') {
        osc.frequency.setValueAtTime(320, ctx.currentTime);
        osc.frequency.exponentialRampToValueAtTime(480, ctx.currentTime + 0.12);
      } else if (sound === 'deafen') {
        osc.frequency.setValueAtTime(540, ctx.currentTime);
        osc.frequency.exponentialRampToValueAtTime(260, ctx.currentTime + 0.15);
      } else {
        osc.frequency.setValueAtTime(260, ctx.currentTime);
        osc.frequency.exponentialRampToValueAtTime(540, ctx.currentTime + 0.15);
      }

      gain.gain.setValueAtTime(0.12, ctx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.15);
      osc.start();
      osc.stop(ctx.currentTime + 0.15);
    } catch {
      // Fallback
    }
  }

  function handleKeyCapture(event: KeyboardEvent) {
    if (event.key === 'Escape') {
      if (isRecordingKey) {
        isRecordingKey = false;
        return;
      }
      appState.closeSettings();
      return;
    }

    if (!isRecordingKey) return;
    event.preventDefault();
    appState.updateAudioSettings({ pushToTalkKey: event.code });
    isRecordingKey = false;
  }

  function handleModeChange(mode: InputMode) {
    appState.updateAudioSettings({ inputMode: mode });
  }

  function toggleNoiseSuppression() {
    appState.updateAudioSettings({
      noiseSuppressionEnabled: !appState.audioSettings.noiseSuppressionEnabled,
    });
  }

  function toggleEchoCancellation() {
    appState.updateAudioSettings({
      echoCancellationEnabled: !appState.audioSettings.echoCancellationEnabled,
    });
  }

  function toggleAutomaticGainControl() {
    appState.updateAudioSettings({
      automaticGainControl: !appState.audioSettings.automaticGainControl,
    });
  }

  function toggleQualityOfService() {
    appState.updateAudioSettings({
      qualityOfService: !appState.audioSettings.qualityOfService,
    });
  }

  function toggleMicTest() {
    isTestingMic = !isTestingMic;
    if (isTestingMic) {
      testIntervalId = window.setInterval(() => {
        // Simula medidor de áudio ativo
        micVolumeMeter = Math.min(100, Math.floor(Math.random() * 60) + 20);
      }, 100);
    } else {
      if (testIntervalId) clearInterval(testIntervalId);
      micVolumeMeter = 0;
    }
  }
</script>

<svelte:window onkeydown={handleKeyCapture} />

{#if appState.isSettingsOpen}
  <div
    class="settings-overlay"
    role="dialog"
    aria-modal="true"
    aria-label="Configurações do Usuário"
  >
    <!-- Sidebar de Navegação das Configurações (Estilo Discord) -->
    <aside class="settings-sidebar">
      <div class="sidebar-inner">
        <!-- Campo de Pesquisa -->
        <div class="search-box">
          <svg
            width="14"
            height="14"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2.5"
          >
            <circle cx="11" cy="11" r="8" />
            <line x1="21" y1="21" x2="16.65" y2="16.65" />
          </svg>
          <input type="text" placeholder="Pesquisar" bind:value={searchQuery} />
        </div>

        <nav class="settings-nav">
          <!-- Grupo: Configurações de Usuário -->
          <div class="nav-section">
            <span class="section-title">Configurações de Usuário</span>

            <button
              class="nav-item"
              class:active={appState.activeSettingsTab === 'account'}
              onclick={() => appState.setSettingsTab('account')}
            >
              <svg
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2" />
                <circle cx="12" cy="7" r="4" />
              </svg>
              <span>Minha Conta</span>
            </button>

            <button
              class="nav-item sub-item"
              class:active={appState.activeSettingsTab === 'account'}
              onclick={() => appState.setSettingsTab('account')}
            >
              <span class="sub-line"></span>
              <span>Informações da Conta</span>
            </button>

            <button class="nav-item sub-item">
              <span class="sub-line"></span>
              <span>Senha & Segurança</span>
            </button>

            <button class="nav-item">
              <svg
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" />
              </svg>
              <span>Privacidade & Dados</span>
              <span class="new-pill">NOVO</span>
            </button>

            <!-- Permissões de Mensagens (Messaging Permissions) -->
            <button
              class="nav-item"
              class:active={appState.activeSettingsTab === 'messaging'}
              onclick={() => {
                appState.setSettingsTab('messaging');
                activeMessagingSection = 'content-filters';
              }}
            >
              <svg
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
                <path d="M8 10h.01M12 10h.01M16 10h.01" />
              </svg>
              <span>Messaging Permissions</span>
            </button>

            <!-- Sub-itens quando Messaging Permissions estiver ativa -->
            {#if appState.activeSettingsTab === 'messaging'}
              <button
                class="nav-item sub-item"
                class:active={activeMessagingSection === 'content-filters'}
                onclick={() => navigateToMessagingSection('content-filters')}
              >
                <span class="sub-line"></span>
                <span>Content Filters</span>
              </button>

              <button
                class="nav-item sub-item"
                class:active={activeMessagingSection === 'spam-filters'}
                onclick={() => navigateToMessagingSection('spam-filters')}
              >
                <span class="sub-line"></span>
                <span>Spam Filters</span>
              </button>

              <button
                class="nav-item sub-item"
                class:active={activeMessagingSection === 'direct-messages'}
                onclick={() => navigateToMessagingSection('direct-messages')}
              >
                <span class="sub-line"></span>
                <span>Direct Messages</span>
              </button>

              <button
                class="nav-item sub-item"
                class:active={activeMessagingSection === 'friend-requests'}
                onclick={() => navigateToMessagingSection('friend-requests')}
              >
                <span class="sub-line"></span>
                <span>Friend Requests</span>
              </button>

              <button
                class="nav-item sub-item"
                class:active={activeMessagingSection === 'connected-games'}
                onclick={() => navigateToMessagingSection('connected-games')}
              >
                <span class="sub-line"></span>
                <span>Connected Games</span>
              </button>
            {/if}

            <!-- Conexões / Connections & Authorized Apps -->
            <button
              class="nav-item"
              class:active={appState.activeSettingsTab === 'connections'}
              onclick={() => appState.setSettingsTab('connections')}
            >
              <svg
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71" />
                <path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71" />
              </svg>
              <span>Connections</span>
            </button>

            <button
              class="nav-item"
              class:active={appState.activeSettingsTab === 'notifications'}
              onclick={() => appState.setSettingsTab('notifications')}
            >
              <svg
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9" />
                <path d="M13.73 21a2 2 0 0 1-3.46 0" />
              </svg>
              <span>Notificações</span>
            </button>
          </div>

          <div class="section-divider"></div>

          <!-- Grupo: Experiência & Aplicativo -->
          <div class="nav-section">
            <span class="section-title">Experiência</span>

            <button
              class="nav-item"
              class:active={appState.activeSettingsTab === 'voice'}
              onclick={() => appState.setSettingsTab('voice')}
            >
              <svg
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z" />
                <path d="M19 10v2a7 7 0 0 1-14 0v-2" />
                <line x1="12" y1="19" x2="12" y2="22" />
              </svg>
              <span>Voz & Vídeo</span>
            </button>

            <button
              class="nav-item"
              class:active={appState.activeSettingsTab === 'appearance'}
              onclick={() => appState.setSettingsTab('appearance')}
            >
              <svg
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <circle cx="12" cy="12" r="10" />
                <path d="M12 2a14.5 14.5 0 0 0 0 20 10 10 0 0 0 0-20" />
              </svg>
              <span>Aparência</span>
            </button>

            <!-- Acessibilidade (Accessibility) -->
            <button
              class="nav-item"
              class:active={appState.activeSettingsTab === 'accessibility'}
              onclick={() => {
                appState.setSettingsTab('accessibility');
                activeAccessibilitySection = 'text-readability';
              }}
            >
              <svg
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <circle cx="12" cy="4" r="2" />
                <path d="m5 9 7 2 7-2" />
                <path d="m9 15 3 6 3-6" />
                <path d="M12 11v4" />
              </svg>
              <span>Accessibility</span>
            </button>

            <!-- Sub-itens quando Accessibility estiver ativa -->
            {#if appState.activeSettingsTab === 'accessibility'}
              <button
                class="nav-item sub-item"
                class:active={activeAccessibilitySection === 'text-readability'}
                onclick={() => navigateToAccessibilitySection('text-readability')}
              >
                <span class="sub-line"></span>
                <span>Text Readability</span>
              </button>

              <button
                class="nav-item sub-item"
                class:active={activeAccessibilitySection === 'visual-density'}
                onclick={() => navigateToAccessibilitySection('visual-density')}
              >
                <span class="sub-line"></span>
                <span>Visual Density</span>
              </button>

              <button
                class="nav-item sub-item"
                class:active={activeAccessibilitySection === 'color-contrast'}
                onclick={() => navigateToAccessibilitySection('color-contrast')}
              >
                <span class="sub-line"></span>
                <span>Color & Contrast</span>
              </button>

              <button
                class="nav-item sub-item"
                class:active={activeAccessibilitySection === 'reduced-motion'}
                onclick={() => navigateToAccessibilitySection('reduced-motion')}
              >
                <span class="sub-line"></span>
                <span>Reduced Motion</span>
              </button>

              <button
                class="nav-item sub-item"
                class:active={activeAccessibilitySection === 'audio-screen-reader'}
                onclick={() => navigateToAccessibilitySection('audio-screen-reader')}
              >
                <span class="sub-line"></span>
                <span>Audio & Screen Reader</span>
              </button>
            {/if}

            <button
              class="nav-item"
              class:active={appState.activeSettingsTab === 'keybinds'}
              onclick={() => appState.setSettingsTab('keybinds')}
            >
              <svg
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <rect x="2" y="4" width="20" height="16" rx="2" />
                <path
                  d="M6 8h.01M10 8h.01M14 8h.01M18 8h.01M6 12h.01M10 12h.01M14 12h.01M18 12h.01M7 16h10"
                />
              </svg>
              <span>Atalhos de Teclado</span>
            </button>

            <button
              class="nav-item"
              class:active={appState.activeSettingsTab === 'performance'}
              onclick={() => appState.setSettingsTab('performance')}
            >
              <svg
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2" />
              </svg>
              <span>Jogos & Desempenho</span>
            </button>

            <!-- Idioma & Hora (Language & Time) -->
            <button
              class="nav-item"
              class:active={appState.activeSettingsTab === 'language'}
              onclick={() => appState.setSettingsTab('language')}
            >
              <svg
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <circle cx="12" cy="12" r="10" />
                <line x1="2" y1="12" x2="22" y2="12" />
                <path
                  d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"
                />
              </svg>
              <span>Language & Time</span>
            </button>
          </div>

          <div class="section-divider"></div>

          <!-- Grupo: Configurações de Atividade -->
          <div class="nav-section">
            <span class="section-title">Configurações de Atividade</span>

            <!-- Activity Privacy -->
            <button
              class="nav-item"
              class:active={appState.activeSettingsTab === 'activity-privacy'}
              onclick={() => appState.setSettingsTab('activity-privacy')}
            >
              <svg
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" />
                <path d="M12 8v4" />
                <path d="M12 16h.01" />
              </svg>
              <span>Activity Privacy</span>
            </button>

            <!-- Registered Games -->
            <button
              class="nav-item"
              class:active={appState.activeSettingsTab === 'registered-games'}
              onclick={() => appState.setSettingsTab('registered-games')}
            >
              <svg
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <rect x="2" y="6" width="20" height="12" rx="2" />
                <path d="M6 12h4m-2-2v4" />
                <line x1="15" y1="11" x2="15" y2="11.01" />
                <line x1="18" y1="13" x2="18" y2="13.01" />
              </svg>
              <span>Registered Games</span>
            </button>
          </div>

          <div class="section-divider"></div>

          <!-- Grupo: Desenvolvedor -->
          <div class="nav-section">
            <span class="section-title">Desenvolvedor</span>

            <button
              class="nav-item"
              class:active={appState.activeSettingsTab === 'developer'}
              onclick={() => appState.setSettingsTab('developer')}
            >
              <svg
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <polyline points="16 18 22 12 16 6" />
                <polyline points="8 6 2 12 8 18" />
              </svg>
              <span>Developer</span>
            </button>
          </div>

          <div class="section-divider"></div>

          <!-- Grupo: Sistema e Sair -->
          <div class="nav-section">
            <button class="nav-item logout-btn" onclick={() => appState.closeSettings()}>
              <svg
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
              >
                <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
                <polyline points="16 17 21 12 16 7" />
                <line x1="21" y1="12" x2="9" y2="12" />
              </svg>
              <span>Sair da Conta</span>
            </button>
          </div>
        </nav>

        <!-- Rodapé da Sidebar -->
        <footer class="sidebar-footer">
          <div class="build-info">stable 1.0.0 (x64) • Loqui Core</div>
          <div class="build-links">Privacidade • Termos de Uso</div>
        </footer>
      </div>
    </aside>

    <!-- Conteúdo Principal da Aba Selecionada -->
    <main class="settings-content">
      <div class="content-wrapper">
        <!-- Botão de Fechar Estilo Discord (ESC) -->
        <div class="esc-wrapper">
          <button
            class="esc-btn"
            onclick={() => appState.closeSettings()}
            aria-label="Fechar configurações"
          >
            <svg
              width="18"
              height="18"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2.5"
            >
              <line x1="18" y1="6" x2="6" y2="18" />
              <line x1="6" y1="6" x2="18" y2="18" />
            </svg>
          </button>
          <span class="esc-text">ESC</span>
        </div>

        {#if appState.activeSettingsTab === 'voice'}
          <!-- ABA: VOZ & VÍDEO (COMPLETO CONFORME AS 4 IMAGENS DO DISCORD) -->
          <section class="tab-pane">
            <h1 class="page-title">Voice</h1>

            <!-- Microphone & Speaker -->
            <div class="grid-2-cols">
              <div class="field-item">
                <label for="mic-select" class="field-title">Microphone</label>
                <div class="select-wrapper">
                  <select id="mic-select" class="custom-select">
                    <option>USB Audio Device Mono</option>
                    <option>Realtek High Definition Audio</option>
                    <option>Headset Microphone (Audio Core)</option>
                  </select>
                </div>

                <div class="volume-slider-group">
                  <span class="slider-label">Microphone Volume</span>
                  <div class="slider-bar-track">
                    <input type="range" min="0" max="100" value="85" class="custom-range" />
                  </div>
                </div>
              </div>

              <div class="field-item">
                <label for="speaker-select" class="field-title">Speaker</label>
                <div class="select-wrapper">
                  <select id="speaker-select" class="custom-select">
                    <option>System Default: USB Audio Device Digital</option>
                    <option>Headphones (Realtek Audio)</option>
                    <option>High Definition Audio Device</option>
                  </select>
                </div>

                <div class="volume-slider-group">
                  <span class="slider-label">Speaker Volume</span>
                  <div class="slider-bar-track">
                    <input type="range" min="0" max="100" value="70" class="custom-range" />
                  </div>
                </div>
              </div>
            </div>

            <!-- Mic Test (Equalizer de barrinhas verticais da Imagem 4) -->
            <div class="mic-test-section">
              <div class="mic-test-top">
                <button
                  class="discord-btn-primary"
                  class:testing={isTestingMic}
                  onclick={toggleMicTest}
                >
                  {isTestingMic ? 'Stop Testing' : 'Mic Test'}
                </button>
                <button
                  type="button"
                  class="calib-btn-emerald"
                  onclick={() => appState.openAudioCalibration()}
                >
                  ⚡ Calibração Avançada de Microfone
                </button>
                <div class="bars-equalizer-track">
                  {#each Array(50) as _, i}
                    <div class="eq-bar" class:active={isTestingMic && i < micVolumeMeter / 2}></div>
                  {/each}
                </div>
              </div>
              <p class="help-text">
                Need help? Check out our <a
                  href="#guide"
                  onclick={(e) => e.preventDefault()}
                  class="blue-link"
                >
                  troubleshooting guide
                </a>.
              </p>
            </div>

            <div class="content-divider"></div>

            <!-- Input Profile (Imagem 4 & 3) -->
            <div class="setting-box">
              <span class="field-title">Input Profile</span>
              <div class="radio-options-list">
                <label class="radio-item-row">
                  <input
                    type="radio"
                    name="inputProfile"
                    checked={selectedInputProfile === 'isolation'}
                    onchange={() => (selectedInputProfile = 'isolation')}
                  />
                  <div class="radio-item-texts">
                    <span class="radio-main-title">Voice Isolation</span>
                    <span class="radio-sub-desc">
                      Just your beautiful voice: let Loqui cut through the noise
                    </span>
                  </div>
                </label>

                <label class="radio-item-row">
                  <input
                    type="radio"
                    name="inputProfile"
                    checked={selectedInputProfile === 'studio'}
                    onchange={() => (selectedInputProfile = 'studio')}
                  />
                  <div class="radio-item-texts">
                    <span class="radio-main-title">Studio</span>
                    <span class="radio-sub-desc">Pure audio: open mic with no processing</span>
                  </div>
                </label>

                <label class="radio-item-row">
                  <input
                    type="radio"
                    name="inputProfile"
                    checked={selectedInputProfile === 'custom'}
                    onchange={() => (selectedInputProfile = 'custom')}
                  />
                  <div class="radio-item-texts">
                    <span class="radio-main-title">Custom</span>
                    <span class="radio-sub-desc">
                      Advanced mode: give me all the buttons and dials!
                    </span>
                  </div>
                </label>
              </div>
            </div>

            <!-- Automatically Adjust Input Sensitivity (Imagem 3) -->
            <div class="setting-box">
              <div class="switch-row">
                <div class="switch-info">
                  <span class="switch-title">Automatically Adjust Input Sensitivity</span>
                  <span class="switch-desc">
                    Controls how much sound Loqui transmits from your mic. Speak to test your mic
                    — if the meter is filled, Loqui is transmitting your crystal clear voice.
                  </span>
                </div>
                <button
                  class="toggle-switch"
                  class:active={autoAdjustSensitivity}
                  onclick={() => (autoAdjustSensitivity = !autoAdjustSensitivity)}
                  role="switch"
                  aria-label="Ajustar sensibilidade automaticamente"
                  aria-checked={autoAdjustSensitivity}
                >
                  <span class="toggle-knob"></span>
                </button>
              </div>
              <div class="sensitivity-meter-track">
                <div
                  class="sensitivity-meter-fill"
                  style={`width: ${isTestingMic ? Math.min(100, micVolumeMeter + 20) : 40}%`}
                ></div>
              </div>
            </div>

            <!-- Noise Suppression (Krisp / RNNoise) (Imagem 3) -->
            <div class="setting-box">
              <label for="noise-suppr-select" class="field-title">Noise Suppression</label>
              <div class="noise-suppression-row">
                <p class="box-desc">
                  Reduces background noise from your mic. Powered by <strong>Krisp</strong>.
                </p>
                <select
                  id="noise-suppr-select"
                  class="custom-select narrow-select"
                  bind:value={noiseSuppressionProvider}
                >
                  <option value="krisp">Krisp</option>
                  <option value="rnnoise">RNNoise (Ultra-light)</option>
                  <option value="standard">Standard</option>
                  <option value="none">None</option>
                </select>
              </div>
              <div class="krisp-badge">
                <span class="krisp-logo">krisp</span>
              </div>
            </div>

            <!-- Echo Cancellation (Imagem 3) -->
            <div class="switch-row">
              <div class="switch-info">
                <span class="switch-title">Echo Cancellation</span>
              </div>
              <button
                class="toggle-switch"
                class:active={appState.audioSettings.echoCancellationEnabled}
                onclick={toggleEchoCancellation}
                role="switch"
                aria-label="Cancelamento de eco"
                aria-checked={appState.audioSettings.echoCancellationEnabled}
              >
                <span class="toggle-knob"></span>
              </button>
            </div>

            <!-- Push to Talk (Imagem 3) -->
            <div class="switch-row">
              <div class="switch-info">
                <span class="switch-title">Push to Talk</span>
                {#if appState.audioSettings.inputMode === 'push-to-talk'}
                  <div class="inline-keybind-config">
                    <span class="key-badge">
                      {isRecordingKey ? 'Press any key...' : appState.audioSettings.pushToTalkKey}
                    </span>
                    <button class="record-btn small" onclick={() => (isRecordingKey = true)}>
                      {isRecordingKey ? 'Listening...' : 'Edit Keybind'}
                    </button>
                  </div>
                {/if}
              </div>
              <button
                class="toggle-switch"
                class:active={appState.audioSettings.inputMode === 'push-to-talk'}
                onclick={() =>
                  handleModeChange(
                    appState.audioSettings.inputMode === 'push-to-talk'
                      ? 'voice-activity'
                      : 'push-to-talk',
                  )}
                role="switch"
                aria-label="Ativar Push to Talk"
                aria-checked={appState.audioSettings.inputMode === 'push-to-talk'}
              >
                <span class="toggle-knob"></span>
              </button>
            </div>

            <!-- Show Advanced Voice Settings Accordion (Imagem 3) -->
            <div class="accordion-item">
              <button
                class="accordion-header-btn"
                onclick={() => (showAdvancedVoice = !showAdvancedVoice)}
              >
                <div>
                  <span class="accordion-title">Show Advanced Voice Settings</span>
                  <span class="accordion-desc">
                    Automatic Gain Control, Advanced Voice Activity, Audio Device Suggestions, and
                    more
                  </span>
                </div>
                <div class="chevron-icon" class:expanded={showAdvancedVoice}>
                  <svg
                    width="20"
                    height="20"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2"
                  >
                    <polyline points="6 9 12 15 18 9" />
                  </svg>
                </div>
              </button>
              {#if showAdvancedVoice}
                <div class="accordion-body">
                  <div class="switch-row">
                    <span class="switch-title">Automatic Gain Control</span>
                    <button
                      class="toggle-switch"
                      class:active={appState.audioSettings.automaticGainControl}
                      onclick={toggleAutomaticGainControl}
                      aria-label="Automatic Gain Control"
                    >
                      <span class="toggle-knob"></span>
                    </button>
                  </div>
                  <div class="switch-row">
                    <span class="switch-title">Quality of Service High Packet Priority</span>
                    <button
                      class="toggle-switch"
                      class:active={appState.audioSettings.qualityOfService}
                      onclick={toggleQualityOfService}
                      aria-label="Quality of Service High Packet Priority"
                    >
                      <span class="toggle-knob"></span>
                    </button>
                  </div>
                </div>
              {/if}
            </div>

            <div class="content-divider"></div>

            <!-- Streaming (Imagem 3 & 2) -->
            <div class="setting-box">
              <h2 class="sub-section-title">Streaming</h2>
              <div class="switch-row">
                <div class="switch-info">
                  <span class="switch-title">Show Stream Previews</span>
                  <span class="switch-desc">
                    Allows others to see a preview of your stream before they join.
                  </span>
                </div>
                <button
                  class="toggle-switch"
                  class:active={showStreamPreviews}
                  onclick={() => (showStreamPreviews = !showStreamPreviews)}
                  role="switch"
                  aria-label="Show Stream Previews"
                  aria-checked={showStreamPreviews}
                >
                  <span class="toggle-knob"></span>
                </button>
              </div>

              <!-- Show Advanced Stream Settings Accordion (Imagem 2) -->
              <div class="accordion-item">
                <button
                  class="accordion-header-btn"
                  onclick={() => (showAdvancedStream = !showAdvancedStream)}
                >
                  <div>
                    <span class="accordion-title">Show Advanced Stream Settings</span>
                    <span class="accordion-desc">
                      Stream Attenuation and Stream Attenuation Strength
                    </span>
                  </div>
                  <div class="chevron-icon" class:expanded={showAdvancedStream}>
                    <svg
                      width="20"
                      height="20"
                      viewBox="0 0 24 24"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="2"
                    >
                      <polyline points="6 9 12 15 18 9" />
                    </svg>
                  </div>
                </button>
              </div>
            </div>

            <div class="content-divider"></div>

            <!-- Sounds (Imagem 2) -->
            <div class="setting-box">
              <h2 class="sub-section-title">Sounds</h2>

              <!-- Deafen -->
              <div class="switch-row">
                <div class="switch-info">
                  <span class="switch-title">Deafen</span>
                  <button class="preview-sound-link" onclick={() => playAudioCue('deafen')}>
                    Preview Sound
                  </button>
                </div>
                <button
                  class="toggle-switch"
                  class:active={soundsState.deafen}
                  onclick={() => (soundsState.deafen = !soundsState.deafen)}
                  role="switch"
                  aria-label="Som de Ensurdecer"
                  aria-checked={soundsState.deafen}
                >
                  <span class="toggle-knob"></span>
                </button>
              </div>

              <!-- Undeafen -->
              <div class="switch-row">
                <div class="switch-info">
                  <span class="switch-title">Undeafen</span>
                  <button class="preview-sound-link" onclick={() => playAudioCue('undeafen')}>
                    Preview Sound
                  </button>
                </div>
                <button
                  class="toggle-switch"
                  class:active={soundsState.undeafen}
                  onclick={() => (soundsState.undeafen = !soundsState.undeafen)}
                  role="switch"
                  aria-label="Som de Desativar Ensurdecer"
                  aria-checked={soundsState.undeafen}
                >
                  <span class="toggle-knob"></span>
                </button>
              </div>

              <!-- Mute -->
              <div class="switch-row">
                <div class="switch-info">
                  <span class="switch-title">Mute</span>
                  <button class="preview-sound-link" onclick={() => playAudioCue('mute')}>
                    Preview Sound
                  </button>
                </div>
                <button
                  class="toggle-switch"
                  class:active={soundsState.mute}
                  onclick={() => (soundsState.mute = !soundsState.mute)}
                  role="switch"
                  aria-label="Som de Mutar"
                  aria-checked={soundsState.mute}
                >
                  <span class="toggle-knob"></span>
                </button>
              </div>

              <!-- Unmute -->
              <div class="switch-row">
                <div class="switch-info">
                  <span class="switch-title">Unmute</span>
                  <button class="preview-sound-link" onclick={() => playAudioCue('unmute')}>
                    Preview Sound
                  </button>
                </div>
                <button
                  class="toggle-switch"
                  class:active={soundsState.unmute}
                  onclick={() => (soundsState.unmute = !soundsState.unmute)}
                  role="switch"
                  aria-label="Som de Desmutar"
                  aria-checked={soundsState.unmute}
                >
                  <span class="toggle-knob"></span>
                </button>
              </div>

              <!-- Show 18 more sounds Accordion (Imagem 2) -->
              <div class="accordion-item">
                <button
                  class="accordion-header-btn"
                  onclick={() => (showMoreSounds = !showMoreSounds)}
                >
                  <div>
                    <span class="accordion-title">Show 18 more sounds</span>
                    <span class="accordion-desc">
                      Camera On, Camera Off, Voice Disconnected, and more
                    </span>
                  </div>
                  <div class="chevron-icon" class:expanded={showMoreSounds}>
                    <svg
                      width="20"
                      height="20"
                      viewBox="0 0 24 24"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="2"
                    >
                      <polyline points="6 9 12 15 18 9" />
                    </svg>
                  </div>
                </button>
              </div>

              <!-- Related Settings: Notifications (Imagem 2) -->
              <div
                class="related-settings-card"
                onclick={() => appState.setSettingsTab('notifications')}
                role="button"
                tabindex="0"
                onkeydown={(e) => e.key === 'Enter' && appState.setSettingsTab('notifications')}
              >
                <div class="related-icon-box">
                  <svg
                    width="20"
                    height="20"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2"
                  >
                    <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9" />
                    <path d="M13.73 21a2 2 0 0 1-3.46 0" />
                  </svg>
                </div>
                <div class="related-texts">
                  <span class="related-title">Notifications</span>
                  <span class="related-desc">
                    Enable/disable sounds for new messages and incoming calls.
                  </span>
                </div>
                <div class="related-arrow">
                  <svg
                    width="20"
                    height="20"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2"
                  >
                    <polyline points="9 18 15 12 9 6" />
                  </svg>
                </div>
              </div>
            </div>

            <div class="content-divider"></div>

            <!-- Soundboard (Imagem 1 & 2) -->
            <div class="setting-box">
              <h2 class="sub-section-title">Soundboard</h2>
              <div class="soundboard-section">
                <span class="field-title">Soundboard Volume</span>
                <p class="box-desc">
                  Control how loud sounds are for you personally. <a
                    href="#learn"
                    class="blue-link"
                    onclick={(e) => e.preventDefault()}
                  >
                    Learn more about Soundboard volume.
                  </a>
                </p>
                <div class="slider-bar-track">
                  <input
                    type="range"
                    min="0"
                    max="100"
                    bind:value={soundboardVolume}
                    class="custom-range"
                  />
                </div>
              </div>

              <!-- Entrance Sounds (Imagem 1) -->
              <div class="entrance-sounds-box">
                <span class="field-title">Entrance Sounds</span>
                <p class="box-desc">
                  Choose a Soundboard sound to automatically play whenever you join a voice channel.
                  Right-click on a voice channel to join without playing your entrance sound. <a
                    href="#learn"
                    class="blue-link"
                    onclick={(e) => e.preventDefault()}
                  >
                    Learn More
                  </a>.
                </p>

                <div class="entrance-fields-grid">
                  <div class="entrance-field">
                    <label for="choose-server-select" class="mini-field-label">
                      Choose a Server
                    </label>
                    <select
                      id="choose-server-select"
                      class="custom-select"
                      bind:value={entranceServer}
                    >
                      <option value="all">All Servers</option>
                      {#each appState.servers as server (server.id)}
                        <option value={server.id}>{server.name}</option>
                      {/each}
                    </select>
                  </div>

                  <div class="entrance-field">
                    <span class="mini-field-label">Choose a sound 🚀</span>
                    <div class="sound-select-box">
                      <div class="sound-select-left">
                        <span>None</span>
                        <svg
                          width="16"
                          height="16"
                          viewBox="0 0 24 24"
                          fill="none"
                          stroke="currentColor"
                          stroke-width="2"
                        >
                          <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5" />
                          <path d="M15.54 8.46a5 5 0 0 1 0 7.07" />
                        </svg>
                      </div>
                      <button class="edit-sound-icon-btn" aria-label="Editar som">
                        <svg
                          width="15"
                          height="15"
                          viewBox="0 0 24 24"
                          fill="none"
                          stroke="currentColor"
                          stroke-width="2"
                        >
                          <path d="M17 3a2.828 2.828 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5L17 3z" />
                        </svg>
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div class="content-divider"></div>

            <!-- Advanced (Imagem 1) -->
            <div class="setting-box">
              <h2 class="sub-section-title">Advanced</h2>

              <!-- OpenH264 Video Codec -->
              <div class="switch-row">
                <div class="switch-info">
                  <span class="switch-title">
                    OpenH264 Video Codec provided by Cisco Systems, Inc.
                  </span>
                  <span class="switch-desc">
                    Turning this off will disable use of OpenH264 for video calls and media
                    playback. This may result in some media being unplayable.
                  </span>
                </div>
                <button
                  class="toggle-switch"
                  class:active={openH264Enabled}
                  onclick={() => (openH264Enabled = !openH264Enabled)}
                  role="switch"
                  aria-label="OpenH264 Video Codec"
                  aria-checked={openH264Enabled}
                >
                  <span class="toggle-knob"></span>
                </button>
              </div>

              <!-- Show Diagnostic Settings Accordion -->
              <div class="accordion-item">
                <button
                  class="accordion-header-btn"
                  onclick={() => (showDiagnosticSettings = !showDiagnosticSettings)}
                >
                  <div>
                    <span class="accordion-title">Show Diagnostic Settings</span>
                    <span class="accordion-desc">
                      Settings that collect technical data for Discord Support to analyze, such as
                      debug logging and audio recording
                    </span>
                  </div>
                  <div class="chevron-icon" class:expanded={showDiagnosticSettings}>
                    <svg
                      width="20"
                      height="20"
                      viewBox="0 0 24 24"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="2"
                    >
                      <polyline points="6 9 12 15 18 9" />
                    </svg>
                  </div>
                </button>
              </div>

              <!-- Reset all Voice & Video settings (Imagem 1) -->
              <div class="reset-settings-row">
                <div>
                  <span class="switch-title">Reset all Voice & Video settings</span>
                  <span class="switch-desc">
                    Return to the default set of Voice & Video settings.
                  </span>
                </div>
                <button
                  class="reset-btn"
                  onclick={() => {
                    appState.updateAudioSettings(DEFAULT_AUDIO_SETTINGS);
                    autoAdjustSensitivity = true;
                    selectedInputProfile = 'custom';
                  }}
                >
                  Reset
                </button>
              </div>
            </div>
          </section>
        {:else if appState.activeSettingsTab === 'account'}
          <!-- ABA: MINHA CONTA -->
          <section class="tab-pane">
            <h1 class="page-title">Minha Conta</h1>

            <div class="profile-card">
              <div class="profile-banner"></div>
              <div class="profile-body">
                <div class="profile-avatar-row">
                  <img src={appState.currentUser.avatarUrl} alt="Avatar" class="profile-avatar" />
                  <button
                    class="edit-profile-btn"
                    onclick={() => {
                      appState.closeSettings();
                      appState.openProfileEditor();
                    }}
                  >
                    Editar Perfil do Usuário
                  </button>
                </div>
                <div class="profile-details-box">
                  <div class="detail-row">
                    <div>
                      <span class="detail-label">Nome de Exibição</span>
                      <span class="detail-val">{appState.currentUser.displayName}</span>
                    </div>
                    <button
                      class="small-edit-btn"
                      onclick={() => {
                        appState.closeSettings();
                        appState.openProfileEditor();
                      }}
                    >
                      Editar
                    </button>
                  </div>
                  <div class="detail-row">
                    <div>
                      <span class="detail-label">Nome de Usuário</span>
                      <span class="detail-val">@{appState.currentUser.username}</span>
                    </div>
                    <button
                      class="small-edit-btn"
                      onclick={() => {
                        appState.closeSettings();
                        appState.openProfileEditor();
                      }}
                    >
                      Editar
                    </button>
                  </div>
                  <div class="detail-row">
                    <div>
                      <span class="detail-label">E-mail</span>
                      <span class="detail-val">{isEmailRevealed ? 'player@loqui.gg' : '••••••••@loqui.gg'}</span>
                    </div>
                    <button
                      class="small-edit-btn"
                      onclick={() => (isEmailRevealed = !isEmailRevealed)}
                    >
                      {isEmailRevealed ? 'Ocultar' : 'Revelar'}
                    </button>
                  </div>
                </div>
              </div>
            </div>

            <!-- SEÇÃO DE LINKS DO PERFIL (3 NO NORMAL / 6 NO LOQUI SPEED) -->
            <div class="setting-box profile-links-section">
              <div class="links-header-row">
                <div>
                  <h3 class="field-title">Links do Perfil & Redes Sociais</h3>
                  <p class="field-desc">
                    Exiba links para seus perfis de jogos e redes sociais na sua bio do Loqui.
                  </p>
                </div>
                <div
                  class="links-counter-badge"
                  class:speed={appState.currentUser.speedTier === 'speed_pro'}
                >
                  <span class="counter-text">
                    {(appState.currentUser.profileLinks || []).length} / {appState.currentUser
                      .speedTier === 'speed_pro'
                      ? 6
                      : 3} Links
                  </span>
                  <span class="plan-tag">
                    {appState.currentUser.speedTier === 'speed_pro'
                      ? '⚡ Speed Pro (6 Max)'
                      : 'Speed / Normal (3 Max)'}
                  </span>
                </div>
              </div>

              <!-- Lista de links atuais -->
              <div class="links-list">
                {#if (appState.currentUser.profileLinks || []).length === 0}
                  <div class="empty-links-state">
                    Nenhum link adicionado ainda. Adicione seus perfis abaixo!
                  </div>
                {:else}
                  {#each appState.currentUser.profileLinks || [] as link (link.id)}
                    <div class="link-item-row">
                      <div class="link-left">
                        <span class="platform-icon" title={link.platform}>
                          {getPlatformIcon(link.platform)}
                        </span>
                        <div class="link-texts">
                          <span class="link-label">{link.label}</span>
                          <a href={link.url} target="_blank" rel="noreferrer" class="link-url">
                            {link.url}
                          </a>
                        </div>
                      </div>
                      <button
                        class="remove-link-btn"
                        title="Remover link"
                        aria-label="Remover link"
                        onclick={() => handleRemoveProfileLink(link.id)}
                      >
                        <svg
                          width="16"
                          height="16"
                          viewBox="0 0 24 24"
                          fill="none"
                          stroke="currentColor"
                          stroke-width="2"
                        >
                          <path
                            d="M3 6h18m-2 0v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"
                          />
                        </svg>
                      </button>
                    </div>
                  {/each}
                {/if}
              </div>

              <!-- Formulário para adicionar link OU Banner de Limite/Upgrade -->
              {#if (appState.currentUser.profileLinks || []).length < (appState.currentUser.speedTier === 'speed_pro' ? 6 : 3)}
                <div class="add-link-form">
                  <span class="form-title">Adicionar Novo Link</span>
                  <div class="form-grid">
                    <div class="input-col">
                      <label for="platform-select" class="form-label">Plataforma</label>
                      <select id="platform-select" class="link-select" bind:value={newLinkPlatform}>
                        <option value="steam">🎮 Steam</option>
                        <option value="twitch">🟣 Twitch</option>
                        <option value="youtube">🔴 YouTube</option>
                        <option value="kick">🟢 Kick</option>
                        <option value="twitter">🐦 X (Twitter)</option>
                        <option value="instagram">📷 Instagram</option>
                        <option value="github">🐙 GitHub</option>
                        <option value="custom">🔗 Personalizado</option>
                      </select>
                    </div>

                    <div class="input-col">
                      <label for="link-label-input" class="form-label">Rótulo / Nome</label>
                      <input
                        id="link-label-input"
                        type="text"
                        placeholder="Ex: Steam Profile"
                        class="link-input"
                        bind:value={newLinkLabel}
                      />
                    </div>

                    <div class="input-col grow">
                      <label for="link-url-input" class="form-label">URL Completa</label>
                      <input
                        id="link-url-input"
                        type="url"
                        placeholder="https://..."
                        class="link-input"
                        bind:value={newLinkUrl}
                      />
                    </div>
                  </div>

                  <div class="form-actions">
                    <button class="add-link-submit-btn" onclick={handleAddProfileLink}>
                      + Adicionar Link
                    </button>
                  </div>
                </div>
              {:else if appState.currentUser.speedTier !== 'speed_pro'}
                <div class="speed-upgrade-callout">
                  <div class="callout-content">
                    <div class="callout-icon">⚡</div>
                    <div>
                      <h4 class="callout-title">Limite de 3 Links Atingido!</h4>
                      <p class="callout-text">
                        No plano normal o limite é de 3 links. Assine o <strong>
                          Loqui Speed Pro ($50/mês)
                        </strong>
                        para desbloquear até <strong>6 links sociais</strong>, badge VIP iluminado
                        no perfil e transmissões em 4K 60fps!
                      </p>
                    </div>
                  </div>
                  <button
                    class="callout-cta-btn"
                    onclick={() => {
                      appState.closeSettings();
                      appState.setHomeTab('speed');
                    }}
                  >
                    🚀 Obter Speed Pro ($50)
                  </button>
                </div>
              {:else}
                <div class="speed-max-notice">
                  ✓ Você atingiu a capacidade máxima de 6 links sociais do Loqui Speed Pro!
                </div>
              {/if}

              {#if linkFeedbackMsg}
                <div
                  class="feedback-msg"
                  class:error={linkFeedbackMsg.type === 'error'}
                  class:success={linkFeedbackMsg.type === 'success'}
                >
                  {linkFeedbackMsg.text}
                </div>
              {/if}
            </div>
          </section>
        {:else if appState.activeSettingsTab === 'messaging'}
          <!-- ABA: MESSAGING PERMISSIONS (EXATAMENTE COMO NAS CAPTURAS DE TELA) -->
          <section class="tab-pane messaging-permissions-pane">
            <!-- 1. CONTENT FILTERS -->
            <div id="content-filters" class="messaging-sub-section">
              <h1 class="page-title">Content Filters</h1>

              <div class="setting-box">
                <span class="field-title">Sensitive content filters</span>
                <p class="field-desc">
                  Choose how you want to see image-based media detected by Loqui's sensitive content
                  filters.
                  <a
                    href="#learn-more"
                    class="inline-link"
                    onclick={(e) => {
                      e.preventDefault();
                      alert('Filtro de Conteúdo Loqui ativado em tempo real.');
                    }}
                  >
                    Learn more
                  </a>
                </p>

                <!-- Matriz de Filtros de Conteúdo -->
                <div class="sensitive-filter-matrix">
                  <div class="filter-category-tabs">
                    <button
                      class="filter-cat-btn"
                      class:active={mediaFilterType === 'mature'}
                      onclick={() => (mediaFilterType = 'mature')}
                    >
                      Mature Sexual Media
                    </button>
                    <button
                      class="filter-cat-btn"
                      class:active={mediaFilterType === 'graphic'}
                      onclick={() => (mediaFilterType = 'graphic')}
                    >
                      Graphic Media
                    </button>
                  </div>

                  <div class="filter-rules-col">
                    <div class="filter-rule-row">
                      <span class="rule-label">Direct messages from friends</span>
                      <div class="action-select-wrap">
                        <select class="action-select" bind:value={dmFriendsMediaAction}>
                          <option value="show">👁️ Show</option>
                          <option value="block">🚫 Block</option>
                        </select>
                      </div>
                    </div>

                    <div class="filter-rule-row">
                      <span class="rule-label">Direct messages from others</span>
                      <div class="action-select-wrap">
                        <select class="action-select" bind:value={dmOthersMediaAction}>
                          <option value="block">🚫 Block</option>
                          <option value="show">👁️ Show</option>
                        </select>
                      </div>
                    </div>

                    <div class="filter-rule-row">
                      <span class="rule-label">Messages in server channels</span>
                      <div class="action-select-wrap">
                        <select class="action-select" bind:value={serverChannelsMediaAction}>
                          <option value="show">👁️ Show</option>
                          <option value="block">🚫 Block</option>
                        </select>
                      </div>
                    </div>
                  </div>
                </div>

                <p class="helper-subtext">
                  {#if mediaFilterType === 'mature'}
                    Helps detect image-based media that may contain sexually explicit or suggestive
                    material involving adults.
                  {:else}
                    Helps detect image-based media that may contain violent or graphic content.
                  {/if}
                </p>
              </div>

              <!-- Switches de Idade / Comandos -->
              <div class="setting-box">
                <div class="switch-row">
                  <div class="switch-info">
                    <span class="switch-title">
                      Allow access to age-restricted commands from apps in DMs
                    </span>
                    <span class="switch-desc">
                      Allows people 18+ to access commands marked as age-restricted in DMs. Applies
                      to all apps.
                    </span>
                  </div>
                  <button
                    class="toggle-switch"
                    class:active={allowAgeRestrictedCommandsInDMs}
                    role="switch"
                    aria-label="Allow access to age-restricted commands in DMs"
                    aria-checked={allowAgeRestrictedCommandsInDMs}
                    onclick={() =>
                      (allowAgeRestrictedCommandsInDMs = !allowAgeRestrictedCommandsInDMs)}
                  >
                    <span class="toggle-knob"></span>
                  </button>
                </div>

                <div class="switch-row">
                  <div class="switch-info">
                    <span class="switch-title">Allow access to age-restricted servers on iOS</span>
                    <span class="switch-desc">
                      Access age-restricted servers (18+) on iOS devices, after joining them on
                      desktop.
                    </span>
                  </div>
                  <button
                    class="toggle-switch"
                    class:active={allowAgeRestrictedServersIOS}
                    role="switch"
                    aria-label="Allow access to age-restricted servers on iOS"
                    aria-checked={allowAgeRestrictedServersIOS}
                    onclick={() => (allowAgeRestrictedServersIOS = !allowAgeRestrictedServersIOS)}
                  >
                    <span class="toggle-knob"></span>
                  </button>
                </div>
              </div>

              <!-- Related Settings: Appearance -->
              <div class="related-settings-block">
                <span class="related-title">Related Settings</span>
                <button
                  class="related-card-btn"
                  onclick={() => appState.setSettingsTab('appearance')}
                >
                  <div class="related-icon-box">
                    <svg
                      width="20"
                      height="20"
                      viewBox="0 0 24 24"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="2"
                    >
                      <circle cx="12" cy="12" r="10" />
                      <path d="M12 2a14.5 14.5 0 0 0 0 20 10 10 0 0 0 0-20" />
                    </svg>
                  </div>
                  <div class="related-info">
                    <span class="related-name">Appearance</span>
                    <span class="related-sub">Show/hide media in chat, spoiler content</span>
                  </div>
                  <svg
                    class="chevron-icon"
                    width="18"
                    height="18"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2"
                  >
                    <path d="m9 18 6-6-6-6" />
                  </svg>
                </button>
              </div>
            </div>

            <div class="pane-divider"></div>

            <!-- 2. SPAM FILTERS -->
            <div id="spam-filters" class="messaging-sub-section">
              <h2 class="sub-page-title">Spam Filters</h2>

              <div class="setting-box">
                <span class="field-title">Automatically filter suspected spam messages</span>
                <p class="field-desc">
                  Loqui can filter out some messages that contain spam. These messages go to your
                  Spam inbox.
                </p>

                <div class="radio-group-vertical">
                  <label class="radio-option">
                    <input
                      type="radio"
                      name="spam-filter-group"
                      value="all"
                      checked={spamFilterOption === 'all'}
                      onchange={() => (spamFilterOption = 'all')}
                    />
                    <span class="radio-custom"></span>
                    <span class="radio-label-text">Filter all spam</span>
                  </label>

                  <label class="radio-option">
                    <input
                      type="radio"
                      name="spam-filter-group"
                      value="non-friends"
                      checked={spamFilterOption === 'non-friends'}
                      onchange={() => (spamFilterOption = 'non-friends')}
                    />
                    <span class="radio-custom"></span>
                    <span class="radio-label-text">
                      Filter messages from non-friends (Recommended)
                    </span>
                  </label>

                  <label class="radio-option">
                    <input
                      type="radio"
                      name="spam-filter-group"
                      value="none"
                      checked={spamFilterOption === 'none'}
                      onchange={() => (spamFilterOption = 'none')}
                    />
                    <span class="radio-custom"></span>
                    <span class="radio-label-text">Don't filter spam</span>
                  </label>
                </div>
              </div>
            </div>

            <div class="pane-divider"></div>

            <!-- 3. DIRECT MESSAGE (DM) PERMISSIONS -->
            <div id="direct-messages" class="messaging-sub-section">
              <h2 class="sub-page-title">Direct Message (DM) Permissions</h2>

              <div class="setting-box">
                <!-- Seletor de Servidor -->
                <div class="server-scope-dropdown-wrap">
                  <div class="server-scope-box">
                    <div class="scope-icon">
                      <svg width="18" height="18" viewBox="0 0 24 24" fill="#5865f2">
                        <path
                          d="M20.317 4.37a19.791 19.791 0 0 0-4.885-1.515.074.074 0 0 0-.079.037c-.21.375-.444.864-.608 1.25a18.27 18.27 0 0 0-5.487 0 12.64 12.64 0 0 0-.617-1.25.077.077 0 0 0-.079-.037A19.736 19.736 0 0 0 3.677 4.37a.07.07 0 0 0-.032.027C.533 9.046-.32 13.58.099 18.057a.082.082 0 0 0 .031.057 19.9 19.9 0 0 0 5.993 3.03.078.078 0 0 0 .084-.028 14.09 14.09 0 0 0 1.226-1.994.076.076 0 0 0-.041-.106 13.107 13.107 0 0 1-1.872-.892.077.077 0 0 1-.008-.128 10.2 10.2 0 0 0 .372-.292.074.074 0 0 1 .077-.01c3.929 1.793 8.18 1.793 12.061 0a.074.074 0 0 1 .078.01c.12.098.246.198.373.292a.077.077 0 0 1-.006.127 12.299 12.299 0 0 1-1.873.893.077.077 0 0 0-.041.107c.36.698.772 1.362 1.225 1.993a.076.076 0 0 0 .084.028 19.839 19.839 0 0 0 6.002-3.03.077.077 0 0 0 .032-.054c.5-5.177-.838-9.674-3.549-13.66a.061.061 0 0 0-.031-.028zM8.02 15.33c-1.183 0-2.157-1.085-2.157-2.419 0-1.333.956-2.419 2.157-2.419 1.21 0 2.176 1.096 2.157 2.42 0 1.333-.956 2.418-2.157 2.418zm7.975 0c-1.183 0-2.157-1.085-2.157-2.419 0-1.333.955-2.419 2.157-2.419 1.21 0 2.176 1.096 2.157 2.42 0 1.333-.946 2.418-2.157 2.418z"
                        />
                      </svg>
                    </div>
                    <select class="server-scope-select" bind:value={dmPermissionsServer}>
                      <option value="all">All servers</option>
                      {#each appState.servers as s}
                        <option value={s.id}>{s.name}</option>
                      {/each}
                    </select>
                  </div>
                </div>

                <div class="switch-row">
                  <div class="switch-info">
                    <span class="switch-title">Direct Messages</span>
                    <span class="switch-desc">Allow DMs from other server members</span>
                  </div>
                  <button
                    class="toggle-switch"
                    class:active={allowDMsFromServerMembers}
                    role="switch"
                    aria-label="Allow DMs from other server members"
                    aria-checked={allowDMsFromServerMembers}
                    onclick={() => (allowDMsFromServerMembers = !allowDMsFromServerMembers)}
                  >
                    <span class="toggle-knob"></span>
                  </button>
                </div>

                <div class="switch-row">
                  <div class="switch-info">
                    <span class="switch-title">Message requests</span>
                    <span class="switch-desc">
                      Filter messages from server members you may not know.
                      <a
                        href="#message-requests-learn"
                        class="inline-link"
                        onclick={(e) => {
                          e.preventDefault();
                          alert('Solicitações de mensagem protegidas');
                        }}
                      >
                        Learn more
                      </a>
                    </span>
                  </div>
                  <button
                    class="toggle-switch"
                    class:active={filterMessageRequests}
                    role="switch"
                    aria-label="Filter message requests"
                    aria-checked={filterMessageRequests}
                    onclick={() => (filterMessageRequests = !filterMessageRequests)}
                  >
                    <span class="toggle-knob"></span>
                  </button>
                </div>
              </div>
            </div>

            <div class="pane-divider"></div>

            <!-- 4. FRIEND REQUEST PERMISSIONS -->
            <div id="friend-requests" class="messaging-sub-section">
              <h2 class="sub-page-title">Friend Request Permissions</h2>
              <p class="field-desc">
                Control who can send you friend requests and how they appear.
              </p>

              <div class="setting-box">
                <span class="field-title">Allow Friend Requests from...</span>

                <div class="switch-row">
                  <div class="switch-info">
                    <span class="switch-title">Everyone</span>
                  </div>
                  <button
                    class="toggle-switch"
                    class:active={friendRequestsFromEveryone}
                    role="switch"
                    aria-label="Allow Friend Requests from Everyone"
                    aria-checked={friendRequestsFromEveryone}
                    onclick={() => (friendRequestsFromEveryone = !friendRequestsFromEveryone)}
                  >
                    <span class="toggle-knob"></span>
                  </button>
                </div>

                <div class="switch-row">
                  <div class="switch-info">
                    <span class="switch-title">Friend of friends</span>
                  </div>
                  <button
                    class="toggle-switch"
                    class:active={friendRequestsFromFriendsOfFriends}
                    role="switch"
                    aria-label="Allow Friend Requests from Friend of friends"
                    aria-checked={friendRequestsFromFriendsOfFriends}
                    onclick={() =>
                      (friendRequestsFromFriendsOfFriends = !friendRequestsFromFriendsOfFriends)}
                  >
                    <span class="toggle-knob"></span>
                  </button>
                </div>

                <div class="switch-row">
                  <div class="switch-info">
                    <span class="switch-title">Server members</span>
                    <span class="switch-desc">
                      Server members can only send you friend requests from servers where you also
                      allow Direct Messages.
                    </span>
                  </div>
                  <button
                    class="toggle-switch"
                    class:active={friendRequestsFromServerMembers}
                    role="switch"
                    aria-label="Allow Friend Requests from Server members"
                    aria-checked={friendRequestsFromServerMembers}
                    onclick={() =>
                      (friendRequestsFromServerMembers = !friendRequestsFromServerMembers)}
                  >
                    <span class="toggle-knob"></span>
                  </button>
                </div>

                <div class="switch-row">
                  <div class="switch-info">
                    <span class="switch-title">Show personalized messages</span>
                    <span class="switch-desc">
                      Show personalized messages on incoming friend requests. If you accept, the
                      message will still appear in your DMs.
                    </span>
                  </div>
                  <button
                    class="toggle-switch"
                    class:active={showPersonalizedFriendMessages}
                    role="switch"
                    aria-label="Show personalized messages"
                    aria-checked={showPersonalizedFriendMessages}
                    onclick={() =>
                      (showPersonalizedFriendMessages = !showPersonalizedFriendMessages)}
                  >
                    <span class="toggle-knob"></span>
                  </button>
                </div>
              </div>
            </div>

            <div class="pane-divider"></div>

            <!-- 5. MESSAGING IN CONNECTED GAMES -->
            <div id="connected-games" class="messaging-sub-section">
              <h2 class="sub-page-title">Messaging in Connected Games</h2>
              <p class="field-desc">
                These are settings for games that use Loqui to power their social experiences.
              </p>

              <div class="setting-box">
                <div class="no-games-box">
                  <h3 class="no-games-title">No games Connected</h3>
                  <p class="no-games-sub">
                    Want to connect a game to your account?
                    <a
                      href="#connect-games-learn"
                      class="inline-link"
                      onclick={(e) => {
                        e.preventDefault();
                        alert('Conecte suas contas de jogos (Steam, Riot, Epic) no Loqui');
                      }}
                    >
                      Learn more
                    </a>
                  </p>
                </div>
              </div>

              <!-- Related Settings: Authorized Apps -->
              <div class="related-settings-block">
                <span class="related-title">Related Settings</span>
                <button
                  class="related-card-btn"
                  onclick={() => alert('Aplicativos e jogos autorizados')}
                >
                  <div class="related-icon-box">
                    <svg
                      width="20"
                      height="20"
                      viewBox="0 0 24 24"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="2"
                    >
                      <path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71" />
                      <path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71" />
                    </svg>
                  </div>
                  <div class="related-info">
                    <span class="related-name">Authorized Apps</span>
                    <span class="related-sub">Manage your games in Authorized Apps</span>
                  </div>
                  <svg
                    class="chevron-icon"
                    width="18"
                    height="18"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2"
                  >
                    <path d="m9 18 6-6-6-6" />
                  </svg>
                </button>
              </div>
            </div>
          </section>
        {:else if appState.activeSettingsTab === 'accessibility'}
          <!-- ABA: ACCESSIBILITY (DISCORD REPLICATION COMPLETA) -->
          <section class="tab-pane a11y-pane">
            <!-- CHAT PREVIEW BOX (TOPO - IMAGEM 1) -->
            <div class="a11y-preview-section">
              <span class="preview-header-label">Preview</span>
              <div
                class="a11y-chat-preview-box"
                class:compact-mode={chatMessageDisplay === 'compact'}
                style="--preview-font-size: {chatFontSize}px; --preview-group-space: {spaceBetweenMessageGroups}px; filter: saturate({saturationLevel}%);"
              >
                <!-- Mensagem 1 -->
                <div class="preview-msg-group">
                  <div class="preview-msg-line">
                    <span class="preview-timestamp">5:35 PM</span>
                    <span class="preview-username" class:styled-name={displayNameStyles}>
                      Moisés
                      <span class="game-badge">CS2</span>
                    </span>
                    <span class="preview-text">what happened to all the beans</span>
                    <div class="preview-avatars-corner">
                      <div class="mini-avatar online"></div>
                      <div class="mini-avatar idle"></div>
                      <div class="mini-avatar dnd"></div>
                    </div>
                  </div>
                  <!-- Reactions -->
                  <div class="preview-reactions">
                    <div class="preview-reaction active">
                      <span>🪪</span>
                      <span class="reaction-count">3</span>
                    </div>
                    <div class="preview-reaction">
                      <span>📦</span>
                      <span class="reaction-count">1</span>
                    </div>
                  </div>
                </div>

                <!-- Mensagem 2 -->
                <div class="preview-msg-group">
                  <div class="preview-msg-line">
                    <span class="preview-timestamp">5:35 PM</span>
                    <span class="preview-username" class:styled-name={displayNameStyles}>
                      Moisés
                      <span class="game-badge">CS2</span>
                    </span>
                    <span class="preview-text">
                      here's a link
                      <a
                        href="#link"
                        class="preview-link"
                        class:always-underlined={alwaysUnderlineLinks}
                        onclick={(e) => e.preventDefault()}
                      >
                        https://loqui.gg/accessibility
                      </a>
                    </span>
                  </div>
                </div>

                <!-- Example Button -->
                <div class="preview-btn-row">
                  <button class="preview-example-btn">Example Button</button>
                </div>
              </div>
            </div>

            <!-- 1. TEXT READABILITY -->
            <div id="text-readability" class="a11y-sub-section">
              <h2 class="sub-page-title">Text Readability</h2>

              <div class="setting-box">
                <span class="field-title">Text size in chat</span>
                <p class="field-desc">Adjust the size of the chat font.</p>

                <!-- Slider com ticks: 12px, 14px, 15px, 16px, 18px, 20px, 24px -->
                <div class="scale-slider-wrap">
                  <div class="scale-labels">
                    <button
                      class="scale-label"
                      class:active={chatFontSize === 12}
                      onclick={() => (chatFontSize = 12)}
                    >
                      12px
                    </button>
                    <button
                      class="scale-label"
                      class:active={chatFontSize === 14}
                      onclick={() => (chatFontSize = 14)}
                    >
                      14px
                    </button>
                    <button
                      class="scale-label"
                      class:active={chatFontSize === 15}
                      onclick={() => (chatFontSize = 15)}
                    >
                      15px
                    </button>
                    <button
                      class="scale-label"
                      class:active={chatFontSize === 16}
                      onclick={() => (chatFontSize = 16)}
                    >
                      16px
                    </button>
                    <button
                      class="scale-label"
                      class:active={chatFontSize === 18}
                      onclick={() => (chatFontSize = 18)}
                    >
                      18px
                    </button>
                    <button
                      class="scale-label"
                      class:active={chatFontSize === 20}
                      onclick={() => (chatFontSize = 20)}
                    >
                      20px
                    </button>
                    <button
                      class="scale-label"
                      class:active={chatFontSize === 24}
                      onclick={() => (chatFontSize = 24)}
                    >
                      24px
                    </button>
                  </div>
                  <input
                    type="range"
                    min="12"
                    max="24"
                    step="1"
                    class="discord-slider"
                    bind:value={chatFontSize}
                  />
                </div>

                <div class="switch-row">
                  <div class="switch-info">
                    <span class="switch-title">Always underline links</span>
                    <span class="switch-desc">Make links stand out more.</span>
                  </div>
                  <button
                    class="toggle-switch"
                    class:active={alwaysUnderlineLinks}
                    role="switch"
                    aria-label="Always underline links"
                    aria-checked={alwaysUnderlineLinks}
                    onclick={() => (alwaysUnderlineLinks = !alwaysUnderlineLinks)}
                  >
                    <span class="toggle-knob"></span>
                  </button>
                </div>

                <div class="switch-row">
                  <div class="switch-info">
                    <span class="switch-title">Display Name Styles</span>
                    <span class="switch-desc">
                      Enable display name styles — including font, effect, and color — across Loqui.
                    </span>
                  </div>
                  <button
                    class="toggle-switch"
                    class:active={displayNameStyles}
                    role="switch"
                    aria-label="Display Name Styles"
                    aria-checked={displayNameStyles}
                    onclick={() => (displayNameStyles = !displayNameStyles)}
                  >
                    <span class="toggle-knob"></span>
                  </button>
                </div>
              </div>
            </div>

            <div class="pane-divider"></div>

            <!-- 2. VISUAL DENSITY -->
            <div id="visual-density" class="a11y-sub-section">
              <h2 class="sub-page-title">Visual Density</h2>

              <!-- UI Density -->
              <div class="setting-box">
                <span class="field-title">UI Density</span>
                <p class="field-desc">
                  Adjust the space between server, channel, and member lists.
                </p>

                <div class="radio-group-vertical">
                  <label class="radio-option">
                    <input
                      type="radio"
                      name="ui-density-group"
                      value="compact"
                      checked={uiDensity === 'compact'}
                      onchange={() => (uiDensity = 'compact')}
                    />
                    <span class="radio-custom"></span>
                    <span class="radio-label-text">Compact</span>
                  </label>
                  <label class="radio-option">
                    <input
                      type="radio"
                      name="ui-density-group"
                      value="default"
                      checked={uiDensity === 'default'}
                      onchange={() => (uiDensity = 'default')}
                    />
                    <span class="radio-custom"></span>
                    <span class="radio-label-text">Default</span>
                  </label>
                  <label class="radio-option">
                    <input
                      type="radio"
                      name="ui-density-group"
                      value="spacious"
                      checked={uiDensity === 'spacious'}
                      onchange={() => (uiDensity = 'spacious')}
                    />
                    <span class="radio-custom"></span>
                    <span class="radio-label-text">Spacious</span>
                  </label>
                </div>
              </div>

              <!-- Chat Message Display -->
              <div class="setting-box">
                <span class="field-title">Chat Message Display</span>
                <p class="field-desc">Change the appearance of chat messages.</p>

                <div class="radio-group-vertical">
                  <label class="radio-option">
                    <input
                      type="radio"
                      name="chat-display-group"
                      value="default"
                      checked={chatMessageDisplay === 'default'}
                      onchange={() => (chatMessageDisplay = 'default')}
                    />
                    <span class="radio-custom"></span>
                    <span class="radio-label-text">Default</span>
                  </label>
                  <label class="radio-option">
                    <input
                      type="radio"
                      name="chat-display-group"
                      value="compact"
                      checked={chatMessageDisplay === 'compact'}
                      onchange={() => (chatMessageDisplay = 'compact')}
                    />
                    <span class="radio-custom"></span>
                    <span class="radio-label-text">Compact</span>
                  </label>
                </div>
              </div>

              <!-- Space Between Message Groups Slider -->
              <div class="setting-box">
                <span class="field-title">Space Between Message Groups</span>
                <p class="field-desc">Adjust the spacing between message groups.</p>

                <div class="scale-slider-wrap">
                  <div class="scale-labels">
                    <button
                      class="scale-label"
                      class:active={spaceBetweenMessageGroups === 0}
                      onclick={() => (spaceBetweenMessageGroups = 0)}
                    >
                      0px
                    </button>
                    <button
                      class="scale-label"
                      class:active={spaceBetweenMessageGroups === 4}
                      onclick={() => (spaceBetweenMessageGroups = 4)}
                    >
                      4px
                    </button>
                    <button
                      class="scale-label"
                      class:active={spaceBetweenMessageGroups === 8}
                      onclick={() => (spaceBetweenMessageGroups = 8)}
                    >
                      8px
                    </button>
                    <button
                      class="scale-label"
                      class:active={spaceBetweenMessageGroups === 16}
                      onclick={() => (spaceBetweenMessageGroups = 16)}
                    >
                      16px
                    </button>
                    <button
                      class="scale-label"
                      class:active={spaceBetweenMessageGroups === 24}
                      onclick={() => (spaceBetweenMessageGroups = 24)}
                    >
                      24px
                    </button>
                  </div>
                  <input
                    type="range"
                    min="0"
                    max="24"
                    step="4"
                    class="discord-slider"
                    bind:value={spaceBetweenMessageGroups}
                  />
                </div>
              </div>

              <!-- Zoom Level Slider -->
              <div class="setting-box">
                <span class="field-title">Zoom level</span>
                <p class="field-desc">
                  Adjust the size of the interface. You can also change this with ctrl +/-.
                </p>

                <div class="scale-slider-wrap">
                  <div class="scale-labels">
                    <button
                      class="scale-label"
                      class:active={zoomLevel === 50}
                      onclick={() => (zoomLevel = 50)}
                    >
                      50
                    </button>
                    <button
                      class="scale-label"
                      class:active={zoomLevel === 67}
                      onclick={() => (zoomLevel = 67)}
                    >
                      67
                    </button>
                    <button
                      class="scale-label"
                      class:active={zoomLevel === 75}
                      onclick={() => (zoomLevel = 75)}
                    >
                      75
                    </button>
                    <button
                      class="scale-label"
                      class:active={zoomLevel === 80}
                      onclick={() => (zoomLevel = 80)}
                    >
                      80
                    </button>
                    <button
                      class="scale-label"
                      class:active={zoomLevel === 90}
                      onclick={() => (zoomLevel = 90)}
                    >
                      90
                    </button>
                    <button
                      class="scale-label"
                      class:active={zoomLevel === 100}
                      onclick={() => (zoomLevel = 100)}
                    >
                      100
                    </button>
                    <button
                      class="scale-label"
                      class:active={zoomLevel === 110}
                      onclick={() => (zoomLevel = 110)}
                    >
                      110
                    </button>
                    <button
                      class="scale-label"
                      class:active={zoomLevel === 125}
                      onclick={() => (zoomLevel = 125)}
                    >
                      125
                    </button>
                    <button
                      class="scale-label"
                      class:active={zoomLevel === 150}
                      onclick={() => (zoomLevel = 150)}
                    >
                      150
                    </button>
                    <button
                      class="scale-label"
                      class:active={zoomLevel === 175}
                      onclick={() => (zoomLevel = 175)}
                    >
                      175
                    </button>
                    <button
                      class="scale-label"
                      class:active={zoomLevel === 200}
                      onclick={() => (zoomLevel = 200)}
                    >
                      200
                    </button>
                  </div>
                  <input
                    type="range"
                    min="50"
                    max="200"
                    step="5"
                    class="discord-slider"
                    bind:value={zoomLevel}
                  />
                </div>
              </div>
            </div>

            <div class="pane-divider"></div>

            <!-- 3. COLOR & CONTRAST -->
            <div id="color-contrast" class="a11y-sub-section">
              <h2 class="sub-page-title">Color & Contrast</h2>

              <div class="setting-box">
                <span class="field-title">Saturation</span>
                <p class="field-desc">
                  Reduce the saturation of colors within the app, for those with color
                  sensitivities. This does not affect the saturation of images, videos, role colors
                  or other user content.
                </p>

                <div class="scale-slider-wrap">
                  <div class="scale-labels">
                    <button
                      class="scale-label"
                      class:active={saturationLevel === 0}
                      onclick={() => (saturationLevel = 0)}
                    >
                      0%
                    </button>
                    <button
                      class="scale-label"
                      class:active={saturationLevel === 10}
                      onclick={() => (saturationLevel = 10)}
                    >
                      10%
                    </button>
                    <button
                      class="scale-label"
                      class:active={saturationLevel === 20}
                      onclick={() => (saturationLevel = 20)}
                    >
                      20%
                    </button>
                    <button
                      class="scale-label"
                      class:active={saturationLevel === 30}
                      onclick={() => (saturationLevel = 30)}
                    >
                      30%
                    </button>
                    <button
                      class="scale-label"
                      class:active={saturationLevel === 40}
                      onclick={() => (saturationLevel = 40)}
                    >
                      40%
                    </button>
                    <button
                      class="scale-label"
                      class:active={saturationLevel === 50}
                      onclick={() => (saturationLevel = 50)}
                    >
                      50%
                    </button>
                    <button
                      class="scale-label"
                      class:active={saturationLevel === 60}
                      onclick={() => (saturationLevel = 60)}
                    >
                      60%
                    </button>
                    <button
                      class="scale-label"
                      class:active={saturationLevel === 70}
                      onclick={() => (saturationLevel = 70)}
                    >
                      70%
                    </button>
                    <button
                      class="scale-label"
                      class:active={saturationLevel === 80}
                      onclick={() => (saturationLevel = 80)}
                    >
                      80%
                    </button>
                    <button
                      class="scale-label"
                      class:active={saturationLevel === 90}
                      onclick={() => (saturationLevel = 90)}
                    >
                      90%
                    </button>
                    <button
                      class="scale-label"
                      class:active={saturationLevel === 100}
                      onclick={() => (saturationLevel = 100)}
                    >
                      100%
                    </button>
                  </div>
                  <input
                    type="range"
                    min="0"
                    max="100"
                    step="10"
                    class="discord-slider"
                    bind:value={saturationLevel}
                  />
                </div>

                <div class="switch-row">
                  <div class="switch-info">
                    <span class="switch-title">Apply saturation setting to custom colors</span>
                    <span class="switch-desc">
                      Apply the above setting to custom color choices, like role colors.
                    </span>
                  </div>
                  <button
                    class="toggle-switch"
                    class:active={applySaturationToCustomColors}
                    role="switch"
                    aria-label="Apply saturation setting to custom colors"
                    aria-checked={applySaturationToCustomColors}
                    onclick={() => (applySaturationToCustomColors = !applySaturationToCustomColors)}
                  >
                    <span class="toggle-knob"></span>
                  </button>
                </div>

                <div class="switch-row">
                  <div class="switch-info">
                    <span class="switch-title">Enable High Contrast Mode</span>
                    <span class="switch-desc">
                      Enhance visibility with bold colors and sharp contrast.
                    </span>
                  </div>
                  <button
                    class="toggle-switch"
                    class:active={highContrastMode}
                    role="switch"
                    aria-label="Enable High Contrast Mode"
                    aria-checked={highContrastMode}
                    onclick={() => (highContrastMode = !highContrastMode)}
                  >
                    <span class="toggle-knob"></span>
                  </button>
                </div>

                <!-- Dropdown Role Colors -->
                <div class="dropdown-row">
                  <div class="dropdown-info">
                    <span class="dropdown-title">Role Colors</span>
                    <span class="dropdown-desc">
                      Choose how you would like role colors to be displayed.
                    </span>
                  </div>
                  <select class="styled-select" bind:value={roleColorsDisplay}>
                    <option value="names">In names</option>
                    <option value="none">None</option>
                  </select>
                </div>
              </div>
            </div>

            <div class="pane-divider"></div>

            <!-- 4. REDUCED MOTION -->
            <div id="reduced-motion" class="a11y-sub-section">
              <h2 class="sub-page-title">Reduced Motion</h2>

              <div class="setting-box">
                <div class="switch-row">
                  <div class="switch-info">
                    <span class="switch-title">Enable Reduced Motion</span>
                    <span class="switch-desc">
                      Reduce the amount and intensity of animations, hover effects, and other moving
                      effects.
                      <a
                        href="#reduced-motion-learn"
                        class="inline-link"
                        onclick={(e) => {
                          e.preventDefault();
                          alert('Modo de movimento reduzido');
                        }}
                      >
                        Learn more
                      </a>.
                    </span>
                  </div>
                  <button
                    class="toggle-switch"
                    class:active={enableReducedMotion}
                    role="switch"
                    aria-label="Enable Reduced Motion"
                    aria-checked={enableReducedMotion}
                    onclick={() => (enableReducedMotion = !enableReducedMotion)}
                  >
                    <span class="toggle-knob"></span>
                  </button>
                </div>

                <div class="switch-row">
                  <div class="switch-info">
                    <span class="switch-title">Sync with computer setting</span>
                  </div>
                  <button
                    class="toggle-switch"
                    class:active={syncReducedMotionWithComputer}
                    role="switch"
                    aria-label="Sync with computer setting"
                    aria-checked={syncReducedMotionWithComputer}
                    onclick={() => (syncReducedMotionWithComputer = !syncReducedMotionWithComputer)}
                  >
                    <span class="toggle-knob"></span>
                  </button>
                </div>

                <!-- Minimum notification duration -->
                <div class="slider-box-row">
                  <span class="field-title">Minimum notification duration</span>
                  <p class="field-desc">
                    Keep pop-up notifications on screen for at least this long. Notifications that
                    already stay longer are unaffected.
                  </p>
                  <div class="scale-slider-wrap">
                    <div class="scale-labels">
                      <button
                        class="scale-label"
                        class:active={minNotificationDuration === 3}
                        onclick={() => (minNotificationDuration = 3)}
                      >
                        3s
                      </button>
                      <button
                        class="scale-label"
                        class:active={minNotificationDuration === 5}
                        onclick={() => (minNotificationDuration = 5)}
                      >
                        5s
                      </button>
                      <button
                        class="scale-label"
                        class:active={minNotificationDuration === 10}
                        onclick={() => (minNotificationDuration = 10)}
                      >
                        10s
                      </button>
                      <button
                        class="scale-label"
                        class:active={minNotificationDuration === 15}
                        onclick={() => (minNotificationDuration = 15)}
                      >
                        15s
                      </button>
                      <button
                        class="scale-label"
                        class:active={minNotificationDuration === 20}
                        onclick={() => (minNotificationDuration = 20)}
                      >
                        20s
                      </button>
                    </div>
                    <input
                      type="range"
                      min="3"
                      max="20"
                      class="discord-slider"
                      bind:value={minNotificationDuration}
                    />
                  </div>
                </div>

                <div class="switch-row">
                  <div class="switch-info">
                    <span class="switch-title">Play GIFs when Loqui is focused</span>
                  </div>
                  <button
                    class="toggle-switch"
                    class:active={playGifsWhenFocused}
                    role="switch"
                    aria-label="Play GIFs when Loqui is focused"
                    aria-checked={playGifsWhenFocused}
                    onclick={() => (playGifsWhenFocused = !playGifsWhenFocused)}
                  >
                    <span class="toggle-knob"></span>
                  </button>
                </div>

                <div class="switch-row">
                  <div class="switch-info">
                    <span class="switch-title">Play animated emoji</span>
                  </div>
                  <button
                    class="toggle-switch"
                    class:active={playAnimatedEmoji}
                    role="switch"
                    aria-label="Play animated emoji"
                    aria-checked={playAnimatedEmoji}
                    onclick={() => (playAnimatedEmoji = !playAnimatedEmoji)}
                  >
                    <span class="toggle-knob"></span>
                  </button>
                </div>

                <!-- Play sticker animations -->
                <div class="radio-box-section">
                  <span class="field-title">Play sticker animations</span>
                  <div class="radio-group-vertical">
                    <label class="radio-option">
                      <input
                        type="radio"
                        name="sticker-animations-group"
                        value="always"
                        checked={playStickerAnimations === 'always'}
                        onchange={() => (playStickerAnimations = 'always')}
                      />
                      <span class="radio-custom"></span>
                      <span class="radio-label-text">Always animate</span>
                    </label>

                    <label class="radio-option">
                      <input
                        type="radio"
                        name="sticker-animations-group"
                        value="interaction"
                        checked={playStickerAnimations === 'interaction'}
                        onchange={() => (playStickerAnimations = 'interaction')}
                      />
                      <span class="radio-custom"></span>
                      <div class="radio-label-block">
                        <span class="radio-label-text">Animate on interaction</span>
                        <span class="radio-subtext">
                          On the desktop client, stickers will animate on hover or focus. On mobile
                          clients, stickers will animate on long-press.
                        </span>
                      </div>
                    </label>

                    <label class="radio-option">
                      <input
                        type="radio"
                        name="sticker-animations-group"
                        value="never"
                        checked={playStickerAnimations === 'never'}
                        onchange={() => (playStickerAnimations = 'never')}
                      />
                      <span class="radio-custom"></span>
                      <span class="radio-label-text">Never animate</span>
                    </label>
                  </div>
                </div>
              </div>
            </div>

            <div class="pane-divider"></div>

            <!-- 5. AUDIO & SCREEN READER -->
            <div id="audio-screen-reader" class="a11y-sub-section">
              <h2 class="sub-page-title">Audio & Screen Reader</h2>

              <div class="setting-box">
                <span class="field-title">Text-to-Speech rate</span>
                <p class="field-desc">
                  Control the speed at which text is read aloud when using Speak Message or other
                  text-to-speech features.
                </p>

                <div class="scale-slider-wrap">
                  <div class="scale-labels">
                    <span class="scale-label">Slower</span>
                    <span class="scale-label active">x{ttsRate.toFixed(1)}</span>
                    <span class="scale-label">Faster</span>
                  </div>
                  <input
                    type="range"
                    min="0.5"
                    max="2.0"
                    step="0.1"
                    class="discord-slider"
                    bind:value={ttsRate}
                  />
                </div>

                <div class="tts-preview-btn-wrap">
                  <button class="tts-preview-btn" onclick={playTtsPreview}> ▶ Preview </button>
                </div>

                <div class="switch-row">
                  <div class="switch-info">
                    <span class="switch-title">Show image descriptions</span>
                    <span class="switch-desc">
                      Image descriptions are used to describe images for screen readers.
                    </span>
                  </div>
                  <button
                    class="toggle-switch"
                    class:active={showImageDescriptions}
                    role="switch"
                    aria-label="Show image descriptions"
                    aria-checked={showImageDescriptions}
                    onclick={() => (showImageDescriptions = !showImageDescriptions)}
                  >
                    <span class="toggle-knob"></span>
                  </button>
                </div>

                <div class="switch-row">
                  <div class="switch-info">
                    <span class="switch-title">Use the legacy chat input</span>
                    <span class="switch-desc">
                      Disables most chat features but may work better with screen readers.
                    </span>
                  </div>
                  <button
                    class="toggle-switch"
                    class:active={useLegacyChatInput}
                    role="switch"
                    aria-label="Use the legacy chat input"
                    aria-checked={useLegacyChatInput}
                    onclick={() => (useLegacyChatInput = !useLegacyChatInput)}
                  >
                    <span class="toggle-knob"></span>
                  </button>
                </div>
              </div>
            </div>
          </section>
        {:else if appState.activeSettingsTab === 'keybinds'}
          <!-- ABA: KEYBINDS & SISTEMA (EXATAMENTE COMO NAS 6 CAPTURAS DE TELA) -->
          <section class="tab-pane keybinds-pane">
            <!-- 1. GENERAL -->
            <div class="keybinds-sub-section">
              <h1 class="page-title">General</h1>

              <div class="setting-box">
                <div class="switch-row">
                  <div class="switch-info">
                    <span class="switch-title">
                      Automatically open Loqui when your computer starts up
                    </span>
                  </div>
                  <button
                    class="toggle-switch"
                    class:active={autoStartOnBoot}
                    role="switch"
                    aria-label="Automatically open Loqui when computer starts"
                    aria-checked={autoStartOnBoot}
                    onclick={() => (autoStartOnBoot = !autoStartOnBoot)}
                  >
                    <span class="toggle-knob"></span>
                  </button>
                </div>

                <div class="switch-row">
                  <div class="switch-info">
                    <span class="switch-title">Minimize Loqui to System Tray</span>
                    <span class="switch-desc">
                      Clicking X minimizes Loqui instead of closing it completely.
                    </span>
                  </div>
                  <button
                    class="toggle-switch"
                    class:active={minimizeToTray}
                    role="switch"
                    aria-label="Minimize Loqui to System Tray"
                    aria-checked={minimizeToTray}
                    onclick={() => (minimizeToTray = !minimizeToTray)}
                  >
                    <span class="toggle-knob"></span>
                  </button>
                </div>

                <div class="switch-row">
                  <div class="switch-info">
                    <span class="switch-title">Enable Hardware Acceleration</span>
                    <span class="switch-desc">
                      Uses your GPU to make Loqui run more smoothly. Turn this off if you're
                      experiencing visual glitches like frame drops in games or performance
                      problems.
                    </span>
                  </div>
                  <button
                    class="toggle-switch"
                    class:active={hardwareAcceleration}
                    role="switch"
                    aria-label="Enable Hardware Acceleration"
                    aria-checked={hardwareAcceleration}
                    onclick={() => (hardwareAcceleration = !hardwareAcceleration)}
                  >
                    <span class="toggle-knob"></span>
                  </button>
                </div>
              </div>
            </div>

            <div class="pane-divider"></div>

            <!-- 2. CUSTOM KEYBINDS -->
            <div class="keybinds-sub-section">
              <div class="section-header-with-btn">
                <div>
                  <h2 class="sub-page-title">Custom Keybinds</h2>
                  <p class="field-desc">
                    Keybinds are custom keyboard shortcuts that let you perform specific actions in
                    Loqui without needing to click through menus.
                  </p>
                </div>
                <button
                  class="add-keybind-btn"
                  onclick={() => (isAddingCustomKeybind = !isAddingCustomKeybind)}
                >
                  + Add a Keybind
                </button>
              </div>

              <!-- Alerts informativos do Discord -->
              <div class="keybind-info-alert">
                <svg
                  width="18"
                  height="18"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                >
                  <circle cx="12" cy="12" r="10" />
                  <line x1="12" y1="16" x2="12" y2="12" />
                  <line x1="12" y1="8" x2="12.01" y2="8" />
                </svg>
                <span>Keybinds are disabled while this page is visible.</span>
              </div>

              <div class="keybind-info-alert">
                <svg
                  width="18"
                  height="18"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                >
                  <circle cx="12" cy="12" r="10" />
                  <line x1="12" y1="16" x2="12" y2="12" />
                  <line x1="12" y1="8" x2="12.01" y2="8" />
                </svg>
                <span>
                  Keyboard shortcuts are registered with your desktop. Changes may need your
                  approval, and you can re-map them in your system settings.
                </span>
              </div>

              {#if isAddingCustomKeybind}
                <div class="custom-keybind-editor">
                  <div class="editor-col">
                    <label for="kb-action" class="form-label">Ação</label>
                    <select id="kb-action" class="styled-select" bind:value={newKeybindAction}>
                      <option value="Push to Talk">Push to Talk</option>
                      <option value="Toggle Mute">Toggle Mute</option>
                      <option value="Toggle Deafen">Toggle Deafen</option>
                      <option value="Toggle Overlay">Toggle Overlay</option>
                    </select>
                  </div>
                  <div class="editor-col grow">
                    <label for="kb-key" class="form-label">Tecla</label>
                    <input
                      id="kb-key"
                      type="text"
                      placeholder="Ex: F12 ou Alt+V"
                      class="styled-input"
                      bind:value={newKeybindKey}
                    />
                  </div>
                  <button class="save-kb-btn" onclick={handleAddCustomKeybind}>Salvar</button>
                </div>
              {/if}

              {#if customKeybinds.length === 0}
                <p class="empty-keybinds-notice">You haven't added any custom keybinds yet.</p>
              {:else}
                <div class="keybind-rows-table">
                  {#each customKeybinds as kb (kb.id)}
                    <div class="keybind-row-item">
                      <span class="kb-action-label">{kb.action}</span>
                      <div class="kb-keys-wrap">
                        <kbd class="discord-kbd">{kb.key}</kbd>
                      </div>
                    </div>
                  {/each}
                </div>
              {/if}
            </div>

            <div class="pane-divider"></div>

            <!-- 3. DEFAULT KEYBINDS -->
            <div class="keybinds-sub-section">
              <h2 class="sub-page-title">Default Keybinds</h2>

              <div class="keybind-rows-table">
                <div class="keybind-row-item">
                  <span class="kb-action-label">Show Keyboard Shortcuts List</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">CTRL</kbd>
                    <kbd class="discord-kbd">/</kbd>
                  </div>
                </div>
              </div>
            </div>

            <!-- 4. MESSAGES -->
            <div class="keybinds-sub-section">
              <h3 class="kb-category-title">Messages</h3>
              <p class="field-desc">These shortcuts work when focused on a message.</p>

              <div class="keybind-rows-table">
                <div class="keybind-row-item">
                  <span class="kb-action-label">Edit Message</span>
                  <div class="kb-keys-wrap"><kbd class="discord-kbd">E</kbd></div>
                </div>
                <div class="keybind-row-item">
                  <span class="kb-action-label">Delete Message</span>
                  <div class="kb-keys-wrap"><kbd class="discord-kbd">BACKSPACE</kbd></div>
                </div>
                <div class="keybind-row-item">
                  <span class="kb-action-label">Pin Message</span>
                  <div class="kb-keys-wrap"><kbd class="discord-kbd">P</kbd></div>
                </div>
                <div class="keybind-row-item">
                  <span class="kb-action-label">Add Reaction</span>
                  <div class="kb-keys-wrap"><kbd class="discord-kbd">+</kbd></div>
                </div>
                <div class="keybind-row-item">
                  <span class="kb-action-label">Reply</span>
                  <div class="kb-keys-wrap"><kbd class="discord-kbd">R</kbd></div>
                </div>
                <div class="keybind-row-item">
                  <span class="kb-action-label">Forward Message</span>
                  <div class="kb-keys-wrap"><kbd class="discord-kbd">F</kbd></div>
                </div>
                <div class="keybind-row-item">
                  <span class="kb-action-label">Speak Message</span>
                  <div class="kb-keys-wrap"><kbd class="discord-kbd">S</kbd></div>
                </div>
                <div class="keybind-row-item">
                  <span class="kb-action-label">Copy Text</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">CTRL</kbd>
                    <kbd class="discord-kbd">C</kbd>
                  </div>
                </div>
                <div class="keybind-row-item">
                  <span class="kb-action-label">Mark Unread</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">ALT</kbd>
                    <kbd class="discord-kbd">ENTER</kbd>
                  </div>
                </div>
                <div class="keybind-row-item">
                  <span class="kb-action-label">Focus text area</span>
                  <div class="kb-keys-wrap"><kbd class="discord-kbd">ESC</kbd></div>
                </div>
              </div>
            </div>

            <!-- 5. NAVIGATION -->
            <div class="keybinds-sub-section">
              <h3 class="kb-category-title">Navigation</h3>

              <div class="keybind-rows-table">
                <div class="keybind-row-item">
                  <span class="kb-action-label">Navigate between servers</span>
                  <div class="kb-keys-wrap multi-line">
                    <div class="keys-line">
                      <kbd class="discord-kbd">CTRL</kbd>
                      <kbd class="discord-kbd">ALT</kbd>
                      <kbd class="discord-kbd">↑</kbd>
                    </div>
                    <div class="keys-line">
                      <kbd class="discord-kbd">CTRL</kbd>
                      <kbd class="discord-kbd">ALT</kbd>
                      <kbd class="discord-kbd">↓</kbd>
                    </div>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Navigate between channels</span>
                  <div class="kb-keys-wrap multi-line">
                    <div class="keys-line">
                      <kbd class="discord-kbd">ALT</kbd>
                      <kbd class="discord-kbd">↑</kbd>
                    </div>
                    <div class="keys-line">
                      <kbd class="discord-kbd">ALT</kbd>
                      <kbd class="discord-kbd">↓</kbd>
                    </div>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Navigate forward and backward in page history</span>
                  <div class="kb-keys-wrap multi-line">
                    <div class="keys-line">
                      <kbd class="discord-kbd">ALT</kbd>
                      <kbd class="discord-kbd">←</kbd>
                    </div>
                    <div class="keys-line">
                      <kbd class="discord-kbd">ALT</kbd>
                      <kbd class="discord-kbd">→</kbd>
                    </div>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Navigate between unread channels</span>
                  <div class="kb-keys-wrap multi-line">
                    <div class="keys-line">
                      <kbd class="discord-kbd">ALT</kbd>
                      <kbd class="discord-kbd">SHIFT</kbd>
                      <kbd class="discord-kbd">↑</kbd>
                    </div>
                    <div class="keys-line">
                      <kbd class="discord-kbd">ALT</kbd>
                      <kbd class="discord-kbd">SHIFT</kbd>
                      <kbd class="discord-kbd">↓</kbd>
                    </div>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">
                    Navigate between unread channels with mentions
                  </span>
                  <div class="kb-keys-wrap multi-line">
                    <div class="keys-line">
                      <kbd class="discord-kbd">CTRL</kbd>
                      <kbd class="discord-kbd">SHIFT</kbd>
                      <kbd class="discord-kbd">ALT</kbd>
                      <kbd class="discord-kbd">↑</kbd>
                    </div>
                    <div class="keys-line">
                      <kbd class="discord-kbd">CTRL</kbd>
                      <kbd class="discord-kbd">SHIFT</kbd>
                      <kbd class="discord-kbd">ALT</kbd>
                      <kbd class="discord-kbd">↓</kbd>
                    </div>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Navigate to current call</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">CTRL</kbd>
                    <kbd class="discord-kbd">SHIFT</kbd>
                    <kbd class="discord-kbd">ALT</kbd>
                    <kbd class="discord-kbd">V</kbd>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Toggle between last server and DMs</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">CTRL</kbd>
                    <kbd class="discord-kbd">ALT</kbd>
                    <kbd class="discord-kbd">→</kbd>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Toggle QuickSwitcher</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">CTRL</kbd>
                    <kbd class="discord-kbd">K</kbd>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Create or join a server</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">CTRL</kbd>
                    <kbd class="discord-kbd">SHIFT</kbd>
                    <kbd class="discord-kbd">N</kbd>
                  </div>
                </div>
              </div>
            </div>

            <!-- 6. DRAG AND DROP -->
            <div class="keybinds-sub-section">
              <h3 class="kb-category-title">Drag and Drop</h3>
              <p class="field-desc">These shortcuts work when focused on a draggable item</p>

              <div class="keybind-rows-table">
                <div class="keybind-row-item">
                  <span class="kb-action-label">Start Drag and Drop</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">CTRL</kbd>
                    <kbd class="discord-kbd">D</kbd>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Move</span>
                  <div class="kb-keys-wrap multi-line">
                    <div class="keys-line">
                      <kbd class="discord-kbd">↑</kbd>
                    </div>
                    <div class="keys-line">
                      <kbd class="discord-kbd">↓</kbd>
                    </div>
                    <div class="keys-line">
                      <kbd class="discord-kbd">SPACEBAR</kbd>
                    </div>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Cancel</span>
                  <div class="kb-keys-wrap"><kbd class="discord-kbd">ESC</kbd></div>
                </div>
              </div>
            </div>

            <!-- 7. CHAT -->
            <div class="keybinds-sub-section">
              <h3 class="kb-category-title">Chat</h3>

              <div class="keybind-rows-table">
                <div class="keybind-row-item">
                  <span class="kb-action-label">Mark server read</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">SHIFT</kbd>
                    <kbd class="discord-kbd">ESC</kbd>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Mark channel as read</span>
                  <div class="kb-keys-wrap"><kbd class="discord-kbd">ESC</kbd></div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Create a private group</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">CTRL</kbd>
                    <kbd class="discord-kbd">SHIFT</kbd>
                    <kbd class="discord-kbd">T</kbd>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Create a thread</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">CTRL</kbd>
                    <kbd class="discord-kbd">SHIFT</kbd>
                    <kbd class="discord-kbd">ALT</kbd>
                    <kbd class="discord-kbd">N</kbd>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Toggle pins popout</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">CTRL</kbd>
                    <kbd class="discord-kbd">P</kbd>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Toggle inbox popout</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">CTRL</kbd>
                    <kbd class="discord-kbd">I</kbd>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Mark top inbox channel read</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">CTRL</kbd>
                    <kbd class="discord-kbd">SHIFT</kbd>
                    <kbd class="discord-kbd">E</kbd>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Toggle channel member list or voice text chat</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">CTRL</kbd>
                    <kbd class="discord-kbd">U</kbd>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Toggle emoji picker</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">CTRL</kbd>
                    <kbd class="discord-kbd">E</kbd>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Toggle GIF picker</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">CTRL</kbd>
                    <kbd class="discord-kbd">G</kbd>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Toggle sticker picker</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">CTRL</kbd>
                    <kbd class="discord-kbd">S</kbd>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Jump to oldest unread message</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">SHIFT</kbd>
                    <kbd class="discord-kbd">PAGE UP</kbd>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Focus text area</span>
                  <div class="kb-keys-wrap"><kbd class="discord-kbd">ANY KEY</kbd></div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Record a voice message</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">ALT</kbd>
                    <kbd class="discord-kbd">R</kbd>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Upload a file</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">CTRL</kbd>
                    <kbd class="discord-kbd">SHIFT</kbd>
                    <kbd class="discord-kbd">U</kbd>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Copy channel link</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">CTRL</kbd>
                    <kbd class="discord-kbd">SHIFT</kbd>
                    <kbd class="discord-kbd">L</kbd>
                  </div>
                </div>
              </div>
            </div>

            <!-- 8. VOICE AND VIDEO -->
            <div class="keybinds-sub-section">
              <h3 class="kb-category-title">Voice and Video</h3>

              <div class="keybind-rows-table">
                <div class="keybind-row-item">
                  <span class="kb-action-label">Toggle mute</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">CTRL</kbd>
                    <kbd class="discord-kbd">SHIFT</kbd>
                    <kbd class="discord-kbd">M</kbd>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Toggle deafen</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">CTRL</kbd>
                    <kbd class="discord-kbd">SHIFT</kbd>
                    <kbd class="discord-kbd">D</kbd>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Answer incoming call</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">CTRL</kbd>
                    <kbd class="discord-kbd">ENTER</kbd>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Decline incoming call</span>
                  <div class="kb-keys-wrap"><kbd class="discord-kbd">ESC</kbd></div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Start call in private message or group</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">CTRL</kbd>
                    <kbd class="discord-kbd">'</kbd>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Toggle soundboard</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">CTRL</kbd>
                    <kbd class="discord-kbd">SHIFT</kbd>
                    <kbd class="discord-kbd">B</kbd>
                  </div>
                </div>
              </div>
            </div>

            <!-- 9. MISCELLANEOUS -->
            <div class="keybinds-sub-section">
              <h3 class="kb-category-title">Miscellaneous</h3>

              <div class="keybind-rows-table">
                <div class="keybind-row-item">
                  <span class="kb-action-label">Get help</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">CTRL</kbd>
                    <kbd class="discord-kbd">SHIFT</kbd>
                    <kbd class="discord-kbd">H</kbd>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Search</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">CTRL</kbd>
                    <kbd class="discord-kbd">F</kbd>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Open context menu</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">SHIFT</kbd>
                    <kbd class="discord-kbd">F10</kbd>
                  </div>
                </div>

                <div class="keybind-row-item">
                  <span class="kb-action-label">Listen to Lofi Beats with Wumpus</span>
                  <div class="kb-keys-wrap">
                    <kbd class="discord-kbd">CTRL</kbd>
                    <kbd class="discord-kbd">ALT</kbd>
                    <kbd class="discord-kbd">SHIFT</kbd>
                    <kbd class="discord-kbd">W</kbd>
                  </div>
                </div>
              </div>
            </div>

            <div class="pane-divider"></div>

            <!-- 10. ADVANCED -->
            <div class="keybinds-sub-section">
              <h2 class="sub-page-title">Advanced</h2>

              <div class="setting-box">
                <div class="trace-capture-row">
                  <div class="trace-info">
                    <span class="field-title">Capture Performance Trace</span>
                    <p class="field-desc">
                      Record 30 seconds of performance data and save it to a file you can attach to
                      a support ticket.
                    </p>
                  </div>
                  <button
                    class="capture-btn"
                    class:recording={isCapturingTrace}
                    disabled={isCapturingTrace}
                    onclick={handleCaptureTrace}
                  >
                    {#if isCapturingTrace}
                      Gravando Trace...
                    {:else if traceCaptured}
                      ✓ Trace Salvo!
                    {:else}
                      Capture
                    {/if}
                  </button>
                </div>
              </div>
            </div>
          </section>
        {:else if appState.activeSettingsTab === 'language'}
          <!-- ABA: LANGUAGE & TIME (EXATAMENTE COMO NAS 8 CAPTURAS DE TELA) -->
          <section class="tab-pane language-pane">
            <h1 class="page-title">Language & Time</h1>

            <div class="setting-box language-box">
              <span class="field-title">Select a Language</span>
              <p class="field-desc">Choose the language you want Loqui to display.</p>

              <!-- Dropdown Customizado com Bandeiras e Nome Nativo / Inglês -->
              <div class="language-dropdown-wrapper">
                <button
                  class="lang-select-button"
                  class:open={isLanguageDropdownOpen}
                  onclick={() => (isLanguageDropdownOpen = !isLanguageDropdownOpen)}
                >
                  <span class="lang-flag">{selectedLanguage.flag}</span>
                  <span class="lang-text">{selectedLanguage.nativeName}</span>
                  <svg
                    class="dropdown-arrow"
                    class:rotated={isLanguageDropdownOpen}
                    width="18"
                    height="18"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2"
                  >
                    <path d="m6 9 6 6 6-6" />
                  </svg>
                </button>

                {#if isLanguageDropdownOpen}
                  <div class="language-options-menu">
                    {#each AVAILABLE_LANGUAGES as lang}
                      <button
                        class="lang-option-row"
                        class:selected={lang.code === selectedLanguageCode}
                        onclick={() => selectLanguage(lang.code)}
                      >
                        <div class="lang-left-info">
                          <span class="opt-flag">{lang.flag}</span>
                          <span class="opt-native">{lang.nativeName}</span>
                        </div>
                        <div class="lang-right-info">
                          <span class="opt-english">{lang.englishName}</span>
                          {#if lang.code === selectedLanguageCode}
                            <span class="check-mark">✓</span>
                          {/if}
                        </div>
                      </button>
                    {/each}
                  </div>
                {/if}
              </div>

              <!-- Time Format (Auto / 12-hour / 24-hour) -->
              <div class="time-format-section">
                <span class="field-title">Time format</span>
                <div class="radio-group-vertical">
                  <label class="radio-option">
                    <input
                      type="radio"
                      name="time-format-group"
                      value="auto"
                      checked={timeFormat === 'auto'}
                      onchange={() => (timeFormat = 'auto')}
                    />
                    <span class="radio-custom"></span>
                    <span class="radio-label-text">Auto</span>
                  </label>

                  <label class="radio-option">
                    <input
                      type="radio"
                      name="time-format-group"
                      value="12h"
                      checked={timeFormat === '12h'}
                      onchange={() => (timeFormat = '12h')}
                    />
                    <span class="radio-custom"></span>
                    <span class="radio-label-text">12-hour</span>
                  </label>

                  <label class="radio-option">
                    <input
                      type="radio"
                      name="time-format-group"
                      value="24h"
                      checked={timeFormat === '24h'}
                      onchange={() => (timeFormat = '24h')}
                    />
                    <span class="radio-custom"></span>
                    <span class="radio-label-text">24-hour</span>
                  </label>
                </div>
              </div>
            </div>
          </section>
        {:else if appState.activeSettingsTab === 'performance'}
          <!-- ABA: JOGOS & DESEMPENHO -->
          <section class="tab-pane">
            <h1 class="page-title">Jogos & Desempenho</h1>

            <div class="perf-stats-card">
              <div class="perf-metric">
                <span class="metric-num">~38 MB</span>
                <span class="metric-label">Consumo Atual de RAM</span>
              </div>
              <div class="perf-metric">
                <span class="metric-num">0.1%</span>
                <span class="metric-label">Impacto de CPU</span>
              </div>
              <div class="perf-metric highlight">
                <span class="metric-num">0 FPS</span>
                <span class="metric-label">Perda em Jogos</span>
              </div>
            </div>

            <div class="setting-box">
              <span class="field-title">Otimizações Nativas de Jogos</span>
              <div class="switch-row">
                <div class="switch-info">
                  <span class="switch-title">Modo Gamer de Baixa Latência</span>
                  <span class="switch-desc">
                    Desativa animações e suspende renderizações pesadas sempre que um jogo for
                    detectado em tela cheia.
                  </span>
                </div>
                <button
                  class="toggle-switch active"
                  role="switch"
                  aria-label="Ativar Modo Gamer"
                  aria-checked="true"
                >
                  <span class="toggle-knob"></span>
                </button>
              </div>

              <div class="switch-row">
                <div class="switch-info">
                  <span class="switch-title">Minimizar para a Bandeja (System Tray)</span>
                  <span class="switch-desc">
                    Ao fechar a janela, mantém o áudio funcionando em segundo plano sem gastar
                    recursos visuais.
                  </span>
                </div>
                <button
                  class="toggle-switch active"
                  role="switch"
                  aria-label="Ativar minimizar na bandeja"
                  aria-checked="true"
                >
                  <span class="toggle-knob"></span>
                </button>
              </div>
            </div>
          </section>
        {:else if appState.activeSettingsTab === 'appearance'}
          <!-- ABA: APARÊNCIA & TEMAS (CONFORME SOLICITADO) -->
          <section class="tab-pane">
            <h1 class="page-title">Tema</h1>

            <!-- Opção: Same as Device Theme -->
            <div class="theme-toggle-row">
              <div class="theme-toggle-info">
                <span class="theme-toggle-title">Usar Tema do Dispositivo</span>
                <span class="theme-toggle-desc">
                  Sincroniza com o modo claro ou escuro do seu sistema operacional.
                </span>
              </div>
              <button
                class="toggle-switch"
                class:active={appState.sameAsDeviceTheme}
                onclick={() => appState.toggleSameAsDeviceTheme()}
                role="switch"
                aria-label="Sincronizar tema com o dispositivo"
                aria-checked={appState.sameAsDeviceTheme}
              >
                <span class="toggle-knob"></span>
              </button>
            </div>

            <div class="content-divider"></div>

            <!-- Seção: Default Themes -->
            <div class="theme-swatches-section">
              <span class="field-title">Temas Padrão</span>

              <div class="swatches-grid">
                <!-- 1. Light -->
                <div class="swatch-container">
                  <button
                    class="swatch-btn swatch-light"
                    class:selected={!appState.sameAsDeviceTheme &&
                      appState.currentTheme === 'light'}
                    onclick={() => {
                      if (appState.sameAsDeviceTheme) appState.toggleSameAsDeviceTheme();
                      appState.setTheme('light');
                    }}
                    aria-label="Tema Claro (Light)"
                  >
                    {#if !appState.sameAsDeviceTheme && appState.currentTheme === 'light'}
                      <div class="check-badge">
                        <svg
                          width="12"
                          height="12"
                          viewBox="0 0 24 24"
                          fill="none"
                          stroke="#ffffff"
                          stroke-width="3"
                        >
                          <polyline points="20 6 9 17 4 12" />
                        </svg>
                      </div>
                    {/if}
                  </button>
                  <span class="swatch-tooltip">Light</span>
                </div>

                <!-- 2. Ash -->
                <div class="swatch-container">
                  <button
                    class="swatch-btn swatch-ash"
                    class:selected={!appState.sameAsDeviceTheme && appState.currentTheme === 'ash'}
                    onclick={() => {
                      if (appState.sameAsDeviceTheme) appState.toggleSameAsDeviceTheme();
                      appState.setTheme('ash');
                    }}
                    aria-label="Tema Ash"
                  >
                    {#if !appState.sameAsDeviceTheme && appState.currentTheme === 'ash'}
                      <div class="check-badge">
                        <svg
                          width="12"
                          height="12"
                          viewBox="0 0 24 24"
                          fill="none"
                          stroke="#ffffff"
                          stroke-width="3"
                        >
                          <polyline points="20 6 9 17 4 12" />
                        </svg>
                      </div>
                    {/if}
                  </button>
                  <span class="swatch-tooltip">Ash</span>
                </div>

                <!-- 3. Dark -->
                <div class="swatch-container">
                  <button
                    class="swatch-btn swatch-dark"
                    class:selected={!appState.sameAsDeviceTheme && appState.currentTheme === 'dark'}
                    onclick={() => {
                      if (appState.sameAsDeviceTheme) appState.toggleSameAsDeviceTheme();
                      appState.setTheme('dark');
                    }}
                    aria-label="Tema Escuro (Dark)"
                  >
                    {#if !appState.sameAsDeviceTheme && appState.currentTheme === 'dark'}
                      <div class="check-badge">
                        <svg
                          width="12"
                          height="12"
                          viewBox="0 0 24 24"
                          fill="none"
                          stroke="#ffffff"
                          stroke-width="3"
                        >
                          <polyline points="20 6 9 17 4 12" />
                        </svg>
                      </div>
                    {/if}
                  </button>
                  <span class="swatch-tooltip">Dark</span>
                </div>

                <!-- 4. Midnight (Onyx / AMOLED) -->
                <div class="swatch-container">
                  <button
                    class="swatch-btn swatch-midnight"
                    class:selected={!appState.sameAsDeviceTheme &&
                      appState.currentTheme === 'midnight'}
                    onclick={() => {
                      if (appState.sameAsDeviceTheme) appState.toggleSameAsDeviceTheme();
                      appState.setTheme('midnight');
                    }}
                    aria-label="Tema Midnight (AMOLED)"
                  >
                    {#if !appState.sameAsDeviceTheme && appState.currentTheme === 'midnight'}
                      <div class="check-badge">
                        <svg
                          width="12"
                          height="12"
                          viewBox="0 0 24 24"
                          fill="none"
                          stroke="#ffffff"
                          stroke-width="3"
                        >
                          <polyline points="20 6 9 17 4 12" />
                        </svg>
                      </div>
                    {/if}
                  </button>
                  <span class="swatch-tooltip">Midnight</span>
                </div>

                <!-- 5. Automatic / Sync -->
                <div class="swatch-container">
                  <button
                    class="swatch-btn swatch-sync"
                    class:selected={appState.sameAsDeviceTheme}
                    onclick={() => {
                      if (!appState.sameAsDeviceTheme) appState.toggleSameAsDeviceTheme();
                    }}
                    aria-label="Sincronizar com Computador"
                  >
                    <svg
                      width="22"
                      height="22"
                      viewBox="0 0 24 24"
                      fill="none"
                      stroke="#2b2d31"
                      stroke-width="2.5"
                    >
                      <polyline points="23 4 23 10 17 10" />
                      <polyline points="1 20 1 14 7 14" />
                      <path
                        d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"
                      />
                    </svg>
                    {#if appState.sameAsDeviceTheme}
                      <div class="check-badge">
                        <svg
                          width="12"
                          height="12"
                          viewBox="0 0 24 24"
                          fill="none"
                          stroke="#ffffff"
                          stroke-width="3"
                        >
                          <polyline points="20 6 9 17 4 12" />
                        </svg>
                      </div>
                    {/if}
                  </button>
                  <span class="swatch-tooltip">Automático</span>
                </div>
              </div>
            </div>

            <div class="content-divider"></div>

            <!-- Seção: In-App Icons (Conforme Captura de Tela do Usuário - 21 Ícones) -->
            <div class="app-icons-settings-section">
              <div class="app-icons-header">
                <span class="field-title">Ícones de Aplicativo (In-App Icons)</span>
                <span class="field-subtitle"> Change the Loqui in-app icon, only with Speed. </span>
                {#if !appState.currentUser.isSpeedSubscriber}
                  <div class="speed-exclusive-badge">
                    <span>⚡ EXCLUSIVO LOQUI SPEED</span>
                  </div>
                {/if}
              </div>

              <div class="app-icons-picker-grid">
                {#each APP_ICONS as iconOption (iconOption.id)}
                  <div class="icon-item-container">
                    <LoquiAppIcon
                      icon={iconOption}
                      size={62}
                      isSelected={appState.selectedAppIconId === iconOption.id}
                      onselect={(id) => appState.setAppIcon(id)}
                    />
                    <span class="icon-label-name">{iconOption.name}</span>
                  </div>
                {/each}
              </div>
            </div>
          </section>
        {:else if appState.activeSettingsTab === 'registered-games'}
          <!-- ABA: REGISTERED GAMES (CONFORME CAPTURA DE TELA) -->
          <section class="tab-pane registered-games-pane">
            <h1 class="page-title">Registered Games</h1>

            <!-- Seção: Current Game -->
            <div class="settings-group">
              <span class="group-title">Current Game</span>
              <div class="no-game-box">
                <span class="no-game-title">No game detected</span>
                <span class="no-game-desc">
                  Not seeing your game?
                  <button
                    class="inline-link-btn"
                    onclick={() => (isAddGameDialogOpen = !isAddGameDialogOpen)}
                  >
                    Add it!
                  </button>
                </span>

                {#if isAddGameDialogOpen}
                  <div class="add-game-inline-form">
                    <input
                      type="text"
                      class="clean-input"
                      placeholder="Nome do jogo (ex: CS2, Valorant, GTA V)..."
                      bind:value={newGameNameInput}
                      onkeydown={(e) => e.key === 'Enter' && handleAddGame()}
                    />
                    <div class="add-game-actions">
                      <button class="primary-btn" onclick={handleAddGame}>Adicionar Jogo</button>
                      <button
                        class="cancel-btn"
                        onclick={() => {
                          isAddGameDialogOpen = false;
                          newGameNameInput = '';
                        }}
                      >
                        Cancelar
                      </button>
                    </div>
                  </div>
                {/if}
              </div>
            </div>

            <!-- Seção: Added Games -->
            <div class="settings-group">
              <div class="group-header-with-sub">
                <span class="group-title">Added Games</span>
                <span class="group-subtext">
                  Some information about games (such as genre or cover art) is provided by IGDB.
                </span>
              </div>

              <div class="added-games-list">
                {#each addedGames as game (game.id)}
                  <div class="added-game-row">
                    <div class="game-info">
                      <div class="game-icon-badge">🎮</div>
                      <div class="game-meta">
                        <span class="game-name">{game.name}</span>
                        <span class="game-last-played">Last played {game.lastPlayed}</span>
                      </div>
                    </div>
                    <div class="game-row-actions">
                      <button
                        class="toggle-switch"
                        class:active={game.enabled}
                        onclick={() => handleToggleGame(game.id)}
                        role="switch"
                        aria-label={`Alternar transmissão de atividade para ${game.name}`}
                        aria-checked={game.enabled}
                      >
                        <span class="toggle-knob"></span>
                      </button>
                      <button
                        class="icon-delete-btn"
                        title="Remover jogo"
                        onclick={() => handleRemoveGame(game.id)}
                        aria-label="Remover jogo da lista"
                      >
                        ✕
                      </button>
                    </div>
                  </div>
                {/each}
              </div>
            </div>

            <!-- Seção: Related Settings -->
            <div class="settings-group">
              <span class="group-title">Related Settings</span>
              <button
                class="related-setting-card"
                onclick={() => appState.setSettingsTab('activity-privacy')}
              >
                <div class="card-icon-wrap">
                  <svg
                    width="20"
                    height="20"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2"
                  >
                    <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2" />
                    <circle cx="12" cy="7" r="4" />
                  </svg>
                </div>
                <div class="card-text">
                  <span class="card-title">Activity Privacy</span>
                  <span class="card-desc">
                    Control who sees activity information from games and connected apps I use.
                  </span>
                </div>
                <div class="card-arrow">›</div>
              </button>
            </div>
          </section>
        {:else if appState.activeSettingsTab === 'activity-privacy'}
          <!-- ABA: ACTIVITY PRIVACY (CONFORME CAPTURAS DE TELA 2, 3, 4) -->
          <section class="tab-pane activity-privacy-pane">
            <h1 class="page-title">Activity Privacy</h1>

            <!-- Seção 1: What Activity I Share -->
            <div class="settings-group">
              <span class="group-title">What Activity I Share</span>

              <div class="activity-toggle-item">
                <div class="activity-text">
                  <span class="activity-label">Share my activity</span>
                  <span class="activity-sub">
                    Share activity information from games and connected apps I use, including when
                    and how I engage.
                  </span>
                </div>
                <button
                  class="toggle-switch"
                  class:active={shareMyActivity}
                  onclick={() => (shareMyActivity = !shareMyActivity)}
                  role="switch"
                  aria-label="Compartilhar minha atividade"
                  aria-checked={shareMyActivity}
                >
                  <span class="toggle-knob"></span>
                </button>
              </div>

              <div class="activity-toggle-item">
                <div class="activity-text">
                  <span class="activity-label">Share when I come online</span>
                  <span class="activity-sub">
                    Allow friends to receive a push notification when you come online.
                  </span>
                </div>
                <button
                  class="toggle-switch"
                  class:active={shareWhenComeOnline}
                  onclick={() => (shareWhenComeOnline = !shareWhenComeOnline)}
                  role="switch"
                  aria-label="Compartilhar quando entrar online"
                  aria-checked={shareWhenComeOnline}
                >
                  <span class="toggle-knob"></span>
                </button>
              </div>

              <div class="activity-toggle-item">
                <div class="activity-text">
                  <span class="activity-label">Share when I start streaming</span>
                  <span class="activity-sub">
                    Allow members that you interact with the most to get a notification when you
                    start streaming in small servers.
                  </span>
                </div>
                <button
                  class="toggle-switch"
                  class:active={shareWhenStartStreaming}
                  onclick={() => (shareWhenStartStreaming = !shareWhenStartStreaming)}
                  role="switch"
                  aria-label="Compartilhar quando iniciar transmissão"
                  aria-checked={shareWhenStartStreaming}
                >
                  <span class="toggle-knob"></span>
                </button>
              </div>

              <!-- Related Settings: Registered Games -->
              <div class="sub-related-section">
                <span class="small-header">Related Settings</span>
                <button
                  class="related-setting-card"
                  onclick={() => appState.setSettingsTab('registered-games')}
                >
                  <div class="card-icon-wrap">
                    <svg
                      width="20"
                      height="20"
                      viewBox="0 0 24 24"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="2"
                    >
                      <rect x="2" y="6" width="20" height="12" rx="2" />
                      <path d="M6 12h4m-2-2v4" />
                      <line x1="15" y1="11" x2="15" y2="11.01" />
                      <line x1="18" y1="13" x2="18" y2="13.01" />
                    </svg>
                  </div>
                  <div class="card-text">
                    <span class="card-title">Registered Games</span>
                    <span class="card-desc">
                      You may also be sharing activity from 1 game you play. Restrict sharing on a
                      game-by-game basis.
                    </span>
                  </div>
                  <div class="card-arrow">›</div>
                </button>
              </div>
            </div>

            <div class="content-divider"></div>

            <!-- Seção 2: Where I Share Activity -->
            <div class="settings-group">
              <span class="group-title">Where I Share Activity</span>

              <div class="radio-settings-block">
                <span class="radio-block-title">
                  Automatically share my activity when joining a server
                </span>
                <span class="radio-block-sub">
                  Your activity is always shared with your friends.
                </span>

                <div class="custom-radio-group">
                  <label class="custom-radio-option" class:selected={shareMode === 'all'}>
                    <input
                      type="radio"
                      name="shareMode"
                      value="all"
                      checked={shareMode === 'all'}
                      onchange={() => (shareMode = 'all')}
                    />
                    <span class="radio-circle"></span>
                    <span class="radio-label-text">Share in all servers</span>
                  </label>

                  <label class="custom-radio-option" class:selected={shareMode === 'small'}>
                    <input
                      type="radio"
                      name="shareMode"
                      value="small"
                      checked={shareMode === 'small'}
                      onchange={() => (shareMode = 'small')}
                    />
                    <span class="radio-circle"></span>
                    <span class="radio-label-text">Share in servers with 200 or fewer members</span>
                  </label>

                  <label class="custom-radio-option" class:selected={shareMode === 'none'}>
                    <input
                      type="radio"
                      name="shareMode"
                      value="none"
                      checked={shareMode === 'none'}
                      onchange={() => (shareMode = 'none')}
                    />
                    <span class="radio-circle"></span>
                    <span class="radio-label-text">Do not share in any servers</span>
                  </label>
                </div>
              </div>

              <!-- Search Servers Input -->
              <div class="server-search-wrap">
                <svg
                  class="search-icon-svg"
                  width="16"
                  height="16"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                >
                  <circle cx="11" cy="11" r="8" />
                  <line x1="21" y1="21" x2="16.65" y2="16.65" />
                </svg>
                <input
                  type="text"
                  class="clean-search-input"
                  placeholder="Search my servers"
                  bind:value={serverSearchQuery}
                />
              </div>

              <!-- Servers Table Header -->
              <div class="servers-table-header">
                <div class="sort-selector">Server Order ▾</div>
                <button class="toggle-all-btn" onclick={handleToggleAllActivityServers}>
                  Toggle All On
                </button>
              </div>

              <!-- Servers List -->
              <div class="activity-servers-list">
                {#each visibleActivityServers as server (server.id)}
                  <div class="server-activity-row">
                    <div class="server-left-info">
                      <div class="server-avatar-chip" style={`background-color: ${server.bg};`}>
                        {server.initials}
                      </div>
                      <div class="server-titles">
                        <span class="server-name">{server.name}</span>
                        <span class="server-members-count">{server.members}</span>
                      </div>
                    </div>
                    <button
                      class="toggle-switch"
                      class:active={server.enabled}
                      onclick={() => (server.enabled = !server.enabled)}
                      role="switch"
                      aria-label={`Alternar atividade em ${server.name}`}
                      aria-checked={server.enabled}
                    >
                      <span class="toggle-knob"></span>
                    </button>
                  </div>
                {/each}

                {#if !showAllActivityServers && filteredActivityServers.length > 9}
                  <button
                    class="show-more-servers-btn"
                    onclick={() => (showAllActivityServers = true)}
                  >
                    <div class="more-left">
                      <span class="flag-icon">🇬🇧</span>
                      <div class="more-text-wrap">
                        <span class="more-title">Show 5 more servers</span>
                        <span class="more-sub">
                          English, Rocketseat, Autodidatas em Inglês, and +2 more servers
                        </span>
                      </div>
                    </div>
                    <span class="more-chevron">▾</span>
                  </button>
                {:else if showAllActivityServers}
                  <button
                    class="show-more-servers-btn"
                    onclick={() => (showAllActivityServers = false)}
                  >
                    <div class="more-left">
                      <div class="more-text-wrap">
                        <span class="more-title">Show fewer servers</span>
                      </div>
                    </div>
                    <span class="more-chevron">▴</span>
                  </button>
                {/if}
              </div>

              <!-- Related Settings: Data & Privacy -->
              <div class="sub-related-section">
                <span class="small-header">Related Settings</span>
                <button
                  class="related-setting-card"
                  onclick={() => appState.setSettingsTab('account')}
                >
                  <div class="card-icon-wrap">
                    <svg
                      width="20"
                      height="20"
                      viewBox="0 0 24 24"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="2"
                    >
                      <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" />
                    </svg>
                  </div>
                  <div class="card-text">
                    <span class="card-title">Data & Privacy</span>
                    <span class="card-desc">
                      Control who can see your profile info — like your bio and connected accounts.
                    </span>
                  </div>
                  <div class="card-arrow">›</div>
                </button>
              </div>
            </div>

            <div class="content-divider"></div>

            <!-- Seção 3: Activity Joining -->
            <div class="settings-group">
              <span class="group-title">Activity Joining</span>
              <p class="group-subtext">
                Some games allow users to join the game you're playing when viewing your activity.
              </p>

              <div class="activity-toggle-item">
                <div class="activity-text">
                  <span class="activity-label">Allow friends to join my game</span>
                  <span class="activity-sub">
                    Allows friends to join without sending a request.
                  </span>
                </div>
                <button
                  class="toggle-switch"
                  class:active={allowFriendsJoinGame}
                  onclick={() => (allowFriendsJoinGame = !allowFriendsJoinGame)}
                  role="switch"
                  aria-label="Permitir amigos entrarem no jogo"
                  aria-checked={allowFriendsJoinGame}
                >
                  <span class="toggle-knob"></span>
                </button>
              </div>

              <div class="activity-toggle-item">
                <div class="activity-text">
                  <span class="activity-label">
                    Allow voice channel participants to join my game
                  </span>
                  <span class="activity-sub">
                    Allow anyone in a shared voice channel to join my game without sending a
                    request. This feature only works in non-Community enabled servers.
                  </span>
                </div>
                <button
                  class="toggle-switch"
                  class:active={allowVoiceChannelParticipantsJoinGame}
                  onclick={() =>
                    (allowVoiceChannelParticipantsJoinGame =
                      !allowVoiceChannelParticipantsJoinGame)}
                  role="switch"
                  aria-label="Permitir membros da sala de voz entrarem no jogo"
                  aria-checked={allowVoiceChannelParticipantsJoinGame}
                >
                  <span class="toggle-knob"></span>
                </button>
              </div>

              <div class="info-help-footer">
                Looking for per-server controls? Navigate to the server, select the dropdown menu
                next to the server name, then select Privacy Settings. From there, you can toggle on
                or off Activity Joining for just that server.
              </div>
            </div>
          </section>
        {:else if appState.activeSettingsTab === 'connections'}
          <!-- ABA: CONNECTIONS & AUTHORIZED APPS (CONFORME CAPTURAS DE TELA 5, 6) -->
          <section class="tab-pane connections-pane">
            <h1 class="page-title">Connections</h1>
            <p class="box-desc">
              These are accounts from other platforms. Connecting them here can unlock new features
              on Loqui, like the ability to share what you're currently listening to, get paid
              safely and securely, and more.
            </p>

            {#if connectionNotification}
              <div class="conn-feedback-banner">
                {connectionNotification}
              </div>
            {/if}

            <!-- Grade de Plataformas: Add a new connection -->
            <div class="settings-group">
              <span class="group-title">Add a new connection</span>

              <div class="connections-platforms-grid">
                {#each CONNECTION_PLATFORMS as platform}
                  <button
                    class="platform-badge-btn"
                    title={`Conectar ${platform.name}`}
                    onclick={() => handleConnectPlatform(platform)}
                    aria-label={`Conectar conta ${platform.name}`}
                  >
                    <span class="platform-badge-icon">{platform.icon}</span>
                  </button>
                {/each}
              </div>
            </div>

            <!-- Contas Vinculadas -->
            <div class="settings-group">
              <span class="group-title">
                {connectedAccounts.length} connection{connectedAccounts.length > 1 ? 's' : ''}
              </span>

              <div class="connected-cards-list">
                {#each connectedAccounts as account (account.id)}
                  <div class="connected-account-card">
                    <div class="card-top-header">
                      <div class="account-profile-summary">
                        <div class="platform-account-avatar">
                          <svg
                            width="28"
                            height="28"
                            viewBox="0 0 24 24"
                            fill="currentColor"
                            stroke="none"
                          >
                            <path
                              d="M12 0C5.37 0 0 5.37 0 12c0 5.3 3.44 9.8 8.21 11.39l2.76-4.04c-.34-.46-.54-1.03-.54-1.65 0-1.55 1.25-2.8 2.8-2.8.44 0 .86.11 1.23.29l3.35-2.42C17.44 12.35 17 11.72 17 11c0-1.66 1.34-3 3-3s3 1.34 3 3-1.34 3-3 3c-.31 0-.61-.06-.88-.16l-3.37 2.44c.05.23.08.47.08.72 0 2.21-1.79 4-4 4-.98 0-1.87-.36-2.57-.96L5.6 21.08C7.54 22.28 9.68 23 12 23c6.63 0 12-5.37 12-12S18.63 0 12 0z"
                            />
                          </svg>
                        </div>
                        <div class="account-names">
                          <span class="account-user-name">{account.username}</span>
                          <span class="account-platform-name">{account.platform}</span>
                        </div>
                      </div>
                      <button
                        class="card-close-btn"
                        title="Desconectar conta"
                        onclick={() => handleDisconnectAccount(account.id)}
                        aria-label="Desconectar conta"
                      >
                        ✕
                      </button>
                    </div>

                    <div class="card-details-banner">
                      <div class="details-chips">
                        <span class="chip-badge">🛡️ 11 items</span>
                        <span class="chip-badge">🎮 9 items</span>
                        <span class="chip-date">Member since Oct 17, 2021</span>
                      </div>
                      <button
                        class="refresh-conn-btn"
                        onclick={() => alert('Dados atualizados com a Steam!')}
                      >
                        Refresh
                      </button>
                    </div>

                    <div class="card-toggle-options">
                      <div class="card-opt-row">
                        <span class="opt-label">Display on profile</span>
                        <button
                          class="toggle-switch"
                          class:active={account.displayOnProfile}
                          onclick={() => (account.displayOnProfile = !account.displayOnProfile)}
                          role="switch"
                          aria-label="Exibir no perfil"
                          aria-checked={account.displayOnProfile}
                        >
                          <span class="toggle-knob"></span>
                        </button>
                      </div>

                      <div class="card-opt-row">
                        <span class="opt-label">Display details on profile</span>
                        <button
                          class="toggle-switch"
                          class:active={account.displayDetailsOnProfile}
                          onclick={() =>
                            (account.displayDetailsOnProfile = !account.displayDetailsOnProfile)}
                          role="switch"
                          aria-label="Exibir detalhes no perfil"
                          aria-checked={account.displayDetailsOnProfile}
                        >
                          <span class="toggle-knob"></span>
                        </button>
                      </div>
                    </div>
                  </div>
                {/each}
              </div>
            </div>

            <div class="content-divider"></div>

            <!-- Seção: Authorized Apps -->
            <div class="settings-group">
              <span class="group-title">Authorized Apps</span>
              <p class="group-subtext">
                These include third-party services you've given permission to access your Loqui
                account. You can review what each app can do and revoke access anytime.
              </p>

              <div class="server-search-wrap">
                <svg
                  class="search-icon-svg"
                  width="16"
                  height="16"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                >
                  <circle cx="11" cy="11" r="8" />
                  <line x1="21" y1="21" x2="16.65" y2="16.65" />
                </svg>
                <input
                  type="text"
                  class="clean-search-input"
                  placeholder="Search installed apps"
                  bind:value={authorizedAppsSearch}
                />
              </div>

              <div class="authorized-apps-list">
                {#each filteredAuthorizedApps as app (app.id)}
                  <div class="auth-app-card">
                    <div class="app-card-top">
                      <div class="app-icon-wrap">{app.icon}</div>
                      <div class="app-info-wrap">
                        <span class="app-name">{app.name}</span>
                        <span class="app-desc">{app.description}</span>
                        <div class="permissions-chips">
                          {#each app.permissions as perm}
                            <span class="perm-pill">{perm}</span>
                          {/each}
                        </div>
                      </div>
                      <button
                        class="deauthorize-btn"
                        onclick={() => handleDeauthorizeApp(app.id)}
                        aria-label={`Desautorizar ${app.name}`}
                      >
                        Deauthorize
                      </button>
                    </div>
                  </div>
                {/each}
              </div>
            </div>
          </section>
        {:else if appState.activeSettingsTab === 'developer'}
          <!-- ABA: DEVELOPER SETTINGS (CONFORME CAPTURA DE TELA 7) -->
          <section class="tab-pane developer-pane">
            <h1 class="page-title">Developer Settings</h1>

            <div class="settings-group">
              <!-- Developer Mode Toggle -->
              <div class="activity-toggle-item">
                <div class="activity-text">
                  <span class="activity-label">Developer Mode</span>
                  <span class="activity-sub">
                    Developer Mode exposes context menu items helpful for people writing apps using
                    the Loqui API.
                  </span>
                </div>
                <button
                  class="toggle-switch"
                  class:active={developerMode}
                  onclick={() => (developerMode = !developerMode)}
                  role="switch"
                  aria-label="Ativar Developer Mode"
                  aria-checked={developerMode}
                >
                  <span class="toggle-knob"></span>
                </button>
              </div>

              <!-- Application Test Mode Toggle -->
              <div class="activity-toggle-item">
                <div class="activity-text">
                  <span class="activity-label">Application Test Mode</span>
                  <span class="activity-sub">
                    Enter your Loqui application ID to enable test mode for that application.
                  </span>
                </div>
                <button
                  class="toggle-switch"
                  class:active={applicationTestMode}
                  onclick={() => (applicationTestMode = !applicationTestMode)}
                  role="switch"
                  aria-label="Ativar Application Test Mode"
                  aria-checked={applicationTestMode}
                >
                  <span class="toggle-knob"></span>
                </button>
              </div>

              {#if applicationTestMode}
                <div class="dev-test-mode-box">
                  <span class="small-header">Application ID</span>
                  <div class="dev-input-row">
                    <input
                      type="text"
                      class="clean-input"
                      placeholder="e.g. 109283749281734912"
                      bind:value={developerAppId}
                    />
                    <button class="primary-btn" onclick={handleSaveAppTestMode}>
                      Activate Test Mode
                    </button>
                  </div>
                  {#if devFeedback}
                    <span class="dev-success-msg">{devFeedback}</span>
                  {/if}
                </div>
              {/if}
            </div>
          </section>
        {:else}
          <!-- OUTRAS ABAS -->
          <section class="tab-pane">
            <h1 class="page-title">Notificações</h1>
            <p class="box-desc">Configurações de som e alertas em tempo real.</p>
          </section>
        {/if}
      </div>
    </main>
  </div>
{/if}

<style>
  .settings-overlay {
    position: fixed;
    inset: 0;
    z-index: 9999;
    display: flex;
    background-color: var(--bg-settings-content, #313338);
    color: var(--text-primary, #dbdee1);
    font-family: inherit;
    overflow: hidden;
    transition:
      background-color 0.2s ease,
      color 0.2s ease;
  }

  /* SIDEBAR ESQUERDA (ESTILO DISCORD) */
  .settings-sidebar {
    width: 240px;
    background-color: var(--bg-settings-sidebar, #2b2d31);
    display: flex;
    justify-content: flex-end;
    flex-shrink: 0;
    border-right: 1px solid var(--border-subtle, #1f2023);
    transition: background-color 0.2s ease;
  }

  .sidebar-inner {
    width: 218px;
    padding: 60px 6px 40px 16px;
    display: flex;
    flex-direction: column;
    overflow-y: auto;
  }

  .search-box {
    display: flex;
    align-items: center;
    gap: 8px;
    background-color: #1e1f22;
    padding: 6px 10px;
    border-radius: 4px;
    margin-bottom: 12px;
    color: #949ba4;
  }

  .search-box input {
    background: transparent;
    border: none;
    color: #dbdee1;
    font-size: 13px;
    outline: none;
    width: 100%;
  }

  .search-box input::placeholder {
    color: #949ba4;
  }

  .settings-nav {
    display: flex;
    flex-direction: column;
    gap: 4px;
    flex: 1;
  }

  .nav-section {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .section-title {
    font-size: 11px;
    font-weight: 700;
    color: #949ba4;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    padding: 6px 10px;
  }

  .nav-item {
    display: flex;
    align-items: center;
    gap: 10px;
    width: 100%;
    padding: 7px 10px;
    border-radius: 4px;
    border: none;
    background: transparent;
    color: #b5bac1;
    font-size: 14px;
    font-weight: 500;
    cursor: pointer;
    text-align: left;
    transition: all 0.15s ease;
  }

  .nav-item:hover {
    background-color: #35373c;
    color: #dbdee1;
  }

  .nav-item.active {
    background-color: #404249;
    color: #ffffff;
    font-weight: 600;
  }

  .nav-item.sub-item {
    padding-left: 28px;
    font-size: 13px;
    position: relative;
  }

  .sub-line {
    position: absolute;
    left: 18px;
    top: 0;
    bottom: 0;
    width: 2px;
    background-color: #3f4147;
  }

  .nav-item.active .sub-line {
    background-color: #ffffff;
  }

  .new-pill {
    background-color: #5865f2;
    color: #ffffff;
    font-size: 9px;
    font-weight: 700;
    padding: 1px 5px;
    border-radius: 8px;
    margin-left: auto;
  }

  .section-divider {
    height: 1px;
    background-color: #3f4147;
    margin: 8px 10px;
  }

  .logout-btn {
    color: #f23f43;
  }

  .logout-btn:hover {
    background-color: rgba(242, 63, 67, 0.1);
    color: #f23f43;
  }

  .sidebar-footer {
    padding: 16px 10px 0 10px;
    font-size: 11px;
    color: #949ba4;
    line-height: 1.5;
  }

  .build-links {
    color: #00a8fc;
    cursor: pointer;
  }

  /* CONTEÚDO PRINCIPAL (DIREITA) */
  .settings-content {
    flex: 1;
    background-color: var(--bg-settings-content, #313338);
    overflow-y: auto;
    position: relative;
    padding: 60px 40px 60px 40px;
    transition: background-color 0.2s ease;
  }

  .content-wrapper {
    max-width: 660px;
    position: relative;
  }

  /* BOTÃO ESC */
  .esc-wrapper {
    position: fixed;
    top: 50px;
    right: max(40px, calc(100vw - 940px));
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;
    user-select: none;
    z-index: 10;
  }

  .esc-btn {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    border: 2px solid #b5bac1;
    background: transparent;
    color: #b5bac1;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .esc-btn:hover {
    background-color: rgba(255, 255, 255, 0.1);
    color: #ffffff;
    border-color: #ffffff;
  }

  .esc-text {
    font-size: 11px;
    font-weight: 700;
    color: #b5bac1;
    letter-spacing: 0.05em;
  }

  /* PÁGINAS / ABAS */
  .page-title {
    font-size: 20px;
    font-weight: 700;
    color: #f2f3f5;
    margin: 0 0 24px 0;
  }

  .field-title {
    display: block;
    font-size: 12px;
    font-weight: 700;
    color: #b5bac1;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 8px;
  }

  .grid-2-cols {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 20px;
    margin-bottom: 24px;
  }

  .custom-select {
    width: 100%;
    background-color: #1e1f22;
    border: 1px solid #1e1f22;
    border-radius: 4px;
    color: #dbdee1;
    padding: 10px 12px;
    font-size: 14px;
    outline: none;
    cursor: pointer;
  }

  .volume-slider-group {
    margin-top: 14px;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .slider-label {
    font-size: 12px;
    color: #949ba4;
  }

  .custom-range {
    width: 100%;
    accent-color: #10b981;
    cursor: pointer;
  }

  .setting-box {
    margin-bottom: 24px;
  }

  .box-desc {
    font-size: 13px;
    color: #949ba4;
    line-height: 1.4;
    margin: 4px 0 12px 0;
  }

  .content-divider {
    height: 1px;
    background-color: #3f4147;
    margin: 24px 0;
  }

  .key-badge {
    background-color: #1e1f22;
    border: 1px solid #3f4147;
    color: #10b981;
    font-family: monospace;
    font-weight: 700;
    font-size: 14px;
    padding: 8px 16px;
    border-radius: 6px;
  }

  .record-btn {
    background-color: #4e5058;
    color: #ffffff;
    border: none;
    padding: 8px 16px;
    border-radius: 4px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
  }

  /* SWITCH ROWS */
  .switch-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 14px 0;
    border-bottom: 1px solid #3f4147;
  }

  .switch-row:last-child {
    border-bottom: none;
  }

  .switch-info {
    display: flex;
    flex-direction: column;
    gap: 3px;
    max-width: 500px;
  }

  .switch-title {
    font-size: 14px;
    font-weight: 600;
    color: #f2f3f5;
  }

  .switch-desc {
    font-size: 12px;
    color: #949ba4;
    line-height: 1.35;
  }

  .toggle-switch {
    width: 42px;
    height: 24px;
    background-color: #80848e;
    border-radius: 12px;
    border: none;
    position: relative;
    cursor: pointer;
    transition: background-color 0.2s;
    flex-shrink: 0;
  }

  .toggle-switch.active {
    background-color: #10b981;
  }

  .toggle-knob {
    width: 18px;
    height: 18px;
    background-color: #ffffff;
    border-radius: 50%;
    position: absolute;
    top: 3px;
    left: 3px;
    transition: transform 0.2s;
  }

  .toggle-switch.active .toggle-knob {
    transform: translateX(18px);
  }

  /* PROFILE CARD */
  .profile-card {
    background-color: #1e1f22;
    border-radius: 8px;
    overflow: hidden;
  }

  .profile-banner {
    height: 100px;
    background: linear-gradient(135deg, #10b981, #059669);
  }

  .profile-body {
    padding: 16px;
  }

  .profile-avatar-row {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    margin-top: -50px;
    margin-bottom: 16px;
  }

  .profile-avatar {
    width: 80px;
    height: 80px;
    border-radius: 50%;
    border: 6px solid #1e1f22;
    background-color: #2b2d31;
  }

  .edit-profile-btn {
    background-color: #5865f2;
    color: #ffffff;
    border: none;
    padding: 8px 16px;
    border-radius: 4px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
  }

  .profile-details-box {
    background-color: #2b2d31;
    border-radius: 8px;
    padding: 12px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .detail-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .detail-label {
    display: block;
    font-size: 11px;
    font-weight: 700;
    color: #b5bac1;
    text-transform: uppercase;
  }

  .detail-val {
    font-size: 14px;
    color: #f2f3f5;
  }

  .small-edit-btn {
    background-color: #4e5058;
    color: #ffffff;
    border: none;
    padding: 5px 12px;
    border-radius: 4px;
    font-size: 12px;
    cursor: pointer;
  }

  /* PROFILE LINKS (3 NO NORMAL / 6 NO LOQUI SPEED) */
  .profile-links-section {
    margin-top: 16px;
    background-color: #1e1f22;
    border-radius: 8px;
    padding: 18px;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .links-header-row {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 12px;
  }

  .links-counter-badge {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    gap: 4px;
    background: #2b2d31;
    padding: 6px 12px;
    border-radius: 6px;
    border: 1px solid rgba(255, 255, 255, 0.08);
  }

  .links-counter-badge.speed {
    background: linear-gradient(135deg, rgba(16, 185, 129, 0.15), rgba(5, 150, 105, 0.1));
    border-color: rgba(16, 185, 129, 0.4);
  }

  .counter-text {
    font-size: 13px;
    font-weight: 700;
    color: #f2f3f5;
  }

  .plan-tag {
    font-size: 10px;
    font-weight: 700;
    color: #949ba4;
    text-transform: uppercase;
  }

  .links-counter-badge.speed .plan-tag {
    color: #34d399;
  }

  .links-list {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .empty-links-state {
    font-size: 13px;
    color: #949ba4;
    padding: 12px;
    text-align: center;
    background: #2b2d31;
    border-radius: 6px;
  }

  .link-item-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 14px;
    background: #2b2d31;
    border-radius: 6px;
    transition: background 0.15s ease;
  }

  .link-item-row:hover {
    background: #35373c;
  }

  .link-left {
    display: flex;
    align-items: center;
    gap: 12px;
    min-width: 0;
  }

  .platform-icon {
    font-size: 18px;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .link-texts {
    display: flex;
    flex-direction: column;
    min-width: 0;
  }

  .link-label {
    font-size: 13px;
    font-weight: 600;
    color: #f2f3f5;
  }

  .link-url {
    font-size: 12px;
    color: #00a8fc;
    text-decoration: none;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .link-url:hover {
    text-decoration: underline;
  }

  .remove-link-btn {
    background: transparent;
    border: none;
    color: #949ba4;
    cursor: pointer;
    padding: 6px;
    border-radius: 4px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.15s ease;
  }

  .remove-link-btn:hover {
    color: #ed4245;
    background: rgba(237, 66, 69, 0.1);
  }

  /* Form de Adicionar Link */
  .add-link-form {
    background: #232428;
    border: 1px dashed rgba(255, 255, 255, 0.15);
    border-radius: 8px;
    padding: 14px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .form-title {
    font-size: 12px;
    font-weight: 700;
    color: #dbdee1;
    text-transform: uppercase;
  }

  .form-grid {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
  }

  .input-col {
    display: flex;
    flex-direction: column;
    gap: 4px;
    flex: 1;
    min-width: 130px;
  }

  .input-col.grow {
    flex: 2;
    min-width: 180px;
  }

  .form-label {
    font-size: 11px;
    font-weight: 700;
    color: #949ba4;
  }

  .link-select,
  .link-input {
    background: #1e1f22;
    border: 1px solid rgba(255, 255, 255, 0.1);
    color: #f2f3f5;
    padding: 8px 10px;
    border-radius: 4px;
    font-size: 13px;
    outline: none;
  }

  .link-select:focus,
  .link-input:focus {
    border-color: #5865f2;
  }

  .form-actions {
    display: flex;
    justify-content: flex-end;
  }

  .add-link-submit-btn {
    background: #5865f2;
    color: #ffffff;
    border: none;
    padding: 8px 16px;
    border-radius: 4px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    transition: background 0.15s ease;
  }

  .add-link-submit-btn:hover {
    background: #4752c4;
  }

  /* Callout de Upgrade para Loqui Speed */
  .speed-upgrade-callout {
    background: linear-gradient(135deg, rgba(16, 185, 129, 0.15), rgba(5, 150, 105, 0.08));
    border: 1px solid rgba(16, 185, 129, 0.35);
    border-radius: 8px;
    padding: 14px 16px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .callout-content {
    display: flex;
    gap: 12px;
    align-items: flex-start;
  }

  .callout-icon {
    font-size: 22px;
    line-height: 1;
  }

  .callout-title {
    font-size: 14px;
    font-weight: 700;
    color: #34d399;
    margin: 0 0 4px 0;
  }

  .callout-text {
    font-size: 13px;
    color: #dbdee1;
    margin: 0;
    line-height: 1.4;
  }

  .callout-cta-btn {
    background: linear-gradient(135deg, #10b981, #059669);
    color: #ffffff;
    border: none;
    padding: 9px 16px;
    border-radius: 6px;
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
    transition:
      transform 0.15s ease,
      box-shadow 0.15s ease;
    align-self: flex-start;
  }

  .callout-cta-btn:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
  }

  .speed-max-notice {
    font-size: 13px;
    font-weight: 600;
    color: #34d399;
    background: rgba(16, 185, 129, 0.1);
    border: 1px solid rgba(16, 185, 129, 0.2);
    padding: 10px 14px;
    border-radius: 6px;
    text-align: center;
  }

  .feedback-msg {
    font-size: 12px;
    padding: 8px 12px;
    border-radius: 4px;
  }

  .feedback-msg.error {
    background: rgba(237, 66, 69, 0.15);
    color: #ed4245;
    border: 1px solid rgba(237, 66, 69, 0.3);
  }

  .feedback-msg.success {
    background: rgba(16, 185, 129, 0.15);
    color: #34d399;
    border: 1px solid rgba(16, 185, 129, 0.3);
  }

  /* PERF STATS CARD */
  .perf-stats-card {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 14px;
    background-color: #2b2d31;
    border: 1px solid #1e1f22;
    border-radius: 8px;
    padding: 20px;
    margin-bottom: 24px;
  }

  .perf-metric {
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    gap: 4px;
  }

  .metric-num {
    font-size: 24px;
    font-weight: 800;
    color: #ffffff;
  }

  .perf-metric.highlight .metric-num {
    color: #10b981;
  }

  .metric-label {
    font-size: 12px;
    color: #949ba4;
  }

  /* ESTILOS DOS TEMAS (EXATAMENTE COMO NA IMAGEM) */
  .theme-toggle-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 0;
  }

  .theme-toggle-info {
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .theme-toggle-title {
    font-size: 15px;
    font-weight: 600;
    color: #f2f3f5;
  }

  .theme-toggle-desc {
    font-size: 13px;
    color: #949ba4;
  }

  .theme-swatches-section {
    margin-top: 10px;
  }

  .swatches-grid {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-top: 12px;
  }

  .swatch-container {
    position: relative;
    display: flex;
    flex-direction: column;
    align-items: center;
  }

  .swatch-btn {
    width: 60px;
    height: 60px;
    border-radius: 10px;
    cursor: pointer;
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    transition:
      transform 0.15s ease,
      border-color 0.15s ease,
      box-shadow 0.15s ease;
    border: 2px solid transparent;
  }

  .swatch-btn:hover {
    transform: translateY(-2px);
  }

  .swatch-btn.selected {
    border: 2.5px solid #5865f2;
    box-shadow: 0 0 0 1px #5865f2;
  }

  .swatch-light {
    background-color: #ffffff;
    border: 1px solid #d5d8dc;
  }

  .swatch-ash {
    background-color: #383a40;
    border: 1px solid #484b52;
  }

  .swatch-dark {
    background-color: #232428;
    border: 1px solid #2e3035;
  }

  .swatch-midnight {
    background-color: #000000;
    border: 1px solid #1a1b1e;
  }

  .swatch-sync {
    background-color: #ffffff;
    border: 1px solid #d5d8dc;
  }

  .check-badge {
    position: absolute;
    top: -6px;
    right: -6px;
    width: 20px;
    height: 20px;
    background-color: #5865f2;
    border: 2px solid #1e1f22;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  /* TOOLTIP ESTILO DISCORD COM SETINHA */
  .swatch-tooltip {
    position: absolute;
    bottom: calc(100% + 10px);
    background-color: #111214;
    color: #f2f3f5;
    font-size: 13px;
    font-weight: 600;
    padding: 6px 12px;
    border-radius: 5px;
    white-space: nowrap;
    opacity: 0;
    pointer-events: none;
    transform: translateY(4px);
    transition:
      opacity 0.15s ease,
      transform 0.15s ease;
    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.4);
    z-index: 20;
  }

  .swatch-tooltip::after {
    content: '';
    position: absolute;
    top: 100%;
    left: 50%;
    transform: translateX(-50%);
    border-width: 5px;
    border-style: solid;
    border-color: #111214 transparent transparent transparent;
  }

  .swatch-container:hover .swatch-tooltip {
    opacity: 1;
    transform: translateY(0);
  }

  /* ESTILOS FIÉIS ÀS 4 IMAGENS DE VOZ & VÍDEO DO DISCORD */
  .sub-section-title {
    font-size: 16px;
    font-weight: 700;
    color: #f2f3f5;
    margin: 0 0 16px 0;
  }

  .discord-btn-primary {
    background-color: #5865f2;
    color: #ffffff;
    border: none;
    border-radius: 4px;
    padding: 9px 20px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: background-color 0.15s ease;
    white-space: nowrap;
  }

  .discord-btn-primary:hover {
    background-color: #4752c4;
  }

  .discord-btn-primary.testing {
    background-color: #da373c;
  }

  .calib-btn-emerald {
    background-color: #10b981;
    color: #000000;
    border: none;
    border-radius: 4px;
    padding: 9px 16px;
    font-size: 13px;
    font-weight: 800;
    cursor: pointer;
    transition: all 0.15s ease;
    white-space: nowrap;
    box-shadow: 0 0 10px rgba(16, 185, 129, 0.3);
  }

  .calib-btn-emerald:hover {
    background-color: #34d399;
    box-shadow: 0 0 16px rgba(16, 185, 129, 0.5);
  }

  /* Equalizer de barrinhas da Imagem 4 */
  .mic-test-section {
    margin-top: 8px;
    margin-bottom: 24px;
  }

  .mic-test-top {
    display: flex;
    align-items: center;
    gap: 16px;
    margin-bottom: 8px;
  }

  .bars-equalizer-track {
    flex: 1;
    display: flex;
    align-items: center;
    gap: 4px;
    height: 24px;
    overflow: hidden;
  }

  .eq-bar {
    flex: 1;
    height: 18px;
    background-color: #4e5058;
    border-radius: 2px;
    transition:
      background-color 0.08s ease,
      height 0.08s ease;
  }

  .eq-bar.active {
    background-color: #5865f2;
    height: 24px;
  }

  .help-text {
    font-size: 13px;
    color: #949ba4;
    margin: 0;
  }

  .blue-link {
    color: #00a8fc;
    text-decoration: none;
  }

  .blue-link:hover {
    text-decoration: underline;
  }

  /* Input Profile Options (Imagem 4 & 3) */
  .radio-options-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
    margin-top: 8px;
  }

  .radio-item-row {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    cursor: pointer;
    user-select: none;
  }

  .radio-item-row input[type='radio'] {
    margin-top: 3px;
    accent-color: #5865f2;
    cursor: pointer;
    width: 18px;
    height: 18px;
  }

  .radio-item-texts {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .radio-main-title {
    font-size: 15px;
    font-weight: 600;
    color: #f2f3f5;
  }

  .radio-sub-desc {
    font-size: 13px;
    color: #949ba4;
    line-height: 1.35;
  }

  /* Sensitivity Meter */
  .sensitivity-meter-track {
    width: 100%;
    height: 8px;
    background-color: #4e5058;
    border-radius: 4px;
    margin-top: 10px;
    overflow: hidden;
  }

  .sensitivity-meter-fill {
    height: 100%;
    background-color: #10b981;
    border-radius: 4px;
    transition: width 0.1s ease;
  }

  /* Noise Suppression */
  .noise-suppression-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
  }

  .narrow-select {
    width: 220px;
  }

  .krisp-badge {
    margin-top: 6px;
  }

  .krisp-logo {
    font-weight: 800;
    font-size: 16px;
    color: #f2f3f5;
    letter-spacing: -0.05em;
  }

  .inline-keybind-config {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-top: 6px;
  }

  .record-btn.small {
    padding: 4px 10px;
    font-size: 12px;
  }

  /* Accordions (Show Advanced Voice, Show Advanced Stream, Show 18 More Sounds, Show Diagnostics) */
  .accordion-item {
    border-top: 1px solid #3f4147;
    padding: 14px 0;
  }

  .accordion-header-btn {
    width: 100%;
    background: transparent;
    border: none;
    display: flex;
    align-items: center;
    justify-content: space-between;
    text-align: left;
    cursor: pointer;
    color: inherit;
    padding: 0;
  }

  .accordion-title {
    display: block;
    font-size: 14px;
    font-weight: 600;
    color: #f2f3f5;
  }

  .accordion-desc {
    display: block;
    font-size: 12px;
    color: #949ba4;
    margin-top: 2px;
  }

  .chevron-icon {
    color: #b5bac1;
    transition: transform 0.2s ease;
  }

  .chevron-icon.expanded {
    transform: rotate(180deg);
  }

  .accordion-body {
    padding-top: 12px;
  }

  /* Sounds (Imagem 2) */
  .preview-sound-link {
    background: transparent;
    border: none;
    color: #00a8fc;
    font-size: 13px;
    cursor: pointer;
    padding: 0;
    text-align: left;
  }

  .preview-sound-link:hover {
    text-decoration: underline;
  }

  /* Related Settings: Notifications Card (Imagem 2) */
  .related-settings-card {
    display: flex;
    align-items: center;
    gap: 14px;
    background-color: #2b2d31;
    border: 1px solid #1e1f22;
    border-radius: 8px;
    padding: 12px 16px;
    margin-top: 16px;
    cursor: pointer;
    transition: background-color 0.15s ease;
  }

  .related-settings-card:hover {
    background-color: #35373c;
  }

  .related-icon-box {
    width: 36px;
    height: 36px;
    background-color: #1e1f22;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #f2f3f5;
    flex-shrink: 0;
  }

  .related-texts {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .related-title {
    font-size: 14px;
    font-weight: 600;
    color: #f2f3f5;
  }

  .related-desc {
    font-size: 12px;
    color: #949ba4;
  }

  .related-arrow {
    color: #b5bac1;
  }

  /* Entrance Sounds (Imagem 1) */
  .entrance-sounds-box {
    margin-top: 20px;
  }

  .entrance-fields-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
    margin-top: 12px;
  }

  .entrance-field {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .mini-field-label {
    font-size: 12px;
    font-weight: 700;
    color: #b5bac1;
    text-transform: uppercase;
    letter-spacing: 0.05em;
  }

  .sound-select-box {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background-color: #1e1f22;
    border: 1px solid #1e1f22;
    border-radius: 4px;
    padding: 10px 12px;
    color: #dbdee1;
    font-size: 14px;
  }

  .sound-select-left {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .edit-sound-icon-btn {
    background: transparent;
    border: none;
    color: #b5bac1;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .edit-sound-icon-btn:hover {
    color: #ffffff;
  }

  /* Reset all Voice & Video settings (Imagem 1) */
  .reset-settings-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 16px 0;
    border-top: 1px solid #3f4147;
    margin-top: 16px;
  }

  .reset-btn {
    background-color: #e3e5e8;
    color: #da373c;
    border: none;
    border-radius: 4px;
    padding: 8px 24px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: background-color 0.15s ease;
  }

  .reset-btn:hover {
    background-color: #d1d5db;
  }

  /* MESSAGING PERMISSIONS STYLES (DISCORD REPLICATION) */
  .messaging-permissions-pane {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .messaging-sub-section {
    scroll-margin-top: 40px;
  }

  .sub-page-title {
    font-size: 20px;
    font-weight: 700;
    color: var(--text-primary, #f2f3f5);
    margin: 0 0 16px 0;
  }

  .pane-divider {
    height: 1px;
    background-color: rgba(255, 255, 255, 0.08);
    margin: 32px 0 20px 0;
  }

  .inline-link {
    color: #00a8fc;
    text-decoration: none;
    font-weight: 500;
  }

  .inline-link:hover {
    text-decoration: underline;
  }

  .helper-subtext {
    font-size: 12px;
    color: #949ba4;
    margin: 10px 0 0 0;
    line-height: 1.4;
  }

  /* Sensitive Content Filter Matrix */
  .sensitive-filter-matrix {
    display: flex;
    gap: 16px;
    background-color: #2b2d31;
    border-radius: 8px;
    padding: 16px;
    margin-top: 14px;
    border: 1px solid rgba(255, 255, 255, 0.04);
  }

  .filter-category-tabs {
    display: flex;
    flex-direction: column;
    width: 200px;
    border-right: 1px solid rgba(255, 255, 255, 0.08);
    padding-right: 12px;
    gap: 4px;
  }

  .filter-cat-btn {
    background: transparent;
    border: none;
    text-align: left;
    padding: 10px 12px;
    font-size: 13px;
    font-weight: 600;
    color: #949ba4;
    cursor: pointer;
    border-left: 2px solid transparent;
    transition: all 0.15s ease;
  }

  .filter-cat-btn:hover {
    color: #dbdee1;
    background: rgba(255, 255, 255, 0.03);
  }

  .filter-cat-btn.active {
    color: #5865f2;
    border-left-color: #5865f2;
    font-weight: 700;
    background: rgba(88, 101, 242, 0.08);
    border-radius: 0 4px 4px 0;
  }

  .filter-rules-col {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 14px;
    justify-content: center;
    padding-left: 8px;
  }

  .filter-rule-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }

  .rule-label {
    font-size: 13px;
    color: #dbdee1;
    font-weight: 500;
  }

  .action-select-wrap {
    position: relative;
  }

  .action-select {
    background: #1e1f22;
    border: 1px solid rgba(255, 255, 255, 0.1);
    color: #f2f3f5;
    padding: 6px 14px;
    border-radius: 4px;
    font-size: 13px;
    font-weight: 600;
    outline: none;
    cursor: pointer;
    transition: border-color 0.15s ease;
  }

  .action-select:focus {
    border-color: #5865f2;
  }

  /* Spam Filters Radio Group */
  .radio-group-vertical {
    display: flex;
    flex-direction: column;
    gap: 14px;
    margin-top: 14px;
  }

  .radio-option {
    display: flex;
    align-items: center;
    gap: 12px;
    cursor: pointer;
    font-size: 14px;
    color: #dbdee1;
  }

  .radio-option input[type='radio'] {
    appearance: none;
    width: 18px;
    height: 18px;
    border: 2px solid #b5bac1;
    border-radius: 50%;
    outline: none;
    cursor: pointer;
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.15s ease;
  }

  .radio-option input[type='radio']:checked {
    border-color: #5865f2;
  }

  .radio-option input[type='radio']:checked::after {
    content: '';
    width: 10px;
    height: 10px;
    background-color: #5865f2;
    border-radius: 50%;
    position: absolute;
  }

  .radio-label-text {
    font-weight: 500;
  }

  /* Server Scope Dropdown */
  .server-scope-dropdown-wrap {
    margin-bottom: 14px;
  }

  .server-scope-box {
    display: flex;
    align-items: center;
    gap: 10px;
    background: #1e1f22;
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 4px;
    padding: 8px 12px;
    max-width: 440px;
  }

  .scope-icon {
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .server-scope-select {
    flex: 1;
    background: transparent;
    border: none;
    color: #f2f3f5;
    font-size: 14px;
    font-weight: 600;
    outline: none;
    cursor: pointer;
  }

  /* Connected Games No Games Box */
  .no-games-box {
    background: #2b2d31;
    border-radius: 8px;
    padding: 44px 20px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 6px;
    text-align: center;
  }

  .no-games-title {
    font-size: 16px;
    font-weight: 700;
    color: #f2f3f5;
    margin: 0;
  }

  .no-games-sub {
    font-size: 13px;
    color: #949ba4;
    margin: 0;
  }

  /* Related Settings Box */
  .related-settings-block {
    margin-top: 24px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .related-title {
    font-size: 12px;
    font-weight: 700;
    color: #949ba4;
    text-transform: uppercase;
  }

  .related-card-btn {
    display: flex;
    align-items: center;
    gap: 14px;
    background: #2b2d31;
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 8px;
    padding: 12px 16px;
    cursor: pointer;
    transition: background-color 0.15s ease;
    width: 100%;
    text-align: left;
  }

  .related-card-btn:hover {
    background: #35373c;
  }

  .related-icon-box {
    width: 36px;
    height: 36px;
    border-radius: 8px;
    background: #1e1f22;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #f2f3f5;
    flex-shrink: 0;
  }

  .related-info {
    display: flex;
    flex-direction: column;
  }

  .related-name {
    font-size: 14px;
    font-weight: 600;
    color: #f2f3f5;
  }

  .related-sub {
    font-size: 12px;
    color: #949ba4;
  }

  .chevron-icon {
    margin-left: auto;
    color: #949ba4;
  }

  /* ACCESSIBILITY STYLES (DISCORD REPLICATION) */
  .a11y-pane {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .a11y-sub-section {
    scroll-margin-top: 40px;
  }

  /* Chat Preview Box (Imagem 1) */
  .a11y-preview-section {
    margin-bottom: 24px;
  }

  .preview-header-label {
    display: block;
    font-size: 12px;
    font-weight: 700;
    color: #949ba4;
    text-transform: uppercase;
    margin-bottom: 8px;
  }

  .a11y-chat-preview-box {
    background-color: #2b2d31;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 8px;
    padding: 20px;
    display: flex;
    flex-direction: column;
    gap: var(--preview-group-space, 8px);
    position: relative;
    overflow: hidden;
  }

  .preview-msg-group {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .preview-msg-line {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
    font-size: var(--preview-font-size, 16px);
  }

  .preview-timestamp {
    font-size: 11px;
    color: #949ba4;
  }

  .preview-username {
    font-weight: 600;
    color: #f2f3f5;
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .preview-username.styled-name {
    color: #a855f7;
    font-weight: 700;
  }

  .game-badge {
    background: #eab308;
    color: #000000;
    font-size: 9px;
    font-weight: 800;
    padding: 1px 4px;
    border-radius: 3px;
    text-transform: uppercase;
  }

  .preview-text {
    color: #dbdee1;
  }

  .preview-link {
    color: #00a8fc;
    text-decoration: none;
  }

  .preview-link:hover,
  .preview-link.always-underlined {
    text-decoration: underline;
  }

  .preview-avatars-corner {
    margin-left: auto;
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .mini-avatar {
    width: 20px;
    height: 20px;
    border-radius: 50%;
    position: relative;
  }

  .mini-avatar.online {
    background: #5865f2;
    border: 2px solid #23a55a;
  }

  .mini-avatar.idle {
    background: #5865f2;
    border: 2px solid #f0b232;
  }

  .mini-avatar.dnd {
    background: #5865f2;
    border: 2px solid #f23f43;
  }

  .preview-reactions {
    display: flex;
    gap: 6px;
    margin-left: 54px;
  }

  .preview-reaction {
    background: #1e1f22;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 6px;
    padding: 3px 8px;
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 12px;
    color: #b5bac1;
  }

  .preview-reaction.active {
    background: rgba(88, 101, 242, 0.15);
    border-color: #5865f2;
    color: #5865f2;
  }

  .reaction-count {
    font-weight: 700;
  }

  .preview-btn-row {
    display: flex;
    justify-content: flex-end;
    margin-top: 8px;
  }

  .preview-example-btn {
    background: #5865f2;
    color: #ffffff;
    border: none;
    border-radius: 4px;
    padding: 8px 16px;
    font-size: 13px;
    font-weight: 600;
    cursor: default;
  }

  /* Discord Sliders with Ticks */
  .scale-slider-wrap {
    display: flex;
    flex-direction: column;
    gap: 8px;
    margin: 14px 0;
  }

  .scale-labels {
    display: flex;
    justify-content: space-between;
  }

  .scale-label {
    background: transparent;
    border: none;
    font-size: 11px;
    font-weight: 600;
    color: #949ba4;
    cursor: pointer;
    padding: 2px 4px;
    border-radius: 4px;
    transition: color 0.15s ease;
  }

  .scale-label.active {
    color: #ffffff;
    font-weight: 700;
  }

  .discord-slider {
    appearance: none;
    width: 100%;
    height: 6px;
    background: #4e5058;
    border-radius: 3px;
    outline: none;
    cursor: pointer;
  }

  .discord-slider::-webkit-slider-thumb {
    appearance: none;
    width: 20px;
    height: 20px;
    border-radius: 50%;
    background: #ffffff;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
    cursor: grab;
    transition: transform 0.1s ease;
  }

  .discord-slider::-webkit-slider-thumb:hover {
    transform: scale(1.15);
  }

  /* Dropdown Row */
  .dropdown-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    padding: 12px 0 4px 0;
  }

  .dropdown-info {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .dropdown-title {
    font-size: 14px;
    font-weight: 600;
    color: #f2f3f5;
  }

  .dropdown-desc {
    font-size: 13px;
    color: #949ba4;
  }

  .styled-select {
    background: #1e1f22;
    border: 1px solid rgba(255, 255, 255, 0.1);
    color: #f2f3f5;
    padding: 8px 16px;
    border-radius: 4px;
    font-size: 14px;
    font-weight: 600;
    outline: none;
    cursor: pointer;
    min-width: 160px;
  }

  /* TTS Preview Button */
  .tts-preview-btn-wrap {
    margin: 10px 0 16px 0;
  }

  .tts-preview-btn {
    background: #5865f2;
    color: #ffffff;
    border: none;
    border-radius: 4px;
    padding: 7px 16px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    transition: background 0.15s ease;
  }

  .tts-preview-btn:hover {
    background: #4752c4;
  }

  /* Sticker Animations Block */
  .radio-box-section {
    padding-top: 14px;
    border-top: 1px solid rgba(255, 255, 255, 0.05);
    margin-top: 14px;
  }

  .radio-label-block {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .radio-subtext {
    font-size: 12px;
    color: #949ba4;
    line-height: 1.4;
  }

  .slider-box-row {
    padding: 12px 0;
  }

  /* KEYBINDS & SYSTEM STYLES (DISCORD REPLICATION) */
  .keybinds-pane {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .keybinds-sub-section {
    margin-bottom: 24px;
  }

  .section-header-with-btn {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 16px;
    margin-bottom: 16px;
  }

  .add-keybind-btn {
    background-color: #5865f2;
    color: #ffffff;
    border: none;
    border-radius: 4px;
    padding: 8px 16px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    transition: background-color 0.15s ease;
    white-space: nowrap;
  }

  .add-keybind-btn:hover {
    background-color: #4752c4;
  }

  .keybind-info-alert {
    display: flex;
    align-items: center;
    gap: 12px;
    background-color: rgba(88, 101, 242, 0.1);
    border: 1px solid rgba(88, 101, 242, 0.3);
    border-radius: 6px;
    padding: 12px 16px;
    margin-bottom: 12px;
    font-size: 13px;
    color: #dbdee1;
  }

  .keybind-info-alert svg {
    color: #5865f2;
    flex-shrink: 0;
  }

  .empty-keybinds-notice {
    font-size: 14px;
    color: #949ba4;
    padding: 12px 0;
  }

  .custom-keybind-editor {
    display: flex;
    align-items: flex-end;
    gap: 12px;
    background: #2b2d31;
    border: 1px dashed rgba(255, 255, 255, 0.15);
    border-radius: 6px;
    padding: 14px;
    margin-bottom: 16px;
  }

  .editor-col {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .editor-col.grow {
    flex: 1;
  }

  .save-kb-btn {
    background: #23a55a;
    color: #ffffff;
    border: none;
    padding: 8px 16px;
    border-radius: 4px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    height: 38px;
  }

  .kb-category-title {
    font-size: 16px;
    font-weight: 700;
    color: #f2f3f5;
    margin: 16px 0 4px 0;
  }

  .keybind-rows-table {
    display: flex;
    flex-direction: column;
    background-color: #2b2d31;
    border-radius: 8px;
    overflow: hidden;
    border: 1px solid rgba(255, 255, 255, 0.04);
    margin-top: 12px;
  }

  .keybind-row-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 16px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.04);
    gap: 16px;
  }

  .keybind-row-item:last-child {
    border-bottom: none;
  }

  .kb-action-label {
    font-size: 14px;
    color: #dbdee1;
    font-weight: 500;
  }

  .kb-keys-wrap {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .kb-keys-wrap.multi-line {
    flex-direction: column;
    align-items: flex-end;
    gap: 4px;
  }

  .keys-line {
    display: flex;
    align-items: center;
    gap: 4px;
  }

  .discord-kbd {
    background-color: #1e1f22;
    border: 1px solid rgba(255, 255, 255, 0.12);
    box-shadow: inset 0 -2px 0 rgba(0, 0, 0, 0.4);
    border-radius: 4px;
    padding: 3px 8px;
    font-size: 11px;
    font-weight: 700;
    color: #dbdee1;
    font-family: inherit;
    display: inline-block;
    line-height: 1.2;
    letter-spacing: 0.5px;
  }

  /* Trace Capture */
  .trace-capture-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
  }

  .trace-info {
    flex: 1;
  }

  .capture-btn {
    background-color: #5865f2;
    color: #ffffff;
    border: none;
    border-radius: 4px;
    padding: 9px 22px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    transition: background-color 0.15s ease;
    white-space: nowrap;
  }

  .capture-btn:hover:not(:disabled) {
    background-color: #4752c4;
  }

  .capture-btn.recording {
    background-color: #f23f43;
    animation: pulse 1s infinite;
  }

  @keyframes pulse {
    0%,
    100% {
      opacity: 1;
    }
    50% {
      opacity: 0.7;
    }
  }

  /* LANGUAGE & TIME STYLES (DISCORD REPLICATION) */
  .language-pane {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .language-box {
    max-width: 580px;
  }

  .language-dropdown-wrapper {
    position: relative;
    margin: 12px 0 24px 0;
  }

  .lang-select-button {
    width: 100%;
    display: flex;
    align-items: center;
    gap: 12px;
    background-color: #1e1f22;
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 4px;
    padding: 10px 14px;
    color: #f2f3f5;
    font-size: 14px;
    font-weight: 500;
    cursor: pointer;
    transition: border-color 0.15s ease;
  }

  .lang-select-button:hover,
  .lang-select-button.open {
    border-color: #5865f2;
  }

  .lang-flag {
    font-size: 18px;
    line-height: 1;
  }

  .lang-text {
    flex: 1;
    text-align: left;
  }

  .dropdown-arrow {
    color: #949ba4;
    transition: transform 0.2s ease;
  }

  .dropdown-arrow.rotated {
    transform: rotate(180deg);
  }

  .language-options-menu {
    position: absolute;
    top: calc(100% + 4px);
    left: 0;
    right: 0;
    z-index: 50;
    background-color: #2b2d31;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 6px;
    max-height: 280px;
    overflow-y: auto;
    padding: 6px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .lang-option-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 8px 12px;
    border-radius: 4px;
    background: transparent;
    border: none;
    cursor: pointer;
    transition: background-color 0.1s ease;
    width: 100%;
  }

  .lang-option-row:hover {
    background-color: rgba(255, 255, 255, 0.06);
  }

  .lang-option-row.selected {
    background-color: rgba(88, 101, 242, 0.12);
  }

  .lang-left-info {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .opt-flag {
    font-size: 16px;
  }

  .opt-native {
    font-size: 14px;
    font-weight: 500;
    color: #f2f3f5;
  }

  .lang-right-info {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .opt-english {
    font-size: 13px;
    color: #949ba4;
  }

  .check-mark {
    color: #5865f2;
    font-weight: 800;
    font-size: 14px;
  }

  .time-format-section {
    padding-top: 18px;
    border-top: 1px solid rgba(255, 255, 255, 0.06);
  }

  /* --- NOVOS ESTILOS: REGISTERED GAMES, ACTIVITY PRIVACY, CONNECTIONS & DEVELOPER --- */
  .no-game-box {
    background: #2b2d31;
    border-radius: 8px;
    padding: 20px;
    border: 1px solid rgba(255, 255, 255, 0.06);
    display: flex;
    flex-direction: column;
    gap: 6px;
    margin-top: 8px;
  }

  .no-game-title {
    font-size: 16px;
    font-weight: 700;
    color: #f2f3f5;
  }

  .no-game-desc {
    font-size: 14px;
    color: #949ba4;
  }

  .inline-link-btn {
    background: none;
    border: none;
    color: #00a8fc;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    padding: 0;
    margin-left: 4px;
    text-decoration: underline;
  }

  .add-game-inline-form {
    margin-top: 12px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .add-game-actions {
    display: flex;
    gap: 8px;
  }

  .added-games-list {
    display: flex;
    flex-direction: column;
    gap: 8px;
    margin-top: 8px;
  }

  .added-game-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 14px 16px;
    background: #2b2d31;
    border-radius: 8px;
    border: 1px solid rgba(255, 255, 255, 0.04);
  }

  .game-info {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .game-icon-badge {
    width: 38px;
    height: 38px;
    border-radius: 8px;
    background: rgba(255, 255, 255, 0.05);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 20px;
  }

  .game-meta {
    display: flex;
    flex-direction: column;
  }

  .game-name {
    font-size: 15px;
    font-weight: 600;
    color: #f2f3f5;
  }

  .game-last-played {
    font-size: 12px;
    color: #949ba4;
  }

  .game-row-actions {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .icon-delete-btn {
    background: none;
    border: none;
    color: #949ba4;
    cursor: pointer;
    font-size: 16px;
    padding: 4px 8px;
    transition: color 0.15s ease;
  }

  .icon-delete-btn:hover {
    color: #f23f43;
  }

  .related-setting-card {
    width: 100%;
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 16px;
    background: #2b2d31;
    border: 1px solid rgba(255, 255, 255, 0.04);
    border-radius: 8px;
    cursor: pointer;
    text-align: left;
    transition: background 0.15s ease;
    margin-top: 8px;
  }

  .related-setting-card:hover {
    background: #313338;
  }

  .card-icon-wrap {
    width: 38px;
    height: 38px;
    border-radius: 8px;
    background: rgba(255, 255, 255, 0.05);
    display: flex;
    align-items: center;
    justify-content: center;
    color: #f2f3f5;
    flex-shrink: 0;
  }

  .card-text {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .card-title {
    font-size: 15px;
    font-weight: 600;
    color: #f2f3f5;
  }

  .card-desc {
    font-size: 12px;
    color: #949ba4;
    line-height: 1.4;
  }

  .card-arrow {
    font-size: 22px;
    color: #949ba4;
    font-weight: 300;
  }

  .activity-toggle-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 16px 0;
    border-bottom: 1px solid rgba(255, 255, 255, 0.04);
  }

  .activity-text {
    display: flex;
    flex-direction: column;
    gap: 4px;
    padding-right: 20px;
  }

  .activity-label {
    font-size: 15px;
    font-weight: 600;
    color: #f2f3f5;
  }

  .activity-sub {
    font-size: 13px;
    color: #949ba4;
    line-height: 1.4;
  }

  .sub-related-section {
    margin-top: 20px;
  }

  .radio-settings-block {
    margin-top: 10px;
  }

  .radio-block-title {
    font-size: 14px;
    font-weight: 600;
    color: #f2f3f5;
    display: block;
  }

  .radio-block-sub {
    font-size: 13px;
    color: #949ba4;
    margin-bottom: 12px;
    display: block;
  }

  .custom-radio-group {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .custom-radio-option {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 12px 14px;
    border-radius: 6px;
    background: #2b2d31;
    cursor: pointer;
    transition: background 0.15s ease;
    border: 1px solid transparent;
  }

  .custom-radio-option:hover {
    background: #35373c;
  }

  .custom-radio-option.selected {
    background: rgba(88, 101, 242, 0.12);
    border-color: rgba(88, 101, 242, 0.4);
  }

  .custom-radio-option input[type='radio'] {
    display: none;
  }

  .radio-circle {
    width: 18px;
    height: 18px;
    border-radius: 50%;
    border: 2px solid #b5bac1;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    transition: all 0.15s ease;
  }

  .custom-radio-option.selected .radio-circle {
    border-color: #5865f2;
    background: #5865f2;
    box-shadow: inset 0 0 0 3px #1e1f22;
  }

  .radio-label-text {
    font-size: 14px;
    color: #dbdee1;
    font-weight: 500;
  }

  .server-search-wrap {
    display: flex;
    align-items: center;
    gap: 10px;
    background: #1e1f22;
    border-radius: 4px;
    padding: 8px 12px;
    margin-top: 16px;
  }

  .search-icon-svg {
    color: #949ba4;
    flex-shrink: 0;
  }

  .clean-search-input {
    background: transparent;
    border: none;
    outline: none;
    color: #f2f3f5;
    font-size: 14px;
    width: 100%;
  }

  .servers-table-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 16px;
    margin-bottom: 8px;
    font-size: 12px;
    font-weight: 700;
    color: #949ba4;
    text-transform: uppercase;
  }

  .sort-selector {
    cursor: pointer;
  }

  .toggle-all-btn {
    background: none;
    border: none;
    color: #00a8fc;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    padding: 0;
  }

  .activity-servers-list {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .server-activity-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 14px;
    border-radius: 6px;
    background: #2b2d31;
  }

  .server-left-info {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .server-avatar-chip {
    width: 34px;
    height: 34px;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 12px;
    font-weight: 700;
    color: white;
    flex-shrink: 0;
  }

  .server-titles {
    display: flex;
    flex-direction: column;
  }

  .server-name {
    font-size: 14px;
    font-weight: 600;
    color: #f2f3f5;
  }

  .server-members-count {
    font-size: 12px;
    color: #949ba4;
  }

  .show-more-servers-btn {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 14px;
    border-radius: 6px;
    background: #2b2d31;
    border: none;
    cursor: pointer;
    width: 100%;
    text-align: left;
    margin-top: 6px;
    transition: background 0.15s ease;
  }

  .show-more-servers-btn:hover {
    background: #35373c;
  }

  .more-left {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .flag-icon {
    font-size: 20px;
  }

  .more-title {
    font-size: 14px;
    font-weight: 600;
    color: #f2f3f5;
    display: block;
  }

  .more-sub {
    font-size: 12px;
    color: #949ba4;
    display: block;
  }

  .more-chevron {
    font-size: 16px;
    color: #949ba4;
  }

  .info-help-footer {
    margin-top: 16px;
    font-size: 12px;
    color: #949ba4;
    line-height: 1.5;
  }

  .conn-feedback-banner {
    background: rgba(35, 165, 90, 0.15);
    border: 1px solid #23a55a;
    color: #23a55a;
    padding: 10px 14px;
    border-radius: 6px;
    font-size: 14px;
    margin-bottom: 16px;
  }

  .connections-platforms-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(44px, 1fr));
    gap: 10px;
    margin-top: 12px;
    margin-bottom: 20px;
  }

  .platform-badge-btn {
    width: 44px;
    height: 44px;
    border-radius: 8px;
    background: #2b2d31;
    border: 1px solid rgba(255, 255, 255, 0.06);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 20px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .platform-badge-btn:hover {
    background: #35373c;
    transform: translateY(-2px);
    border-color: rgba(255, 255, 255, 0.18);
  }

  .connected-cards-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
    margin-top: 12px;
  }

  .connected-account-card {
    background: #2b2d31;
    border-radius: 8px;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 14px;
    border: 1px solid rgba(255, 255, 255, 0.06);
  }

  .card-top-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .account-profile-summary {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .platform-account-avatar {
    width: 40px;
    height: 40px;
    border-radius: 50%;
    background: #171a21;
    display: flex;
    align-items: center;
    justify-content: center;
    color: white;
  }

  .account-names {
    display: flex;
    flex-direction: column;
  }

  .account-user-name {
    font-size: 15px;
    font-weight: 600;
    color: #f2f3f5;
  }

  .account-platform-name {
    font-size: 12px;
    color: #949ba4;
  }

  .card-close-btn {
    background: none;
    border: none;
    color: #949ba4;
    font-size: 16px;
    cursor: pointer;
    transition: color 0.15s ease;
  }

  .card-close-btn:hover {
    color: #f23f43;
  }

  .card-details-banner {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #1e1f22;
    padding: 8px 12px;
    border-radius: 6px;
  }

  .details-chips {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }

  .chip-badge {
    font-size: 12px;
    font-weight: 600;
    color: #f2f3f5;
    background: rgba(255, 255, 255, 0.08);
    padding: 3px 8px;
    border-radius: 4px;
  }

  .chip-date {
    font-size: 12px;
    color: #949ba4;
  }

  .refresh-conn-btn {
    background: rgba(255, 255, 255, 0.08);
    border: none;
    border-radius: 4px;
    color: #f2f3f5;
    font-size: 12px;
    font-weight: 500;
    padding: 4px 10px;
    cursor: pointer;
    transition: background 0.15s ease;
  }

  .refresh-conn-btn:hover {
    background: rgba(255, 255, 255, 0.15);
  }

  .card-toggle-options {
    display: flex;
    flex-direction: column;
    gap: 10px;
    border-top: 1px solid rgba(255, 255, 255, 0.04);
    padding-top: 12px;
  }

  .card-opt-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .opt-label {
    font-size: 14px;
    color: #dbdee1;
  }

  .authorized-apps-list {
    display: flex;
    flex-direction: column;
    gap: 10px;
    margin-top: 14px;
  }

  .auth-app-card {
    background: #2b2d31;
    border-radius: 8px;
    padding: 16px;
    border: 1px solid rgba(255, 255, 255, 0.06);
  }

  .app-card-top {
    display: flex;
    align-items: flex-start;
    gap: 14px;
  }

  .app-icon-wrap {
    width: 42px;
    height: 42px;
    border-radius: 8px;
    background: rgba(255, 255, 255, 0.05);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 24px;
    flex-shrink: 0;
  }

  .app-info-wrap {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .app-name {
    font-size: 15px;
    font-weight: 600;
    color: #f2f3f5;
  }

  .app-desc {
    font-size: 13px;
    color: #949ba4;
    line-height: 1.4;
  }

  .permissions-chips {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-top: 8px;
  }

  .perm-pill {
    font-size: 11px;
    background: rgba(255, 255, 255, 0.06);
    color: #dbdee1;
    padding: 3px 8px;
    border-radius: 4px;
  }

  .deauthorize-btn {
    background: rgba(242, 63, 67, 0.1);
    border: 1px solid rgba(242, 63, 67, 0.3);
    color: #f23f43;
    font-size: 12px;
    font-weight: 600;
    padding: 6px 12px;
    border-radius: 4px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .deauthorize-btn:hover {
    background: #f23f43;
    color: white;
  }

  .dev-test-mode-box {
    margin-top: 16px;
    background: #2b2d31;
    border-radius: 8px;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .dev-input-row {
    display: flex;
    gap: 10px;
  }

  .dev-success-msg {
    font-size: 13px;
    color: #23a55a;
    font-weight: 500;
    margin-top: 4px;
  }

  /* --- ESTILOS DE ÍCONES DE APLICATIVO (IN-APP ICONS) --- */
  .app-icons-settings-section {
    margin-top: 24px;
  }

  .app-icons-header {
    display: flex;
    flex-direction: column;
    gap: 4px;
    margin-bottom: 18px;
  }

  .field-subtitle {
    font-size: 14px;
    color: #949ba4;
  }

  .speed-exclusive-badge {
    align-self: flex-start;
    margin-top: 6px;
    background: rgba(16, 185, 129, 0.12);
    border: 1px solid rgba(16, 185, 129, 0.35);
    color: #10b981;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 0.08em;
    padding: 3px 10px;
    border-radius: 9999px;
  }

  .app-icons-picker-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(88px, 1fr));
    gap: 16px 14px;
    padding: 16px;
    background: #1e1f22;
    border-radius: 12px;
    border: 1px solid rgba(255, 255, 255, 0.06);
  }

  .icon-item-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8px;
  }

  .icon-label-name {
    font-size: 11px;
    font-weight: 600;
    color: #949ba4;
    text-align: center;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    max-width: 80px;
  }
</style>
