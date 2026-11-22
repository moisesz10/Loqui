<script lang="ts">
  import { appState } from '../../services/app-state.svelte';

  const humanMembers = $derived(appState.activeServer?.members || []);
</script>

<aside class="member-list" aria-label="Membros do Servidor">
  <span class="member-category">Membros — {humanMembers.length}</span>
  <div class="member-scroll">
    {#each humanMembers as member (member.id)}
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
          <div class="name-line">
            <span class="member-name">{member.displayName}</span>
          </div>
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
    width: 230px;
    height: 100%;
    background-color: var(--bg-members, #0d0a21);
    display: flex;
    flex-direction: column;
    padding: 16px 10px;
    flex-shrink: 0;
    user-select: none;
    border-left: 1px solid var(--border-subtle, rgba(172, 145, 255, 0.16));
  }

  .member-category {
    font-size: 11px;
    font-weight: 800;
    color: var(--text-muted, #9999a7);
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
    border-radius: 8px;
    cursor: pointer;
    transition: background-color 0.15s;
  }

  .member-row:hover {
    background-color: var(--bg-hover, rgba(172, 145, 255, 0.08));
  }

  .avatar-wrapper {
    position: relative;
    width: 32px;
    height: 32px;
    flex-shrink: 0;
  }

  .member-avatar {
    width: 100%;
    height: 100%;
    border-radius: 50%;
    background-color: #130d33;
  }

  .status-indicator {
    position: absolute;
    bottom: -1px;
    right: -1px;
    width: 9px;
    height: 9px;
    border-radius: 50%;
    border: 2px solid var(--bg-members, #0d0a21);
    background-color: #6b7280;
  }

  .status-indicator.online {
    background-color: #22c55e;
  }

  .status-indicator.idle {
    background-color: #f59e0b;
  }

  .member-info {
    display: flex;
    flex-direction: column;
    min-width: 0;
    flex: 1;
  }

  .name-line {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .member-name {
    font-size: 13px;
    font-weight: 600;
    color: var(--text-primary, #ededed);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .speaking-tag {
    font-size: 10px;
    color: #6833ff;
    font-weight: 600;
  }

  .you-tag {
    font-size: 10px;
    color: var(--text-muted, #9999a7);
  }
</style>
