<script lang="ts">
  import '../lib/styles/design-system.css';
  import { onMount, onDestroy } from 'svelte';
  import ChannelSidebar from '../lib/components/sidebar/ChannelSidebar.svelte';
  import ChatArea from '../lib/components/chat/ChatArea.svelte';
  import MemberList from '../lib/components/chat/MemberList.svelte';
  import SettingsModal from '../lib/components/settings/SettingsModal.svelte';
  import CreateChannelModal from '../lib/components/modals/CreateChannelModal.svelte';
  import CreateServerModal from '../lib/components/modals/CreateServerModal.svelte';
  import DiscoverServersModal from '../lib/components/modals/DiscoverServersModal.svelte';
  import UserProfilePopout from '../lib/components/profile/UserProfilePopout.svelte';
  import ProfileEditorModal from '../lib/components/profile/ProfileEditorModal.svelte';
  import BadgesModal from '../lib/components/profile/BadgesModal.svelte';
  import EditChannelModal from '../lib/components/modals/EditChannelModal.svelte';
  import InviteFriendsModal from '../lib/components/modals/InviteFriendsModal.svelte';
  import VoiceRoomStage from '../lib/components/voice/VoiceRoomStage.svelte';
  import FloatingVoiceHUD from '../lib/components/voice/FloatingVoiceHUD.svelte';
  import AchievementToast from '../lib/components/achievements/AchievementToast.svelte';
  import AchievementsPanel from '../lib/components/achievements/AchievementsPanel.svelte';
  import TopHeaderBar from '../lib/components/navigation/TopHeaderBar.svelte';
  import DesktopTitleBar from '../lib/components/navigation/DesktopTitleBar.svelte';
  import FriendsView from '../lib/components/friends/FriendsView.svelte';
  import DirectMessagesView from '../lib/components/dm/DirectMessagesView.svelte';
  import CommunityForumArea from '../lib/components/community/CommunityForumArea.svelte';
  import AudioCalibrationModal from '../lib/components/modals/AudioCalibrationModal.svelte';
  import PublicProfileModal from '../lib/components/profile/PublicProfileModal.svelte';
  import ServerSettingsModal from '../lib/components/modals/ServerSettingsModal.svelte';
  import LoquiAuthView from '../lib/components/auth/LoquiAuthView.svelte';
  import { audioManager } from '../lib/services/audio-manager';
  import { appState } from '../lib/services/app-state.svelte';
  import { dmService } from '../lib/services/dm-service.svelte';
  import { initDesktopBridge, isTauriDesktop } from '../lib/services/desktop-bridge';
  import { webrtcVoiceService } from '../lib/services/webrtc-voice-service';

  let cleanupDesktopBridge: (() => void) | null = null;
  let cleanupVoiceShortcuts: (() => void) | null = null;

  function isTypingTarget(target: EventTarget | null): boolean {
    return (
      target instanceof HTMLElement &&
      (target.tagName === 'INPUT' || target.tagName === 'TEXTAREA' || target.isContentEditable)
    );
  }

  function voiceShortcut(action: 'mute' | 'deafen'): void {
    if (!appState.isAuthenticated) return;
    if (!appState.activeVoiceChannelId || !webrtcVoiceService.isConnected) return;
    if (isTypingTarget(document.activeElement)) return;
    if (action === 'mute') {
      appState.toggleMute();
    } else {
      appState.toggleDeafen();
    }
  }

  onMount(() => {
    appState.applyTheme();
    audioManager.initializeAudio();
    cleanupDesktopBridge = initDesktopBridge({
      onToggleMute: () => voiceShortcut('mute'),
      onToggleDeafen: () => voiceShortcut('deafen'),
    });
    if (!isTauriDesktop()) {
      const onKeydown = (e: KeyboardEvent) => {
        if (!e.ctrlKey || !e.shiftKey || e.altKey || e.metaKey) return;
        const key = e.key.toLowerCase();
        if (key !== 'm' && key !== 'd') return;
        if (!appState.activeVoiceChannelId || !webrtcVoiceService.isConnected) return;
        if (isTypingTarget(e.target)) return;
        e.preventDefault();
        voiceShortcut(key === 'm' ? 'mute' : 'deafen');
      };
      window.addEventListener('keydown', onKeydown);
      cleanupVoiceShortcuts = () => window.removeEventListener('keydown', onKeydown);
    }
  });

  onDestroy(() => {
    cleanupDesktopBridge?.();
    cleanupDesktopBridge = null;
    cleanupVoiceShortcuts?.();
    cleanupVoiceShortcuts = null;
    audioManager.cleanup();
  });
</script>

