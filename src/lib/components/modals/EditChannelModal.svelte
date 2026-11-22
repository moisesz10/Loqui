<script lang="ts">
  import { appState } from '../../services/app-state.svelte';

  let channel = $derived(appState.editingChannel);

  let nameInput = $state('');
  let topicInput = $state('');
  let slowmode = $state('Off');
  let contentVisibility = $state<'default' | 'spoiler' | 'age-restricted'>('default');
  let hideAfterInactivity = $state('3 Days');
  let isDirty = $state(false);
  let showDeleteConfirm = $state(false);

  // Sincroniza campos quando abrir um canal
  $effect(() => {
    if (channel) {
      nameInput = channel.name || '';
      topicInput = channel.topic || '';
      slowmode = channel.slowmode || 'Off';
      contentVisibility = channel.contentVisibility || 'default';
      hideAfterInactivity = channel.hideAfterInactivity || '3 Days';
      isDirty = false;
      showDeleteConfirm = false;
    }
  });

  function markDirty() {
    isDirty = true;
  }

  function handleSave() {
    if (!channel) return;
    appState.updateChannel(channel.id, {
      name: nameInput.trim() || channel.name,
      topic: topicInput.trim(),
      slowmode,
      contentVisibility,
      hideAfterInactivity,
    });
    isDirty = false;
  }

  function handleReset() {
    if (!channel) return;
    nameInput = channel.name;
    topicInput = channel.topic || '';
    slowmode = channel.slowmode || 'Off';
    contentVisibility = channel.contentVisibility || 'default';
    hideAfterInactivity = channel.hideAfterInactivity || '3 Days';
    isDirty = false;
  }

  function handleDelete() {
    if (!channel) return;
    appState.deleteChannel(channel.id);
  }

  function insertFormatting(prefix: string, suffix: string = prefix) {
    topicInput = `${topicInput}${prefix}texto${suffix}`;
    markDirty();
  }
</script>

<svelte:window onkeydown={(e) => e.key === 'Escape' && appState.closeEditChannel()} />

