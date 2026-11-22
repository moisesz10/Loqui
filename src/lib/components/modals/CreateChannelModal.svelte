<script lang="ts">
  import { appState } from '../../services/app-state.svelte';

  let channelName = $state('');
  let channelTopic = $state('');
  let selectedType = $state<'text' | 'voice'>('text');

  $effect(() => {
    if (appState.isCreateChannelOpen) {
      selectedType = appState.createChannelType;
      channelName = '';
      channelTopic = '';
    }
  });

  function handleSubmit(event: Event) {
    event.preventDefault();
    if (!channelName.trim()) return;
    appState.createChannel(channelName, selectedType, channelTopic);
  }
</script>

{#if appState.isCreateChannelOpen}
  <div
    class="modal-backdrop"
    onclick={() => appState.closeCreateChannel()}
    onkeydown={(e) => e.key === 'Escape' && appState.closeCreateChannel()}
    role="button"
    tabindex="0"
    aria-label="Fechar modal de criar canal"
  >
    <div
      class="modal-card"
      onclick={(e) => e.stopPropagation()}
      onkeydown={(e) => e.stopPropagation()}
      role="dialog"
      aria-modal="true"
      aria-labelledby="create-channel-title"
      tabindex="-1"
    >
      <header class="modal-header">
        <h2 id="create-channel-title">Criar Novo Canal</h2>
        <button class="close-btn" onclick={() => appState.closeCreateChannel()} aria-label="Fechar">
          ✕
        </button>
      </header>

      <form onsubmit={handleSubmit}>
        <div class="modal-body">
          <!-- Tipo do canal -->
          <div class="field-group">
            <span class="field-label">Tipo de Canal</span>
            <div class="channel-types">
              <button
                type="button"
                class="type-option"
                class:selected={selectedType === 'text'}
                onclick={() => (selectedType = 'text')}
              >
                <span class="type-icon">#</span>
                <div class="type-info">
                  <span class="type-name">Texto</span>
                  <span class="type-desc">Poste imagens, textos, links e memes</span>
                </div>
              </button>

              <button
                type="button"
                class="type-option"
                class:selected={selectedType === 'voice'}
                onclick={() => (selectedType = 'voice')}
              >
                <span class="type-icon">🔊</span>
                <div class="type-info">
                  <span class="type-name">Voz</span>
                  <span class="type-desc">Converse com baixa latência e push-to-talk</span>
                </div>
              </button>
            </div>
          </div>

          <!-- Nome do canal -->
          <div class="field-group">
            <label for="new-channel-name" class="field-label">Nome do Canal</label>
            <div class="input-prefix-box">
              <span class="prefix">{selectedType === 'text' ? '#' : '🔊'}</span>
              <input
                id="new-channel-name"
                type="text"
                placeholder={selectedType === 'text' ? 'ex: bate-papo' : 'ex: Sala Competitiva'}
                bind:value={channelName}
                required
              />
            </div>
          </div>

          <!-- Tópico opcional -->
          {#if selectedType === 'text'}
            <div class="field-group">
              <label for="new-channel-topic" class="field-label">Tópico (Opcional)</label>
              <input
                id="new-channel-topic"
                type="text"
                placeholder="Qual o objetivo desse canal?"
                bind:value={channelTopic}
                class="text-input"
              />
            </div>
          {/if}
        </div>

        <footer class="modal-footer">
          <button type="button" class="cancel-btn" onclick={() => appState.closeCreateChannel()}>
            Cancelar
          </button>
          <button type="submit" class="submit-btn" disabled={!channelName.trim()}>
            Criar Canal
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
    width: 460px;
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
    gap: 18px;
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

  .channel-types {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .type-option {
    display: flex;
    align-items: center;
    gap: 12px;
    background-color: #22252e;
    border: 2px solid #2b303c;
    border-radius: 8px;
    padding: 10px 14px;
    cursor: pointer;
    text-align: left;
    transition: all 0.15s;
  }

  .type-option:hover {
    border-color: #3b4252;
  }

  .type-option.selected {
    border-color: #8E6FFF;
    background-color: rgba(172, 145, 255, 0.08);
  }

  .type-icon {
    font-size: 20px;
    color: #9ca3af;
    width: 24px;
    text-align: center;
  }

  .type-option.selected .type-icon {
    color: #8E6FFF;
  }

  .type-info {
    display: flex;
    flex-direction: column;
  }

  .type-name {
    font-size: 14px;
    font-weight: 600;
    color: #f9fafb;
  }

  .type-desc {
    font-size: 11px;
    color: #9ca3af;
  }

  .input-prefix-box {
    display: flex;
    align-items: center;
    background-color: #22252e;
    border: 1px solid #2f3442;
    border-radius: 8px;
    padding: 0 12px;
  }

  .input-prefix-box:focus-within {
    border-color: #8E6FFF;
  }

  .prefix {
    font-size: 16px;
    color: #9ca3af;
    margin-right: 8px;
  }

  .input-prefix-box input,
  .text-input {
    width: 100%;
    background: transparent;
    border: none;
    color: #f3f4f6;
    font-size: 14px;
    padding: 10px 0;
    outline: none;
  }

  .text-input {
    background-color: #22252e;
    border: 1px solid #2f3442;
    border-radius: 8px;
    padding: 10px 12px;
  }

  .text-input:focus {
    border-color: #8E6FFF;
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
    background-color: #8E6FFF;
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
    background-color: #5e30ff;
  }

  .submit-btn:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }
</style>