<div class="loqui-shell-frame">
  <DesktopTitleBar />
  <div class="loqui-shell-content">
{#if !appState.isAuthenticated}
  <LoquiAuthView />
{:else}
  <div class="loqui-app-layout">
    <a href="#main-content" class="skip-to-content">Pular para o conteúdo principal</a>
    <TopHeaderBar />

    <main id="main-content" class="loqui-main-workspace">
      {#if !(appState.activeServerId === 'home' && appState.homeTab === 'dms')}
        <ChannelSidebar />
      {/if}
      {#if appState.activeServerId === 'home' && appState.homeTab === 'friends'}
        <FriendsView />
      {:else if appState.activeServerId === 'home' && appState.homeTab === 'dms'}
        <DirectMessagesView />
      {:else if appState.activeServerId === 'home' && appState.homeTab === 'community'}
        <CommunityForumArea />
      {:else if appState.activeServerId === 'home' && appState.homeTab === 'quests'}
        <AchievementsPanel />
      {:else if appState.activeChannel?.type === 'voice'}
        <VoiceRoomStage />
      {:else}
        <ChatArea />
        {#if appState.activeServerId !== 'home'}
          <MemberList />
        {/if}
      {/if}
    </main>

    {#if dmService.inAppNotification}
      {@const notif = dmService.inAppNotification}
      <div class="dm-toast-notif" role="status" aria-live="polite" aria-atomic="true">
        <button
          type="button"
          class="dm-toast-open-btn"
          onclick={() => {
            appState.selectHome('dms');
            void dmService.selectConversation(notif.conversationId);
            dmService.dismissInAppNotification();
          }}
        >
          <img
            src={notif.senderAvatar || '/loqui-logo.svg'}
            alt={notif.senderName}
            class="dm-toast-avatar"
          />
          <div class="dm-toast-copy">
            <div class="dm-toast-sender">{notif.senderName}</div>
            <div class="dm-toast-preview">{notif.preview}</div>
          </div>
        </button>
        <button
          type="button"
          class="dm-toast-close-btn"
          aria-label="Fechar notificação"
          onclick={() => dmService.dismissInAppNotification()}
        >
          ✕
        </button>
      </div>
    {/if}

    <SettingsModal />
    <CreateChannelModal />
    <CreateServerModal />
    <DiscoverServersModal />
    <UserProfilePopout />
    <ProfileEditorModal />
    <BadgesModal />
    <EditChannelModal />
    <InviteFriendsModal />
    <AchievementToast />
    <FloatingVoiceHUD />
    <AudioCalibrationModal />
    <PublicProfileModal />
    <ServerSettingsModal />
  </div>
{/if}
  </div>
</div>

<style>
  .loqui-shell-frame {
    display: flex;
    flex-direction: column;
    width: 100%;
    height: 100vh;
    overflow: hidden;
  }

  .loqui-shell-content {
    flex: 1;
    min-height: 0;
    width: 100%;
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }

  .loqui-shell-content > :global(.loqui-app-layout) {
    height: 100%;
    min-height: 0;
  }

  .loqui-shell-content > :global(.loqui-auth-screen) {
    min-height: 100%;
    height: 100%;
    overflow-y: auto;
  }
  .loqui-main-workspace > :global(*) {
    animation: workspaceFadeIn 0.18s cubic-bezier(0.16, 1, 0.3, 1);
  }

  .dm-toast-notif {
    position: fixed;
    bottom: 20px;
    right: 20px;
    z-index: 1800;
    background: var(--loqui-bg-elevated, #16103a);
    border: 1px solid var(--loqui-border-medium, rgba(172, 145, 255, 0.28));
    border-radius: 14px;
    padding: 12px 16px;
    display: flex;
    align-items: center;
    gap: 12px;
    max-width: 340px;
    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.65);
  }

  .dm-toast-open-btn {
    display: flex;
    align-items: center;
    gap: 12px;
    min-width: 0;
    flex: 1;
    border: none;
    background: transparent;
    color: inherit;
    text-align: left;
    cursor: pointer;
    padding: 0;
  }

  .dm-toast-avatar {
    width: 38px;
    height: 38px;
    border-radius: 50%;
    object-fit: cover;
    flex-shrink: 0;
  }

  .dm-toast-copy {
    min-width: 0;
    flex: 1;
  }

  .dm-toast-sender {
    font-weight: 700;
    font-size: 0.86rem;
    color: var(--loqui-text-primary, #f1f0f7);
  }

  .dm-toast-preview {
    font-size: 0.8rem;
    color: var(--loqui-text-secondary, #c5c7e3);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .dm-toast-close-btn {
    border: none;
    background: transparent;
    color: var(--loqui-text-muted, #a5a3c2);
    cursor: pointer;
    padding: 4px 6px;
    border-radius: 6px;
  }

  .dm-toast-close-btn:hover {
    color: #ffffff;
    background: rgba(255, 255, 255, 0.08);
  }

  @keyframes workspaceFadeIn {
    from {
      opacity: 0.85;
      transform: translateY(3px);
    }
    to {
      opacity: 1;
      transform: translateY(0);
    }
  }

  /* ==========================================================================
     ORCHID SECURITY DESIGN SYSTEM TOKENS & GLOBAL PALETTE
     ========================================================================== */
  :global(:root),
  :global([data-theme='midnight']),
  :global([data-theme='emerald-onyx']),
  :global([data-theme='dark']) {
    /* Orchid Core Tokens */
    --dark-bg: #080023;
    --orchid-black: #1d1d1b;
    --lavender: #ac91ff;
    --lavender-strong: #8e6fff;
    --violet: #5e30ff;
    --violet-cta: #6833ff;
    --pink: #ff8bfb;
    --turquoise: #7dd7e0;
    --lime: #ddff6f;
    --off-white: #ededed;
    --light-grey: #9999a7;
    --soft-lavender-grey: #babcd8;
    --border--lavender-10: rgba(172, 145, 255, 0.1);
    --border--lavender-15: rgba(172, 145, 255, 0.15);
    --border--lavender-25: rgba(172, 145, 255, 0.25);
    --border--dark-stroke-color: #3a2490;

    /* Mapped Workspace Tokens */
    --bg-header: #080023;
    --bg-sidebar-servers: #080023;
    --bg-sidebar-channels: #0d0a21;
    --bg-chat: #080023;
    --bg-members: #0d0a21;
    --bg-userbar: #06001a;
    --bg-input: rgba(237, 237, 237, 0.08);
    --bg-hover: rgba(172, 145, 255, 0.08);
    --bg-active: rgba(142, 111, 255, 0.16);
    --bg-settings-sidebar: #0d0a21;
    --bg-settings-content: #080023;
    --bg-card: #0d0a21;
    --text-primary: #ededed;
    --text-secondary: #babcd8;
    --text-muted: #9999a7;
    --border-subtle: rgba(172, 145, 255, 0.16);
    --brand-emerald: #ac91ff;
    --brand-emerald-dark: #5e30ff;
    --brand-emerald-glow: rgba(172, 145, 255, 0.35);
    --brand-pro: #8e6fff;
    --brand-cyan: #7dd7e0;
    --brand-lime: #ddff6f;
  }

  :global([data-theme='ash']) {
    --bg-header: #0d0a21;
    --bg-sidebar-servers: #0d0a21;
    --bg-sidebar-channels: #130e2e;
    --bg-chat: #100b28;
    --bg-members: #130e2e;
    --bg-userbar: #09051d;
    --bg-input: rgba(237, 237, 237, 0.1);
    --bg-hover: rgba(172, 145, 255, 0.1);
    --bg-active: rgba(142, 111, 255, 0.18);
    --bg-settings-sidebar: #130e2e;
    --bg-settings-content: #100b28;
    --bg-card: #161036;
    --text-primary: #ededed;
    --text-secondary: #babcd8;
    --text-muted: #9999a7;
    --border-subtle: rgba(172, 145, 255, 0.2);
  }

  :global([data-theme='light']) {
    --bg-header: #f3eeff;
    --bg-sidebar-servers: #efe8ff;
    --bg-sidebar-channels: #f7f4ff;
    --bg-chat: #ffffff;
    --bg-members: #f7f4ff;
    --bg-userbar: #ece4ff;
    --bg-input: #f0eaff;
    --bg-hover: rgba(94, 48, 255, 0.08);
    --bg-active: rgba(94, 48, 255, 0.14);
    --bg-settings-sidebar: #f7f4ff;
    --bg-settings-content: #ffffff;
    --bg-card: #f5f0ff;
    --text-primary: #160c36;
    --text-secondary: #3f3466;
    --text-muted: #665b8c;
    --border-subtle: rgba(94, 48, 255, 0.16);
  }

  :global(*),
  :global(*::before),
  :global(*::after) {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }

  :global(body),
  :global(html) {
    width: 100%;
    height: 100dvh;
    overflow: hidden;
    font-family: var(--loqui-font-sans, 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif);
    background-color: var(--bg-chat, #080023);
    color: var(--text-primary, #ededed);
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
    letter-spacing: -0.01em;
  }

  :global(::selection) {
    background-color: rgba(142, 111, 255, 0.35);
    color: var(--text-primary, #ededed);
  }

  .loqui-app-layout {
    display: flex;
    flex-direction: column;
    width: 100%;
    height: 100dvh;
    overflow: hidden;
    background-color: var(--bg-chat, #080023);
  }

  .loqui-main-workspace {
    display: flex;
    flex: 1;
    min-height: 0;
    width: 100%;
    overflow: hidden;
  }
</style>
