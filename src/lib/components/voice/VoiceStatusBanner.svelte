<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
</script>

{#if appState.activeVoiceChannel}
  <div class="voice-status-banner">
    <div class="status-left">
      <div class="signal-icon" title="Conexão RTC Excelente">
        <svg
          width="16"
          height="16"
          viewBox="0 0 24 24"
          fill="none"
          stroke="#8E6FFF"
          stroke-width="2.5"
        >
          <path d="M2 20h.01" />
          <path d="M7 20v-4" />
          <path d="M12 20v-8" />
          <path d="M17 20V4" />
        </svg>
      </div>
      <div class="channel-details">
        <span class="status-title">Voz Conectada</span>
        <span class="channel-name">{appState.activeVoiceChannel.name} / {appState.pingMs}ms</span>
      </div>
    </div>

    <button
      class="disconnect-btn"
      onclick={() => appState.leaveVoiceChannel()}
      title="Desconectar do canal de voz"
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
          d="M10.68 13.31a16 16 0 0 0 3.41 2.6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7 2 2 0 0 1 1.72 2v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.42 19.42 0 0 1-3.33-2.67m-2.67-3.34a19.79 19.79 0 0 1-3.07-8.63A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91"
        />
        <line x1="2" y1="2" x2="22" y2="22" />
      </svg>
    </button>
  </div>
{/if}

<style>
  .voice-status-banner {
    background-color: var(--bg-card, #0d0a21);
    border-top: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.16));
    padding: 8px 12px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 12px;
  }

  .status-left {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .channel-details {
    display: flex;
    flex-direction: column;
  }

  .status-title {
    color: #6833ff;
    font-weight: 700;
    line-height: 1.2;
  }

  .channel-name {
    color: var(--text-muted, #9ca3af);
    font-size: 11px;
    line-height: 1.2;
  }

  .disconnect-btn {
    background: transparent;
    border: none;
    color: #ef4444;
    padding: 6px;
    cursor: pointer;
    border-radius: 6px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: background-color 0.15s;
  }

  .disconnect-btn:hover {
    background-color: rgba(239, 68, 68, 0.15);
  }
</style>
