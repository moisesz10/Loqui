<script lang="ts">
  import { appState } from '../../services/app-state.svelte';

  let serverName = $state('');

  $effect(() => {
    if (appState.isCreateServerOpen) {
      serverName = '';
    }
  });

  function handleSubmit(event: Event) {
    event.preventDefault();
    if (!serverName.trim()) return;
    appState.createServer(serverName);
  }
</script>

{#if appState.isCreateServerOpen}
  <div
    class="modal-backdrop"
    onclick={() => appState.closeCreateServer()}
    onkeydown={(e) => e.key === 'Escape' && appState.closeCreateServer()}
    role="button"
    tabindex="0"
    aria-label="Fechar modal de criar servidor"
  >
    <div
      class="modal-card"
      onclick={(e) => e.stopPropagation()}
      onkeydown={(e) => e.stopPropagation()}
      role="dialog"
      aria-modal="true"
      aria-labelledby="create-server-title"
      tabindex="-1"
    >
      <header class="modal-header">
        <h2 id="create-server-title">Criar Seu Servidor</h2>
        <button class="close-btn" onclick={() => appState.closeCreateServer()} aria-label="Fechar">
          ✕
        </button>
      </header>

      <form onsubmit={handleSubmit}>
        <div class="modal-body">
          <p class="modal-desc">
            Seu servidor é onde você e seus amigos se reúnem para jogar com canais de voz de alta
            fidelidade e baixíssimo consumo.
          </p>

          <div class="field-group">
            <label for="new-server-name" class="field-label">Nome do Servidor</label>
            <input
              id="new-server-name"
              type="text"
              placeholder="ex: Meu Squad de CS / LoL"
              bind:value={serverName}
              class="text-input"
              required
            />
          </div>
        </div>

        <footer class="modal-footer">
          <button type="button" class="cancel-btn" onclick={() => appState.closeCreateServer()}>
            Voltar
          </button>
          <button type="submit" class="submit-btn" disabled={!serverName.trim()}>
            Criar Servidor
          </button>
        </footer>
      </form>
    </div>
  </div>
{/if}

<style>
  .modal-backdrop {
    position: fixed;
    inset: 0;
    background-color: rgba(0, 0, 0, 0.75);
    backdrop-filter: blur(4px);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 1000;
  }

  .modal-card {
    width: 440px;
    background-color: #1a1c23;
    border: 1px solid #2e3340;
    border-radius: 12px;
    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.5);
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }

  .modal-header {
    padding: 16px 20px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1px solid #282d38;
  }

  .modal-header h2 {
    font-size: 16px;
    font-weight: 700;
    color: #f3f4f6;
    margin: 0;
  }

  .close-btn {
    background: transparent;
    border: none;
    color: #9ca3af;
    font-size: 18px;
    cursor: pointer;
    padding: 4px;
    border-radius: 4px;
  }

  .close-btn:hover {
    color: #ffffff;
    background-color: #2b303c;
  }

  .modal-body {
    padding: 20px;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .modal-desc {
    font-size: 13px;
    color: #9ca3af;
    line-height: 1.4;
    margin: 0;
  }

  .field-group {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .field-label {
    font-size: 12px;
    font-weight: 700;
    color: #9ca3af;
    text-transform: uppercase;
    letter-spacing: 0.05em;
  }

  .text-input {
    width: 100%;
    background-color: #22252e;
    border: 1px solid #2f3442;
    border-radius: 8px;
    padding: 10px 12px;
    color: #f3f4f6;
    font-size: 14px;
    outline: none;
    box-sizing: border-box;
  }

  .text-input:focus {
    border-color: #10b981;
  }

  .modal-footer {
    padding: 12px 20px;
    background-color: #16181e;
    border-top: 1px solid #282d38;
    display: flex;
    justify-content: flex-end;
    gap: 10px;
  }

  .cancel-btn {
    background: transparent;
    border: none;
    color: #d1d5db;
    font-size: 13px;
    font-weight: 500;
    padding: 8px 14px;
    cursor: pointer;
    border-radius: 6px;
  }

  .cancel-btn:hover {
    text-decoration: underline;
  }

  .submit-btn {
    background-color: #10b981;
    color: #ffffff;
    border: none;
    font-size: 13px;
    font-weight: 600;
    padding: 8px 18px;
    border-radius: 6px;
    cursor: pointer;
    transition: background-color 0.15s;
  }

  .submit-btn:hover:not(:disabled) {
    background-color: #059669;
  }

  .submit-btn:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }
</style>
