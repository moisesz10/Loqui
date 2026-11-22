<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import { botService } from '../../services/bot-service.svelte';

  let channel = $derived(appState.editingChannel);
  let channelWebhooks = $derived(
    channel ? botService.webhooks.filter((w) => w.channelId === channel.id) : [],
  );

  let nameInput = $state('');
  let topicInput = $state('');
  let slowmode = $state('Off');
  let contentVisibility = $state<'default' | 'spoiler' | 'age-restricted'>('default');
  let hideAfterInactivity = $state('3 Days');
  let isDirty = $state(false);
  let showDeleteConfirm = $state(false);

  // Estado do Gerenciador de Bots & Webhooks
  let showNewBotForm = $state(false);
  let newBotName = $state('');
  let newBotUsername = $state('');
  let newBotDescription = $state('');
  let newBotCommand = $state('');
  let newBotCommandDesc = $state('');
  let newBotWebhookUrl = $state('');
  let newWebhookName = $state('');
  let botFeedbackMsg = $state('');

  function notifyBotAction(msg: string) {
    botFeedbackMsg = msg;
    setTimeout(() => {
      if (botFeedbackMsg === msg) botFeedbackMsg = '';
    }, 3200);
  }

  function handleRegisterNewBot() {
    if (!newBotName.trim()) {
      notifyBotAction('Informe um nome para o Bot.');
      return;
    }
    const cleanCmd = newBotCommand.trim().replace(/^\//, '').toLowerCase() || 'hello';
    const isWs = newBotWebhookUrl.trim().startsWith('ws://') || newBotWebhookUrl.trim().startsWith('wss://');
    const created = botService.registerBot({
      name: newBotName.trim(),
      username: newBotUsername.trim() || newBotName.trim(),
      description: newBotDescription.trim() || 'Bot customizado conectado via Loqui Gateway.',
      webhookUrl: !isWs ? newBotWebhookUrl.trim() || undefined : undefined,
      wsUrl: isWs ? newBotWebhookUrl.trim() : undefined,
      commands: [
        {
          command: `/${cleanCmd}`,
          description: newBotCommandDesc.trim() || `Executa o comando /${cleanCmd}`,
        },
      ],
    });
    newBotName = '';
    newBotUsername = '';
    newBotDescription = '';
    newBotCommand = '';
    newBotCommandDesc = '';
    newBotWebhookUrl = '';
    showNewBotForm = false;
    notifyBotAction(`Bot "${created.name}" conectado! Token: ${created.token}`);
  }

  function handleCreateChannelWebhook() {
    if (!channel) return;
    const wh = botService.createWebhook(
      newWebhookName.trim() || `${channel.name} Webhook`,
      channel.id,
    );
    newWebhookName = '';
    notifyBotAction(`Webhook "${wh.name}" criado! Token: ${wh.token}`);
  }

  function handleTestBotInChannel(botId: string, botName: string) {
    if (!channel) return;
    botService.receiveExternalBotMessage({
      botId,
      channelId: channel.id,
      content: `Teste de integração em tempo real no canal #${channel.name}.`,
      embed: {
        title: `${botName} • Gateway Conectado`,
        description: 'O canal está pronto e recebendo eventos de bots, slash commands e payloads de webhook.',
        color: '#8E6FFF',
        badge: 'ONLINE • 200 OK',
        fields: [
          { name: 'Canal Alvo', value: `#${channel.name}`, inline: true },
          { name: 'Protocolo', value: 'HTTP / WS / Broadcast', inline: true },
          { name: 'Status', value: 'ONLINE (200 OK)', inline: true },
        ],
        footer: 'Loqui Bot Gateway v2.4',
      },
    });
    notifyBotAction(`Mensagem de teste enviada por ${botName} em #${channel.name}!`);
  }

  function handleTestWebhookInChannel(whToken: string, whName: string) {
    if (!channel) return;
    botService.receiveExternalBotMessage({
      webhookToken: whToken,
      channelId: channel.id,
      content: `Payload recebido via Webhook **${whName}** no canal **#${channel.name}**.`,
      embed: {
        title: 'Evento de Webhook Recebido',
        description: 'Disparo externo autenticado via token de canal.',
        color: '#ddff6f',
        fields: [
          { name: 'Origem', value: whName, inline: true },
          { name: 'Canal', value: `#${channel.name}`, inline: true },
        ],
        footer: 'Loqui Webhook Engine',
      },
    });
    notifyBotAction(`Webhook "${whName}" disparou mensagem em #${channel.name}!`);
  }

  function copyToClipboard(text: string, label: string) {
    if (typeof navigator !== 'undefined' && navigator.clipboard) {
      navigator.clipboard.writeText(text);
    }
    notifyBotAction(`${label} copiado para a área de transferência!`);
  }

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
          <!-- ABA: INTEGRATIONS & BOTS -->
          <div class="integ-header-row">
            <div>
              <h2 class="pane-title">Bots & Integrações</h2>
              <p class="pane-subtitle">
                Conecte bots via HTTP Webhook, WebSocket ou Slash Commands (<code>/</code>) e gerencie tokens de integração para <strong>#{channel.name}</strong>.
              </p>
            </div>
            <button
              type="button"
              class="integ-action-btn primary"
              onclick={() => (showNewBotForm = !showNewBotForm)}
            >
              {showNewBotForm ? 'Fechar Formulário' : '+ Conectar Novo Bot'}
            </button>
          </div>

          {#if botFeedbackMsg}
            <div class="bot-feedback-banner">
              <span>⚡ {botFeedbackMsg}</span>
            </div>
          {/if}

          {#if showNewBotForm}
            <div class="bot-create-panel">
              <h4 class="bot-panel-heading">Registrar Novo Bot no Loqui Gateway</h4>
              <div class="bot-form-grid">
                <div class="bot-form-field">
                  <label class="field-label" for="new-bot-name">NOME DO BOT</label>
                  <input
                    id="new-bot-name"
                    type="text"
                    class="channel-text-input"
                    bind:value={newBotName}
                    placeholder="Ex: Guardião Orchid"
                  />
                </div>
                <div class="bot-form-field">
                  <label class="field-label" for="new-bot-user">HANDLE (@USERNAME)</label>
                  <input
                    id="new-bot-user"
                    type="text"
                    class="channel-text-input"
                    bind:value={newBotUsername}
                    placeholder="Ex: orchid_guard"
                  />
                </div>
                <div class="bot-form-field">
                  <label class="field-label" for="new-bot-cmd">SLASH COMMAND PRINCIPAL</label>
                  <input
                    id="new-bot-cmd"
                    type="text"
                    class="channel-text-input"
                    bind:value={newBotCommand}
                    placeholder="Ex: alerta"
                  />
                </div>
                <div class="bot-form-field">
                  <label class="field-label" for="new-bot-cmd-desc">DESCRIÇÃO DO COMANDO</label>
                  <input
                    id="new-bot-cmd-desc"
                    type="text"
                    class="channel-text-input"
                    bind:value={newBotCommandDesc}
                    placeholder="Ex: Dispara status de segurança no canal"
                  />
                </div>
              </div>

              <div class="bot-form-field" style="margin-top: 12px;">
                <label class="field-label" for="new-bot-webhook">ENDPOINT EXTERNO (HTTP WEBHOOK OU WS:// OPCIONAL)</label>
                <input
                  id="new-bot-webhook"
                  type="text"
                  class="channel-text-input"
                  bind:value={newBotWebhookUrl}
                  placeholder="https://seu-bot.com/api/loqui-webhook ou ws://localhost:4000"
                />
              </div>

              <div class="bot-form-actions">
                <button type="button" class="integ-action-btn secondary" onclick={() => (showNewBotForm = false)}>
                  Cancelar
                </button>
                <button type="button" class="integ-action-btn primary" onclick={handleRegisterNewBot}>
                  Gerar Token & Conectar Bot
                </button>
              </div>
            </div>
          {/if}

          <div class="integrations-cards-stack">
            <div class="integ-section-label">BOTS ATIVOS NO SERVIDOR ({botService.bots.length})</div>

            {#each botService.bots as bot (bot.id)}
              <div class="integration-card bot-item-card">
                <div class="card-left-info">
                  <div class="card-icon-bubble bot-avatar-bubble">
                    <span>🤖</span>
                  </div>
                  <div class="card-title-col">
                    <div class="bot-name-line">
                      <span class="integ-title">{bot.name}</span>
                      <span class="bot-tag-mini">BOT</span>
                      <span class="bot-status-pill" class:paused={!bot.enabled}>
                        {bot.enabled ? 'ONLINE' : 'PAUSADO'}
                      </span>
                    </div>
                    <span class="integ-sub">{bot.description}</span>
                    <div class="bot-commands-pills">
                      {#each bot.commands as cmd (cmd.command)}
                        <span class="cmd-chip">{cmd.command}</span>
                      {/each}
                    </div>
                    <div class="bot-token-bar">
                      <code class="token-code">Token: {bot.token}</code>
                      <button
                        type="button"
                        class="token-copy-btn"
                        onclick={() => copyToClipboard(bot.token, 'Token do Bot')}
                      >
                        Copiar Token
                      </button>
                    </div>
                  </div>
                </div>

                <div class="bot-card-actions">
                  <button
                    type="button"
                    class="integ-action-btn primary"
                    onclick={() => handleTestBotInChannel(bot.id, bot.name)}
                  >
                    ⚡ Testar no Canal
                  </button>
                  <button
                    type="button"
                    class="integ-action-btn secondary"
                    onclick={() => botService.toggleBot(bot.id)}
                  >
                    {bot.enabled ? 'Pausar' : 'Ativar'}
                  </button>
                  {#if bot.id !== 'bot_loqui_core'}
                    <button
                      type="button"
                      class="integ-action-btn danger"
                      onclick={() => botService.removeBot(bot.id)}
                    >
                      Remover
                    </button>
                  {/if}
                </div>
              </div>
            {/each}

            <div class="section-divider"></div>

            <!-- Seção de Webhooks do Canal -->
            <div class="integ-section-label">
              WEBHOOKS DESTE CANAL ({channelWebhooks.length})
            </div>

            <div class="webhook-create-row">
              <input
                type="text"
                class="channel-text-input"
                bind:value={newWebhookName}
                placeholder="Nome do novo Webhook (ex: GitHub Deploy, Alerta Servidor)"
              />
              <button type="button" class="integ-action-btn primary" onclick={handleCreateChannelWebhook}>
                + Criar Webhook
              </button>
            </div>

            {#if channelWebhooks.length === 0}
              <div class="integration-card">
                <div class="card-left-info">
                  <div class="card-icon-bubble">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <circle cx="18" cy="5" r="3" />
                      <circle cx="6" cy="12" r="3" />
                      <circle cx="18" cy="19" r="3" />
                      <line x1="8.59" y1="13.51" x2="15.42" y2="17.49" />
                      <line x1="15.41" y1="6.51" x2="8.59" y2="10.49" />
                    </svg>
                  </div>
                  <div class="card-title-col">
                    <span class="integ-title">Nenhum Webhook criado em #{channel.name}</span>
                    <span class="integ-sub">Crie um Webhook acima para receber mensagens externas via token ou SDK.</span>
                  </div>
                </div>
              </div>
            {:else}
              {#each channelWebhooks as wh (wh.id)}
                <div class="integration-card">
                  <div class="card-left-info">
                    <div class="card-icon-bubble">
                      <span>🔗</span>
                    </div>
                    <div class="card-title-col">
                      <div class="bot-name-line">
                        <span class="integ-title">{wh.name}</span>
                        <span class="bot-tag-mini">WEBHOOK</span>
                      </div>
                      <div class="bot-token-bar">
                        <code class="token-code">Token: {wh.token}</code>
                        <button
                          type="button"
                          class="token-copy-btn"
                          onclick={() => copyToClipboard(wh.token, 'Token do Webhook')}
                        >
                          Copiar Token
                        </button>
                      </div>
                    </div>
                  </div>
                  <div class="bot-card-actions">
                    <button
                      type="button"
                      class="integ-action-btn primary"
                      onclick={() => handleTestWebhookInChannel(wh.token, wh.name)}
                    >
                      Disparar Teste
                    </button>
                    <button
                      type="button"
                      class="integ-action-btn danger"
                      onclick={() => botService.removeWebhook(wh.id)}
                    >
                      Excluir
                    </button>
                  </div>
                </div>
              {/each}
            {/if}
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

  /* Integrations & Bots */
  .integ-header-row {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 16px;
    margin-bottom: 16px;
  }

  .bot-feedback-banner {
    background: rgba(142, 111, 255, 0.16);
    border: 1px solid rgba(172, 145, 255, 0.45);
    color: #ddff6f;
    padding: 10px 14px;
    border-radius: 8px;
    font-size: 12.5px;
    font-weight: 700;
    margin-bottom: 16px;
  }

  .bot-create-panel {
    background: #120d2b;
    border: 1px solid rgba(172, 145, 255, 0.3);
    border-radius: 10px;
    padding: 16px;
    margin-bottom: 18px;
  }

  .bot-panel-heading {
    margin: 0 0 14px;
    font-size: 13.5px;
    font-weight: 700;
    color: #ededed;
  }

  .bot-form-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 12px;
  }

  .bot-form-field {
    display: flex;
    flex-direction: column;
  }

  .bot-form-actions {
    display: flex;
    justify-content: flex-end;
    gap: 10px;
    margin-top: 14px;
  }

  .integ-section-label {
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 0.08em;
    color: #ac91ff;
    margin-top: 4px;
  }

  .integrations-cards-stack {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .integration-card {
    background: #110c28;
    border: 1px solid rgba(172, 145, 255, 0.2);
    border-radius: 10px;
    padding: 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
  }

  .bot-item-card {
    align-items: flex-start;
  }

  .card-left-info {
    display: flex;
    align-items: flex-start;
    gap: 14px;
    flex: 1;
    min-width: 0;
  }

  .card-icon-bubble {
    width: 44px;
    height: 44px;
    border-radius: 12px;
    background: #080023;
    border: 1px solid rgba(172, 145, 255, 0.25);
    display: flex;
    align-items: center;
    justify-content: center;
    color: #ac91ff;
    flex-shrink: 0;
  }

  .bot-avatar-bubble {
    font-size: 20px;
  }

  .card-title-col {
    display: flex;
    flex-direction: column;
    gap: 4px;
    min-width: 0;
  }

  .bot-name-line {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }

  .bot-tag-mini {
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #ededed;
    font-size: 9.5px;
    font-weight: 800;
    padding: 2px 6px;
    border-radius: 4px;
    letter-spacing: 0.06em;
  }

  .bot-status-pill {
    font-size: 9.5px;
    font-weight: 800;
    padding: 2px 7px;
    border-radius: 999px;
    background: rgba(221, 255, 111, 0.14);
    color: #ddff6f;
    border: 1px solid rgba(221, 255, 111, 0.35);
  }

  .bot-status-pill.paused {
    background: rgba(153, 153, 167, 0.14);
    color: #9999a7;
    border-color: rgba(153, 153, 167, 0.3);
  }

  .bot-commands-pills {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-top: 4px;
  }

  .cmd-chip {
    font-family: 'Inconsolata', monospace;
    font-size: 11.5px;
    font-weight: 700;
    color: #ddff6f;
    background: rgba(142, 111, 255, 0.14);
    border: 1px solid rgba(172, 145, 255, 0.25);
    padding: 2px 8px;
    border-radius: 5px;
  }

  .bot-token-bar {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-top: 6px;
    flex-wrap: wrap;
  }

  .token-code {
    font-family: 'Inconsolata', monospace;
    font-size: 11px;
    color: #babcd8;
    background: rgba(8, 0, 35, 0.75);
    padding: 3px 8px;
    border-radius: 4px;
    border: 1px solid rgba(172, 145, 255, 0.16);
  }

  .token-copy-btn {
    background: transparent;
    border: 1px solid rgba(172, 145, 255, 0.3);
    color: #ac91ff;
    font-size: 10.5px;
    font-weight: 700;
    padding: 2px 8px;
    border-radius: 4px;
    cursor: pointer;
  }

  .token-copy-btn:hover {
    background: rgba(172, 145, 255, 0.15);
    color: #ededed;
  }

  .bot-card-actions {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-shrink: 0;
  }

  .webhook-create-row {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .integ-title {
    font-size: 14px;
    font-weight: 700;
    color: #ededed;
  }

  .integ-sub {
    font-size: 12px;
    color: #9999a7;
  }

  .integ-action-btn {
    border: none;
    border-radius: 6px;
    padding: 8px 14px;
    font-size: 12.5px;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.15s;
    white-space: nowrap;
  }

  .integ-action-btn.primary {
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #ffffff;
    border: 1px solid rgba(172, 145, 255, 0.4);
  }

  .integ-action-btn.primary:hover {
    filter: brightness(1.1);
  }

  .integ-action-btn.secondary {
    background: rgba(172, 145, 255, 0.12);
    color: #ededed;
    border: 1px solid rgba(172, 145, 255, 0.25);
  }

  .integ-action-btn.secondary:hover {
    background: rgba(172, 145, 255, 0.22);
  }

  .integ-action-btn.danger {
    background: rgba(237, 66, 69, 0.16);
    color: #ff8a8c;
    border: 1px solid rgba(237, 66, 69, 0.35);
  }

  .integ-action-btn.danger:hover {
    background: rgba(237, 66, 69, 0.28);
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
