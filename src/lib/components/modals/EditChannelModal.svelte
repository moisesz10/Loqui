<script lang="ts">
  import { untrack } from 'svelte';
  import { appState } from '../../services/app-state.svelte';

  let channel = $derived(appState.editingChannel);

  let nameInput = $state('');
  let topicInput = $state('');
  let slowmode = $state('Off');
  let showDeleteConfirm = $state(false);
  let errorMsg = $state('');
  let isBusy = $state(false);
  let lastEditedChannelId: string | null = null;

  $effect(() => {
    const currentId = appState.isEditChannelOpen && channel ? channel.id : null;
    if (currentId && currentId !== lastEditedChannelId) {
      untrack(() => {
        if (!channel) return;
        nameInput = channel.name || '';
        topicInput = channel.topic || '';
        slowmode = channel.slowmode || 'Off';
        showDeleteConfirm = false;
      });
    }
    lastEditedChannelId = currentId;
  });

  async function handleSave(e: Event) {
    e.preventDefault();
    if (!channel || isBusy) return;
    isBusy = true;
    errorMsg = '';
    try {
      await appState.updateChannel(channel.id, {
        name: nameInput.trim() || channel.name,
        topic: topicInput.trim(),
        slowmode,
      });
      appState.closeEditChannel();
    } catch (err) {
      errorMsg = err instanceof Error ? err.message : 'Não foi possível salvar as alterações do canal.';
    } finally {
      isBusy = false;
    }
  }

  async function handleDelete() {
    if (!channel || isBusy) return;
    isBusy = true;
    errorMsg = '';
    try {
      await appState.deleteChannel(channel.id);
    } catch (err) {
      errorMsg = err instanceof Error ? err.message : 'Não foi possível excluir o canal.';
      showDeleteConfirm = false;
    } finally {
      isBusy = false;
    }
  }
</script>

<svelte:window onkeydown={(e) => e.key === 'Escape' && appState.closeEditChannel()} />

