<script lang="ts">
  import { appState } from '../../services/app-state.svelte';

  const members = $derived(appState.activeServer?.members || []);
</script>

<aside class="member-list" aria-label="Membros do Servidor">
  <span class="member-category">Membros — {members.length}</span>
  <div class="member-scroll">
    {#each members as member (member.id)}
      <div class="member-row">
        <div class="avatar-wrapper">
          <img src={member.avatarUrl} alt={member.displayName} class="member-avatar" />
          <span
            class="status-indicator"
            class:online={member.status === 'online'}
            class:idle={member.status === 'idle'}
          ></span>
        </div>
        <div class="member-info">
          <span class="member-name">{member.displayName}</span>
          <span class="member-sub">
            {#if member.isSpeaking}
              <span class="speaking-tag">falando...</span>
            {:else if member.id === appState.currentUser.id}
              <span class="you-tag">você</span>
            {/if}
          </span>
        </div>
      </div>
    {/each}
  </div>
</aside>

<style>
  .member-list {
    width: 220px;
    height: 100%;
    background-color: var(--bg-members, #1a1c23);
    display: flex;
    flex-direction: column;
    padding: 16px 10px;
    flex-shrink: 0;
    user-select: none;
    border-left: 1px solid var(--border-subtle, #23272f);
    transition:
      background-color 0.2s ease,
      border-color 0.2s ease;
  }

  .member-category {
    font-size: 11px;
    font-weight: 700;
    color: #9ca3af;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    padding: 0 6px 8px 6px;
  }

  .member-scroll {
    display: flex;
    flex-direction: column;
    gap: 4px;
    overflow-y: auto;
  }

  .member-row {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 6px;
    border-radius: 6px;
    cursor: pointer;
    transition: background-color 0.15s;
  }

  .member-row:hover {
    background-color: #262934;
  }

  .avatar-wrapper {
    position: relative;
    width: 32px;
    height: 32px;
  }

  .member-avatar {
    width: 100%;
    height: 100%;
    border-radius: 50%;
    background-color: #2b2e38;
  }

  .status-indicator {
    position: absolute;
    bottom: -1px;
    right: -1px;
    width: 9px;
    height: 9px;
    border-radius: 50%;
    border: 2px solid #1a1c23;
    background-color: #6b7280;
  }

  .status-indicator.online {
    background-color: #10b981;
  }

  .status-indicator.idle {
    background-color: #f59e0b;
  }

  .member-info {
    display: flex;
    flex-direction: column;
    min-width: 0;
  }

  .member-name {
    font-size: 13px;
    font-weight: 500;
    color: #e5e7eb;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .speaking-tag {
    font-size: 10px;
    color: #10b981;
    font-weight: 600;
  }

  .you-tag {
    font-size: 10px;
    color: #9ca3af;
  }
</style>
