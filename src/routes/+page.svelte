<script lang="ts">
  import { onMount, onDestroy } from 'svelte';
  import ChannelSidebar from '$lib/components/sidebar/ChannelSidebar.svelte';
  import ChatArea from '$lib/components/chat/ChatArea.svelte';
  import MemberList from '$lib/components/chat/MemberList.svelte';
  import SettingsModal from '$lib/components/settings/SettingsModal.svelte';
  import CreateChannelModal from '$lib/components/modals/CreateChannelModal.svelte';
  import CreateServerModal from '$lib/components/modals/CreateServerModal.svelte';
  import SubscriptionView from '$lib/components/subscriptions/SubscriptionView.svelte';
  import QuestsView from '$lib/components/quests/QuestsView.svelte';
  import ShopView from '$lib/components/shop/ShopView.svelte';
  import UserProfilePopout from '$lib/components/profile/UserProfilePopout.svelte';
  import ProfileEditorModal from '$lib/components/profile/ProfileEditorModal.svelte';
  import BadgesModal from '$lib/components/profile/BadgesModal.svelte';
  import AppIconsDrawer from '$lib/components/subscriptions/AppIconsDrawer.svelte';
  import EditChannelModal from '$lib/components/modals/EditChannelModal.svelte';
  import InviteFriendsModal from '$lib/components/modals/InviteFriendsModal.svelte';
  import VoiceRoomStage from '$lib/components/voice/VoiceRoomStage.svelte';
  import FloatingVoiceHUD from '$lib/components/voice/FloatingVoiceHUD.svelte';
  import AchievementToast from '$lib/components/achievements/AchievementToast.svelte';
  import TopHeaderBar from '$lib/components/navigation/TopHeaderBar.svelte';
  import FriendsView from '$lib/components/friends/FriendsView.svelte';
  import AudioCalibrationModal from '$lib/components/modals/AudioCalibrationModal.svelte';
  import LoquiAuthView from '$lib/components/auth/LoquiAuthView.svelte';
  import AdminPanelModal from '$lib/components/admin/AdminPanelModal.svelte';
  import { audioManager } from '$lib/services/audio-manager';
  import { appState } from '$lib/services/app-state.svelte';

  onMount(() => {
    appState.applyTheme();
    audioManager.initializeAudio();
  });

  onDestroy(() => {
    audioManager.cleanup();
  });
</script>