{#if appState.isEditChannelOpen && channel}
  <div class="modal-backdrop" onclick={() => appState.closeEditChannel()} role="presentation">
    <!-- svelte-ignore a11y_click_events_have_key_events -->
    <div
      class="clean-modal-shell border_component"
      onclick={(e) => e.stopPropagation()}
      role="dialog"
      tabindex="-1"
      aria-modal="true"
      aria-label="Editar Canal"
    >
      <header class="pane-header">
        <div>
          <h2 class="pane-title">
            Editar {channel.type === 'voice' ? 'Sala de Voz' : 'Canal de Texto'}
          </h2>
          <p class="pane-subtitle">
            Configure o nome e o tópico de {channel.type === 'voice' ? '🔊' : '#'}{channel.name}.
          </p>
        </div>
        <button
          type="button"
          class="close-btn"
          onclick={() => appState.closeEditChannel()}
          aria-label="Fechar"
        >
          ✕
        </button>
      </header>

      <form class="clean-form" onsubmit={handleSave} autocomplete="off">
        {#if errorMsg}
          <p role="alert" style="margin:0;padding:8px 12px;border-radius:8px;background:rgba(255,107,114,0.14);border:1px solid rgba(255,107,114,0.36);color:#fecaca;font-size:0.82rem;">
            {errorMsg}
          </p>
        {/if}
        <div class="field-group">
          <label class="field-label" for="edit-chan-name">NOME DO CANAL</label>
          <div class="input-box">
            <span class="input-prefix">{channel.type === 'voice' ? '🔊' : '#'}</span>
            <input
              id="edit-chan-name"
              type="text"
              class="clean-input"
              bind:value={nameInput}
              required
            />
          </div>
        </div>

        {#if channel.type === 'text'}
          <div class="field-group">
            <label class="field-label" for="edit-chan-topic">TÓPICO DO CANAL</label>
            <div class="input-box textarea-box">
              <textarea id="edit-chan-topic" class="clean-textarea" rows="3" bind:value={topicInput}
              ></textarea>
            </div>
          </div>

          <div class="field-group">
            <label class="field-label" for="edit-chan-slowmode">MODO LENTO</label>
            <div class="input-box">
              <select id="edit-chan-slowmode" class="clean-select" bind:value={slowmode}>
                <option value="Off">Desativado</option>
                <option value="5s">5 segundos</option>
                <option value="10s">10 segundos</option>
                <option value="30s">30 segundos</option>
                <option value="1m">1 minuto</option>
              </select>
            </div>
          </div>
        {/if}

        <div class="footer-actions">
          {#if showDeleteConfirm}
            <div class="delete-confirm-inline">
              <span>Confirmar exclusão?</span>
              <button type="button" class="btn-danger" onclick={handleDelete}>Sim, Excluir</button>
              <button type="button" class="btn-ghost" onclick={() => (showDeleteConfirm = false)}>
                Não
              </button>
            </div>
          {:else}
            <button
              type="button"
              class="btn-danger-outline"
              onclick={() => (showDeleteConfirm = true)}
            >
              Excluir Canal
            </button>
          {/if}

          <div class="right-btns">
            <button type="button" class="btn-ghost" onclick={() => appState.closeEditChannel()}>
              Cancelar
            </button>
            <button type="submit" class="btn-primary-orchid"> Salvar Alterações </button>
          </div>
        </div>
      </form>
    </div>
  </div>
{/if}

<style>
  .modal-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(5, 0, 18, 0.78);
    backdrop-filter: blur(10px);
    z-index: 1500;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 24px;
  }

  .border_component {
    position: relative;
  }

  .border_component::before {
    content: '';
    position: absolute;
    inset: 0;
    border-radius: inherit;
    padding: 1px;
    background: linear-gradient(
      180deg,
      rgba(172, 145, 255, 0.32) 0%,
      rgba(172, 145, 255, 0.08) 100%
    );
    -webkit-mask:
      linear-gradient(#fff 0 0) content-box,
      linear-gradient(#fff 0 0);
    mask:
      linear-gradient(#fff 0 0) content-box,
      linear-gradient(#fff 0 0);
    -webkit-mask-composite: xor;
    mask-composite: exclude;
    pointer-events: none;
  }

  .clean-modal-shell {
    width: 100%;
    max-width: 520px;
    background: #0d0a21;
    border-radius: 20px;
    padding: 30px 32px;
    box-shadow:
      0 32px 80px rgba(0, 0, 0, 0.8),
      0 0 60px rgba(94, 48, 255, 0.14);
    display: flex;
    flex-direction: column;
    gap: 22px;
  }

  .pane-header {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 16px;
  }

  .pane-title {
    font-size: 1.35rem;
    font-weight: 600;
    color: #ededed;
    letter-spacing: -0.025em;
    margin: 0 0 4px;
  }

  .pane-subtitle {
    font-size: 0.85rem;
    color: #9999a7;
    margin: 0;
  }

  .close-btn {
    width: 32px;
    height: 32px;
    border-radius: 8px;
    border: 1px solid rgba(172, 145, 255, 0.18);
    background: rgba(237, 237, 237, 0.04);
    color: #babcd8;
    font-size: 0.9rem;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .close-btn:hover {
    background: rgba(172, 145, 255, 0.14);
    color: #ededed;
  }

  .clean-form {
    display: flex;
    flex-direction: column;
    gap: 18px;
  }

  .field-group {
    display: flex;
    flex-direction: column;
    gap: 7px;
  }

  .field-label {
    font-family: 'Inconsolata', monospace;
    font-size: 0.74rem;
    font-weight: 700;
    color: #babcd8;
    letter-spacing: 0.06em;
  }

  .input-box {
    display: flex;
    align-items: center;
    background: rgba(237, 237, 237, 0.06);
    border: 1px solid rgba(172, 145, 255, 0.18);
    border-radius: 10px;
    padding: 0 14px;
    height: 44px;
    gap: 8px;
  }

  .input-box:focus-within {
    border-color: #ac91ff;
    box-shadow: 0 0 0 3px rgba(142, 111, 255, 0.18);
  }

  .input-prefix {
    color: #8e6fff;
    font-weight: 700;
  }

  .clean-input,
  .clean-select {
    width: 100%;
    background: transparent;
    border: none;
    outline: none;
    color: #ededed;
    font-size: 0.9rem;
    font-family: inherit;
  }

  .clean-select option {
    background: #0d0a21;
    color: #ededed;
  }

  .textarea-box {
    height: auto;
    padding: 10px 14px;
  }

  .clean-textarea {
    width: 100%;
    background: transparent;
    border: none;
    outline: none;
    color: #ededed;
    font-size: 0.88rem;
    font-family: inherit;
    line-height: 1.45;
    resize: none;
  }

  .footer-actions {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding-top: 16px;
    border-top: 1px solid rgba(172, 145, 255, 0.12);
  }

  .right-btns,
  .delete-confirm-inline {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .delete-confirm-inline span {
    font-size: 0.8rem;
    color: #f87171;
    font-weight: 600;
  }

  .btn-danger-outline {
    height: 40px;
    padding: 0 16px;
    border-radius: 999px;
    background: rgba(239, 68, 68, 0.08);
    border: 1px solid rgba(239, 68, 68, 0.3);
    color: #f87171;
    font-size: 0.82rem;
    font-weight: 600;
    cursor: pointer;
  }

  .btn-danger {
    height: 36px;
    padding: 0 14px;
    border-radius: 999px;
    background: #ef4444;
    border: none;
    color: #ffffff;
    font-size: 0.8rem;
    font-weight: 700;
    cursor: pointer;
  }

  .btn-ghost {
    height: 40px;
    padding: 0 18px;
    border-radius: 999px;
    background: transparent;
    border: 1px solid rgba(172, 145, 255, 0.22);
    color: #babcd8;
    font-size: 0.84rem;
    font-weight: 600;
    cursor: pointer;
  }

  .btn-primary-orchid {
    height: 40px;
    padding: 0 22px;
    border-radius: 999px;
    border: 1px solid rgba(172, 145, 255, 0.45);
    background-image: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #ededed;
    font-size: 0.86rem;
    font-weight: 600;
    cursor: pointer;
    box-shadow: 0 8px 24px rgba(94, 48, 255, 0.35);
  }
</style>
