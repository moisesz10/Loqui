<script lang="ts">
  import { onMount, onDestroy } from 'svelte';
  import ServerSidebar from '$lib/components/sidebar/ServerSidebar.svelte';
  import ChannelSidebar from '$lib/components/sidebar/ChannelSidebar.svelte';
  import ChatArea from '$lib/components/chat/ChatArea.svelte';
  import MemberList from '$lib/components/chat/MemberList.svelte';
  import SettingsModal from '$lib/components/settings/SettingsModal.svelte';
  import CreateChannelModal from '$lib/components/modals/CreateChannelModal.svelte';
  import CreateServerModal from '$lib/components/modals/CreateServerModal.svelte';
  import { audioManager } from '$lib/services/audio-manager';

  onMount(() => {
    audioManager.initializeAudio();
  });

  onDestroy(() => {
    audioManager.cleanup();
  });
</script>

<div class="loqui-app-layout">
  <ServerSidebar />
  <ChannelSidebar />
  <ChatArea />
  <MemberList />
  <SettingsModal />
  <CreateChannelModal />
  <CreateServerModal />
</div>

<style>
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