{#if !appState.isAuthenticated}
  <LoquiAuthView />
{:else}
  <div class="loqui-app-layout">
    <!-- Barra Superior Unificada Gaming HUD (Imagem 2) -->
    <TopHeaderBar />

    <!-- Espaço Principal de Trabalho (Abaixo da Top Bar) -->
    <div class="loqui-main-workspace">
      {#if appState.activeServerId !== 'home' || appState.homeTab === 'dms'}
        <ChannelSidebar />
      {/if}
      {#if appState.activeServerId === 'home' && appState.homeTab === 'friends'}
        <FriendsView />
      {:else if appState.activeServerId === 'home' && appState.homeTab === 'speed'}
        <SubscriptionView />
      {:else if appState.activeServerId === 'home' && appState.homeTab === 'quests'}
        <QuestsView />
      {:else if appState.activeServerId === 'home' && appState.homeTab === 'shop'}
        <ShopView />
      {:else if appState.activeChannel?.type === 'voice'}
        <VoiceRoomStage />
      {:else}
        <ChatArea />
        <MemberList />
      {/if}
    </div>

    <SettingsModal />
    <CreateChannelModal />
    <CreateServerModal />
    <UserProfilePopout />
    <ProfileEditorModal />
    <BadgesModal />
    <AppIconsDrawer />
    <EditChannelModal />
    <InviteFriendsModal />
    <AchievementToast />
    <FloatingVoiceHUD />
    <AudioCalibrationModal />
    <AdminPanelModal />
  </div>
{/if}

<style>
  .loqui-main-workspace > :global(*) {
    animation: workspaceFadeIn 0.18s cubic-bezier(0.16, 1, 0.3, 1);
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
  :global(:root),
  :global([data-theme='midnight']),
  :global([data-theme='emerald-onyx']) {
    --bg-sidebar-servers: #07080b;
    --bg-sidebar-channels: #0c0e13;
    --bg-chat: #11141a;
    --bg-members: #0c0e13;
    --bg-userbar: #080a0e;
    --bg-input: #151821;
    --bg-settings-sidebar: #0c0e13;
    --bg-settings-content: #11141a;
    --bg-card: #151821;
    --text-primary: #f9fafb;
    --text-muted: #8e95a5;
    --border-subtle: rgba(255, 255, 255, 0.07);
    --brand-emerald: #00f59b;
    --brand-emerald-dark: #059669;
    --brand-emerald-glow: rgba(0, 245, 155, 0.35);
    --brand-pro: #8b5cf6;
    --brand-cyan: #06b6d4;
  }

  :global(body) {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    color: var(--text-primary);
    background-color: var(--bg-sidebar-servers);
    -webkit-font-smoothing: antialiased;
    letter-spacing: -0.01em;
  }

  :global(.loqui-app-layout) {
    display: flex;
    flex-direction: column;
    width: 100vw;
    height: 100vh;
    overflow: hidden;
    background: #07080b;
  }

  .loqui-main-workspace {
    display: flex;
    flex: 1;
    min-height: 0;
    width: 100%;
    overflow: hidden;
  }

  :global([data-theme='dark']) {
    --bg-sidebar-servers: #1e1f22;
    --bg-sidebar-channels: #2b2d31;
    --bg-chat: #313338;
    --bg-members: #2b2d31;
    --bg-userbar: #232428;
    --bg-input: #383a40;
    --bg-settings-sidebar: #2b2d31;
    --bg-settings-content: #313338;
    --bg-card: #2b2d31;
    --text-primary: #f2f3f5;
    --text-muted: #949ba4;
    --border-subtle: #1f2023;
  }

  :global([data-theme='ash']) {
    --bg-sidebar-servers: #1e2024;
    --bg-sidebar-channels: #292b2f;
    --bg-chat: #2f3136;
    --bg-members: #292b2f;
    --bg-userbar: #232529;
    --bg-input: #40444b;
    --bg-settings-sidebar: #292b2f;
    --bg-settings-content: #2f3136;
    --bg-card: #292b2f;
    --text-primary: #dcddde;
    --text-muted: #8e9297;
    --border-subtle: #202225;
  }

  :global([data-theme='light']) {
    --bg-sidebar-servers: #e3e5e8;
    --bg-sidebar-channels: #f2f3f5;
    --bg-chat: #ffffff;
    --bg-members: #f2f3f5;
    --bg-userbar: #ebedef;
    --bg-input: #ebedef;
    --bg-settings-sidebar: #f2f3f5;
    --bg-settings-content: #ffffff;
    --bg-card: #f2f3f5;
    --text-primary: #060607;
    --text-muted: #4e5058;
    --border-subtle: #e0e2e5;
  }

  :global([data-theme='vice-city']) {
    --bg-sidebar-servers: #0f071a;
    --bg-sidebar-channels: #170d29;
    --bg-chat: #1f0f37;
    --bg-members: #170d29;
    --bg-userbar: #0f071a;
    --bg-input: #29124a;
    --bg-settings-sidebar: #170d29;
    --bg-settings-content: #1f0f37;
    --bg-card: #29124a;
    --text-primary: #fdf2f8;
    --text-muted: #f472b6;
    --border-subtle: #4a154b;
  }

  :global([data-theme='system']) {
    @media (prefers-color-scheme: light) {
      --bg-sidebar-servers: #e3e5e8;
      --bg-sidebar-channels: #f2f3f5;
      --bg-chat: #ffffff;
      --bg-members: #f2f3f5;
      --bg-userbar: #ebedef;
      --bg-input: #ebedef;
      --bg-settings-sidebar: #f2f3f5;
      --bg-settings-content: #ffffff;
      --bg-card: #f2f3f5;
      --text-primary: #060607;
      --text-muted: #4e5058;
      --border-subtle: #e0e2e5;
    }
    @media (prefers-color-scheme: dark) {
      --bg-sidebar-servers: #000000;
      --bg-sidebar-channels: #0a0b0e;
      --bg-chat: #101115;
      --bg-members: #0a0b0e;
      --bg-userbar: #050608;
      --bg-input: #181920;
      --bg-settings-sidebar: #0a0b0e;
      --bg-settings-content: #101115;
      --bg-card: #181920;
      --text-primary: #f3f4f6;
      --text-muted: #8e9297;
      --border-subtle: #1a1c22;
    }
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
    width: 100vw;
    height: 100vh;
    overflow: hidden;
    font-family:
      -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
    background-color: #121316;
    color: #e5e7eb;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
  }

  .loqui-app-layout {
    display: flex;
    width: 100vw;
    height: 100vh;
    overflow: hidden;
    background-color: #121316;
  }
</style>