{#if appState.isEditChannelOpen && channel}
  <!-- Backdrop -->
  <div
    class="edit-channel-backdrop"
    onclick={() => appState.closeEditChannel()}
    role="presentation"
  ></div>

  <!-- Modal de Edição de Canal (Conforme Imagens 2, 3 e 4) -->
  <div class="edit-channel-modal" role="dialog" aria-modal="true" aria-label="Editar Canal">
    <!-- Coluna Esquerda: Navegação -->
    <aside class="modal-nav-sidebar">
      <div class="nav-channel-header">
        <span class="nav-prefix">{channel.type === 'voice' ? '🔊' : '#'}</span>
        <span class="nav-name">{channel.name}</span>
        <span class="nav-category-tag">{channel.type === 'voice' ? 'Canais de voz' : 'Canais de texto'}</span>
      </div>

      <nav class="nav-items-list">
        <button
          type="button"
          class="nav-tab-btn"
          class:active={appState.editingChannelTab === 'overview'}
          onclick={() => appState.setEditingChannelTab('overview')}
        >
          Overview
        </button>

        <button
          type="button"
          class="nav-tab-btn"
          class:active={appState.editingChannelTab === 'invites'}
          onclick={() => appState.setEditingChannelTab('invites')}
        >
          Invites
        </button>

        <button
          type="button"
          class="nav-tab-btn"
          class:active={appState.editingChannelTab === 'integrations'}
          onclick={() => appState.setEditingChannelTab('integrations')}
        >
          Integrations
        </button>

        <div class="nav-divider"></div>

        <button
          type="button"
          class="nav-delete-btn"
          onclick={() => (showDeleteConfirm = true)}
        >
          <span>Delete Channel</span>
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polyline points="3 6 5 6 21 6" />
            <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2" />
          </svg>
        </button>
      </nav>
    </aside>

    <!-- Coluna Direita: Conteúdo da Aba Ativa -->
    <main class="modal-main-pane">
      <!-- Botão ESC / Fechar Superior Direito -->
      <div class="pane-close-wrap">
        <button
          type="button"
          class="esc-btn"
          onclick={() => appState.closeEditChannel()}
          title="Fechar (ESC)"
        >
          <div class="esc-circle">✕</div>
          <span class="esc-label">ESC</span>
        </button>
      </div>

      <div class="pane-content-scroll">
        {#if appState.editingChannelTab === 'overview'}
          <!-- ABA: OVERVIEW (Imagem 2) -->
          <h2 class="pane-title">Overview</h2>

          <!-- Channel Name -->
          <div class="field-block">
            <label class="field-label" for="channel-name-input">Channel Name</label>
            <div class="input-with-icon">
              <input
                id="channel-name-input"
                type="text"
                class="clean-field-input"
                bind:value={nameInput}
                oninput={markDirty}
              />
              <span class="field-right-icon">😊</span>
            </div>
          </div>

          <!-- Channel Topic -->
          <div class="field-block">
            <label class="field-label" for="channel-topic-input">Channel Topic</label>
            <div class="rich-toolbar">
              <button type="button" class="tool-btn" onclick={() => insertFormatting('**')}>B</button>
              <button type="button" class="tool-btn italic" onclick={() => insertFormatting('*')}>I</button>
              <button type="button" class="tool-btn underline" onclick={() => insertFormatting('__')}>U</button>
              <button type="button" class="tool-btn strike" onclick={() => insertFormatting('~~')}>S</button>
              <button type="button" class="tool-btn" onclick={() => insertFormatting('||')}>👁️</button>
              <span class="tool-sep"></span>
              <button type="button" class="tool-btn" onclick={() => insertFormatting(' 😊 ', '')}>😊</button>
            </div>
            <div class="textarea-wrap">
              <textarea
                id="channel-topic-input"
                class="clean-textarea"
                rows="4"
                placeholder="Let everyone know how to use this channel!"
                bind:value={topicInput}
                oninput={markDirty}
                maxlength="1024"
              ></textarea>
              <span class="char-count">{1024 - topicInput.length}</span>
            </div>
          </div>

          <!-- Slowmode -->
          <div class="field-block">
            <label class="field-label" for="slowmode-select">Slowmode</label>
            <select
              id="slowmode-select"
              class="clean-select"
              bind:value={slowmode}
              onchange={markDirty}
            >
              <option value="Off">Off</option>
              <option value="5s">5s</option>
              <option value="10s">10s</option>
              <option value="15s">15s</option>
              <option value="30s">30s</option>
              <option value="1m">1m</option>
              <option value="2m">2m</option>
              <option value="5m">5m</option>
              <option value="10m">10m</option>
              <option value="15m">15m</option>
              <option value="30m">30m</option>
              <option value="1h">1h</option>
              <option value="2h">2h</option>
              <option value="6h">6h</option>
            </select>
            <p class="field-help">
              Members will be restricted to sending one message and creating one thread per this interval, unless they have the Bypass Slowmode permission.
            </p>
          </div>

          <!-- Content Visibility -->
          <div class="field-block">
            <span class="field-label">Content Visibility</span>
            <div class="radio-vertical-list">
              <label class="radio-card-row">
                <input
                  type="radio"
                  name="contentVisibility"
                  value="default"
                  checked={contentVisibility === 'default'}
                  onchange={() => {
                    contentVisibility = 'default';
                    markDirty();
                  }}
                />
                <span class="radio-knob"></span>
                <div class="radio-desc-col">
                  <span class="radio-opt-title">Default</span>
                  <span class="radio-opt-desc">Channel content is always visible.</span>
                </div>
              </label>

              <label class="radio-card-row">
                <input
                  type="radio"
                  name="contentVisibility"
                  value="spoiler"
                  checked={contentVisibility === 'spoiler'}
                  onchange={() => {
                    contentVisibility = 'spoiler';
                    markDirty();
                  }}
                />
                <span class="radio-knob"></span>
                <div class="radio-desc-col">
                  <span class="radio-opt-title">Spoiler Channel</span>
                  <span class="radio-opt-desc">
                    Mark this channel as containing spoilers, so that plot twists, heavy topics, or other sensitive discussions are hidden until users choose to view.
                  </span>
                </div>
              </label>

              <label class="radio-card-row">
                <input
                  type="radio"
                  name="contentVisibility"
                  value="age-restricted"
                  checked={contentVisibility === 'age-restricted'}
                  onchange={() => {
                    contentVisibility = 'age-restricted';
                    markDirty();
                  }}
                />
                <span class="radio-knob"></span>
                <div class="radio-desc-col">
                  <span class="radio-opt-title">Age-Restricted Channel</span>
                  <span class="radio-opt-desc">
                    Users will need to confirm they are of over the legal age to view in the content in this channel. Age-restricted channels are exempt from the explicit content filter.
                  </span>
                </div>
              </label>
            </div>
          </div>

          <!-- Hide After Inactivity -->
          <div class="field-block">
            <label class="field-label" for="inactivity-select">Hide After Inactivity</label>
            <select
              id="inactivity-select"
              class="clean-select"
              bind:value={hideAfterInactivity}
              onchange={markDirty}
            >
              <option value="1 Hour">1 Hour</option>
              <option value="24 Hours">24 Hours</option>
              <option value="3 Days">3 Days</option>
              <option value="1 Week">1 Week</option>
            </select>
            <p class="field-help">
              New threads will not show in the channel list after being inactive for the specified duration.
            </p>
          </div>

        {:else if appState.editingChannelTab === 'integrations'}
          <!-- ABA: INTEGRATIONS (Imagem 3) -->
          <h2 class="pane-title">Integrations</h2>
          <p class="pane-subtitle">
            Customize your server with integrations. Manage webhooks and followed channels that post into this channel.
            <button type="button" class="inline-link" onclick={() => alert('Gerenciamento de Integrações Loqui')}>
              Learn more about managing integrations.
            </button>
          </p>

          <div class="integrations-cards-stack">
            <!-- Card 1: Webhooks -->
            <div class="integration-card">
              <div class="card-left-info">
                <div class="card-icon-bubble">
                  <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <circle cx="18" cy="5" r="3" />
                    <circle cx="6" cy="12" r="3" />
                    <circle cx="18" cy="19" r="3" />
                    <line x1="8.59" y1="13.51" x2="15.42" y2="17.49" />
                    <line x1="15.41" y1="6.51" x2="8.59" y2="10.49" />
                  </svg>
                </div>
                <div class="card-title-col">
                  <span class="integ-title">Webhooks</span>
                  <span class="integ-sub">0 webhooks</span>
                </div>
              </div>
              <button
                type="button"
                class="integ-action-btn primary"
                onclick={() => alert('Webhook criado com sucesso para este canal!')}
              >
                Create Webhook
              </button>
            </div>

            <!-- Card 2: Channels Followed -->
            <div class="integration-card">
              <div class="card-left-info">
                <div class="card-icon-bubble">
                  <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <rect x="2" y="2" width="20" height="20" rx="4" />
                    <path d="m10 15 5-3-5-3v6Z" />
                  </svg>
                </div>
                <div class="card-title-col">
                  <span class="integ-title">Channels Followed</span>
                  <span class="integ-sub">0 channels</span>
                </div>
              </div>
              <button
                type="button"
                class="integ-action-btn secondary"
                onclick={() => alert('Canais seguidos trazem atualizações automáticas de outros servidores.')}
              >
                Learn More
              </button>
            </div>
          </div>

        {:else if appState.editingChannelTab === 'invites'}
          <!-- ABA: INVITES (Imagem 4) -->
          <h2 class="pane-title">Invites</h2>
          <p class="pane-subtitle">
            Here's a list of all active invite links. You can revoke any one or
            <button type="button" class="inline-link" onclick={() => appState.openInviteModal(channel.id)}>
              create one
            </button>.
          </p>

          <div class="invites-action-bar">
            <button
              type="button"
              class="pause-invites-btn"
              onclick={() => alert('Convites para este canal pausados temporariamente.')}
            >
              Pause Invites
            </button>
          </div>

          <div class="channel-invites-table">
            <div class="invite-entry-row">
              <div class="inv-left">
                <span class="inv-code">loqui.gg/{channel.name.toLowerCase()}</span>
                <span class="inv-meta">Criado por Moisés • Expira em 30 dias • 0 usos</span>
              </div>
              <div class="inv-actions">
                <button
                  type="button"
                  class="inv-copy-pill"
                  onclick={() => {
                    navigator.clipboard?.writeText(`https://loqui.gg/${channel.name.toLowerCase()}`);
                    alert('Link de convite copiado!');
                  }}
                >
                  Copiar
                </button>
              </div>
            </div>
          </div>
        {/if}
      </div>

      <!-- Barra Flutuante de Salvar Alterações (Dirty Bar) -->
      {#if isDirty}
        <div class="save-changes-floating-bar">
          <span class="save-bar-text">Careful — you have unsaved changes!</span>
          <div class="save-bar-actions">
            <button type="button" class="reset-btn" onclick={handleReset}>Reset</button>
            <button type="button" class="save-btn" onclick={handleSave}>Save Changes</button>
          </div>
        </div>
      {/if}
    </main>
  </div>

  <!-- Diálogo de Confirmação para Deletar Canal -->
  {#if showDeleteConfirm}
    <div class="confirm-backdrop" onclick={() => (showDeleteConfirm = false)} role="presentation"></div>
    <div class="confirm-dialog" role="alertdialog">
      <h3 class="confirm-title">Deletar Canal</h3>
      <p class="confirm-desc">
        Tem certeza que deseja deletar <strong>#{channel.name}</strong>? Esta ação não pode ser desfeita.
      </p>
      <div class="confirm-actions">
        <button type="button" class="cancel-modal-btn" onclick={() => (showDeleteConfirm = false)}>
          Cancelar
        </button>
        <button type="button" class="danger-modal-btn" onclick={handleDelete}>
          Deletar Canal
        </button>
      </div>
    </div>
  {/if}
{/if}

<style>
  .edit-channel-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.7);
    z-index: 1050;
    backdrop-filter: blur(4px);
  }

  .edit-channel-modal {
    position: fixed;
    inset: 40px;
    background: #313338;
    border-radius: 8px;
    z-index: 1060;
    display: flex;
    overflow: hidden;
    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.6);
    animation: modalScaleUp 0.18s cubic-bezier(0.16, 1, 0.3, 1);
  }

  @keyframes modalScaleUp {
    from {
      opacity: 0;
      transform: scale(0.96);
    }
    to {
      opacity: 1;
      transform: scale(1);
    }
  }

  /* Coluna Esquerda */
  .modal-nav-sidebar {
    width: 240px;
    background: #2b2d31;
    padding: 30px 16px 20px;
    display: flex;
    flex-direction: column;
    border-right: 1px solid rgba(0, 0, 0, 0.2);
  }

  .nav-channel-header {
    margin-bottom: 20px;
    padding: 0 8px;
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .nav-prefix {
    font-size: 14px;
    color: #949ba4;
    font-weight: 700;
  }

  .nav-name {
    font-size: 15px;
    font-weight: 800;
    color: #f2f3f5;
  }

  .nav-category-tag {
    font-size: 11px;
    color: #949ba4;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    font-weight: 700;
  }

  .nav-items-list {
    display: flex;
    flex-direction: column;
    gap: 4px;
    flex: 1;
  }

  .nav-tab-btn {
    text-align: left;
    background: transparent;
    border: none;
    color: #b5bac1;
    font-size: 14px;
    font-weight: 600;
    padding: 8px 12px;
    border-radius: 4px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .nav-tab-btn:hover {
    background: rgba(255, 255, 255, 0.05);
    color: #dbdee1;
  }

  .nav-tab-btn.active {
    background: rgba(255, 255, 255, 0.1);
    color: #ffffff;
  }

  .nav-divider {
    height: 1px;
    background: rgba(255, 255, 255, 0.08);
    margin: 10px 0;
  }

  .nav-delete-btn {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: transparent;
    border: none;
    color: #f23f43;
    font-size: 14px;
    font-weight: 600;
    padding: 8px 12px;
    border-radius: 4px;
    cursor: pointer;
    transition: background 0.15s;
  }

  .nav-delete-btn:hover {
    background: rgba(242, 63, 67, 0.12);
  }

  /* Coluna Direita */
  .modal-main-pane {
    flex: 1;
    display: flex;
    flex-direction: column;
    position: relative;
    background: #313338;
  }

  .pane-close-wrap {
    position: absolute;
    top: 24px;
    right: 28px;
    z-index: 10;
  }

  .esc-btn {
    background: none;
    border: none;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;
    cursor: pointer;
    color: #b5bac1;
  }

  .esc-circle {
    width: 32px;
    height: 32px;
    border-radius: 50%;
    border: 2px solid #b5bac1;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 13px;
    font-weight: 800;
    transition: all 0.15s;
  }

  .esc-btn:hover .esc-circle {
    background: rgba(255, 255, 255, 0.1);
    border-color: #ffffff;
    color: #ffffff;
  }

  .esc-label {
    font-size: 10px;
    font-weight: 700;
  }

  .pane-content-scroll {
    flex: 1;
    overflow-y: auto;
    padding: 36px 40px 60px;
    max-width: 720px;
  }

  .pane-title {
    font-size: 18px;
    font-weight: 700;
    color: #f2f3f5;
    margin: 0 0 20px;
  }

  .pane-subtitle {
    font-size: 13px;
    color: #949ba4;
    line-height: 1.5;
    margin: 0 0 20px;
  }

  .inline-link {
    background: none;
    border: none;
    color: #00a8fc;
    font-size: 13px;
    cursor: pointer;
    padding: 0;
    text-decoration: underline;
  }

  .field-block {
    margin-bottom: 24px;
  }

  .field-label {
    display: block;
    font-size: 12px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: #b5bac1;
    margin-bottom: 8px;
  }

  .input-with-icon {
    position: relative;
    display: flex;
    align-items: center;
  }

  .clean-field-input {
    width: 100%;
    background: #1e1f22;
    border: 1px solid rgba(0, 0, 0, 0.3);
    border-radius: 4px;
    padding: 10px 40px 10px 12px;
    color: #dbdee1;
    font-size: 14px;
    outline: none;
  }

  .clean-field-input:focus {
    border-color: #8E6FFF;
  }

  .field-right-icon {
    position: absolute;
    right: 12px;
    font-size: 18px;
    cursor: pointer;
    user-select: none;
  }

  /* Toolbar de Tópico */
  .rich-toolbar {
    display: flex;
    align-items: center;
    gap: 4px;
    background: #2b2d31;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
    padding: 4px 8px;
    border: 1px solid rgba(0, 0, 0, 0.3);
    border-bottom: none;
  }

  .tool-btn {
    background: transparent;
    border: none;
    color: #b5bac1;
    font-size: 13px;
    font-weight: 700;
    padding: 4px 8px;
    border-radius: 3px;
    cursor: pointer;
  }

  .tool-btn:hover {
    background: rgba(255, 255, 255, 0.1);
    color: #ffffff;
  }

  .tool-btn.italic { font-style: italic; }
  .tool-btn.underline { text-decoration: underline; }
  .tool-btn.strike { text-decoration: line-through; }
  .tool-sep {
    width: 1px;
    height: 14px;
    background: rgba(255, 255, 255, 0.1);
    margin: 0 4px;
  }

  .textarea-wrap {
    position: relative;
  }

  .clean-textarea {
    width: 100%;
    background: #1e1f22;
    border: 1px solid rgba(0, 0, 0, 0.3);
    border-bottom-left-radius: 4px;
    border-bottom-right-radius: 4px;
    padding: 10px 12px 24px;
    color: #dbdee1;
    font-size: 13px;
    line-height: 1.4;
    resize: vertical;
    outline: none;
  }

  .clean-textarea:focus {
    border-color: #8E6FFF;
  }

  .char-count {
    position: absolute;
    bottom: 8px;
    right: 12px;
    font-size: 11px;
    color: #949ba4;
  }

  .clean-select {
    width: 100%;
    background: #1e1f22;
    border: 1px solid rgba(0, 0, 0, 0.3);
    border-radius: 4px;
    padding: 10px 12px;
    color: #dbdee1;
    font-size: 14px;
    outline: none;
    cursor: pointer;
  }

  .clean-select:focus {
    border-color: #8E6FFF;
  }

  .field-help {
    font-size: 12px;
    color: #949ba4;
    line-height: 1.4;
    margin: 6px 0 0;
  }

  /* Radio Vertical */
  .radio-vertical-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
    background: #2b2d31;
    border-radius: 6px;
    padding: 14px;
  }

  .radio-card-row {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    cursor: pointer;
  }

  .radio-card-row input[type='radio'] {
    display: none;
  }

  .radio-knob {
    width: 18px;
    height: 18px;
    border-radius: 50%;
    border: 2px solid #949ba4;
    position: relative;
    flex-shrink: 0;
    margin-top: 2px;
    transition: all 0.15s ease;
  }

  .radio-card-row input[type='radio']:checked + .radio-knob {
    border-color: #8E6FFF;
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    box-shadow: inset 0 0 0 4px #2b2d31;
  }

  .radio-desc-col {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .radio-opt-title {
    font-size: 14px;
    font-weight: 700;
    color: #f2f3f5;
  }

  .radio-opt-desc {
    font-size: 12px;
    color: #949ba4;
    line-height: 1.35;
  }

  /* Integrations */
  .integrations-cards-stack {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .integration-card {
    background: #2b2d31;
    border-radius: 6px;
    padding: 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
  }

  .card-left-info {
    display: flex;
    align-items: center;
    gap: 14px;
  }

  .card-icon-bubble {
    width: 44px;
    height: 44px;
    border-radius: 50%;
    background: #1e1f22;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #dbdee1;
  }

  .card-title-col {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .integ-title {
    font-size: 14px;
    font-weight: 700;
    color: #f2f3f5;
  }

  .integ-sub {
    font-size: 12px;
    color: #949ba4;
  }

  .integ-action-btn {
    border: none;
    border-radius: 4px;
    padding: 8px 16px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    transition: background 0.15s;
  }

  .integ-action-btn.primary {
    background: #5865f2;
    color: #ffffff;
  }

  .integ-action-btn.primary:hover {
    background: #4752c4;
  }

  .integ-action-btn.secondary {
    background: #4e5058;
    color: #ffffff;
  }

  .integ-action-btn.secondary:hover {
    background: #6d6f78;
  }

  /* Invites */
  .invites-action-bar {
    margin-bottom: 16px;
  }

  .pause-invites-btn {
    background: #da373c;
    color: #ffffff;
    border: none;
    border-radius: 4px;
    padding: 8px 16px;
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
    transition: background 0.15s;
  }

  .pause-invites-btn:hover {
    background: #c02e34;
  }

  .channel-invites-table {
    background: #2b2d31;
    border-radius: 6px;
    padding: 12px;
  }

  .invite-entry-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 8px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.05);
  }

  .inv-left {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .inv-code {
    font-size: 14px;
    font-weight: 700;
    color: #8E6FFF;
  }

  .inv-meta {
    font-size: 11px;
    color: #949ba4;
  }

  .inv-copy-pill {
    background: #1e1f22;
    border: 1px solid rgba(255, 255, 255, 0.1);
    color: #dbdee1;
    padding: 6px 12px;
    border-radius: 4px;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
  }

  .inv-copy-pill:hover {
    background: #35373c;
    color: #ffffff;
  }

  /* Floating Save Changes Bar */
  .save-changes-floating-bar {
    position: absolute;
    bottom: 18px;
    left: 40px;
    right: 40px;
    background: #111214;
    border-radius: 6px;
    padding: 12px 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.5);
    animation: barSlideUp 0.18s ease-out;
  }

  @keyframes barSlideUp {
    from {
      transform: translateY(20px);
      opacity: 0;
    }
    to {
      transform: translateY(0);
      opacity: 1;
    }
  }

  .save-bar-text {
    font-size: 14px;
    color: #ffffff;
    font-weight: 600;
  }

  .save-bar-actions {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .reset-btn {
    background: transparent;
    border: none;
    color: #ffffff;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    padding: 6px 12px;
  }

  .save-btn {
    background: #248046;
    color: #ffffff;
    border: none;
    border-radius: 4px;
    padding: 8px 18px;
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
    transition: background 0.15s;
  }

  .save-btn:hover {
    background: #1a6334;
  }

  /* Confirmação de exclusão */
  .confirm-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.6);
    z-index: 1090;
  }

  .confirm-dialog {
    position: fixed;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    background: #313338;
    border-radius: 8px;
    padding: 24px;
    width: 440px;
    max-width: 90vw;
    z-index: 1100;
    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.6);
  }

  .confirm-title {
    font-size: 18px;
    font-weight: 700;
    color: #f2f3f5;
    margin: 0 0 10px;
  }

  .confirm-desc {
    font-size: 14px;
    color: #dbdee1;
    line-height: 1.4;
    margin: 0 0 24px;
  }

  .confirm-actions {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
  }

  .cancel-modal-btn {
    background: transparent;
    border: none;
    color: #ffffff;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    padding: 8px 16px;
  }

  .danger-modal-btn {
    background: #da373c;
    color: #ffffff;
    border: none;
    border-radius: 4px;
    padding: 8px 20px;
    font-size: 14px;
    font-weight: 700;
    cursor: pointer;
  }

  .danger-modal-btn:hover {
    background: #a1282c;
  }
</style>
