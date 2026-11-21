<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import LoquiLogo from '../common/LoquiLogo.svelte';
  import ZipGem from '../common/ZipGem.svelte';

  let activeAdminTab = $state<'economy' | 'broadcast' | 'infra' | 'servers'>('economy');
  let broadcastInput = $state('');
  let customZipAmount = $state(10000);
  let actionSuccessFeedback = $state('');

  function triggerFeedback(msg: string) {
    actionSuccessFeedback = msg;
    setTimeout(() => {
      actionSuccessFeedback = '';
    }, 3000);
  }

  function handleAddZip(amount: number) {
    appState.addZipToCurrent(amount);
    triggerFeedback(`+${amount.toLocaleString()} Zip injetados com sucesso!`);
  }

  function handleAddOrbs(amount: number) {
    appState.addOrbsToCurrent(amount);
    triggerFeedback(`+${amount.toLocaleString()} Orbs injetados com sucesso!`);
  }

  function handleSetBroadcast() {
    if (!broadcastInput.trim()) return;
    appState.setGlobalBroadcast(broadcastInput.trim());
    triggerFeedback('Alerta Global transmitido para todos os usuários!');
    broadcastInput = '';
  }

  function handleClearBroadcast() {
    appState.setGlobalBroadcast(null);
    triggerFeedback('Alerta Global cancelado.');
  }

  function handleCreateOfficialHub() {
    appState.createServer('🏆 Loqui Pro Arena (Oficial)');
    triggerFeedback('Novo Hub Oficial criado com sucesso!');
  }
</script>

<svelte:window onkeydown={(e) => e.key === 'Escape' && appState.closeAdminPanel()} />

{#if appState.isAdminPanelOpen}
  <div class="admin-backdrop" onclick={() => appState.closeAdminPanel()} role="presentation">
    <!-- svelte-ignore a11y_click_events_have_key_events -->
    <div
      class="admin-modal-card"
      onclick={(e) => e.stopPropagation()}
      role="dialog"
      tabindex="-1"
      aria-modal="true"
      aria-label="Painel do Fundador Loqui"
    >
      <!-- HEADER DO ADMIN -->
      <header class="admin-header">
        <div class="admin-header-left">
          <span class="crown-badge">👑</span>
          <div>
            <h2 class="admin-title">Painel do Fundador & Master Admin</h2>
            <span class="admin-subtitle">Acesso Root Total • Moisés (Fundador Loqui)</span>
          </div>
        </div>
        <button
          type="button"
          class="admin-close-btn"
          onclick={() => appState.closeAdminPanel()}
          title="Fechar Painel (ESC)"
        >
          ✕
        </button>
      </header>

      {#if actionSuccessFeedback}
        <div class="admin-toast-banner">
          <span>✓ {actionSuccessFeedback}</span>
        </div>
      {/if}

      <!-- ABAS DO PAINEL -->
      <div class="admin-tabs-nav">
        <button
          type="button"
          class="admin-tab-btn"
          class:active={activeAdminTab === 'economy'}
          onclick={() => (activeAdminTab = 'economy')}
        >
          💰 Economia & Zip
        </button>
        <button
          type="button"
          class="admin-tab-btn"
          class:active={activeAdminTab === 'broadcast'}
          onclick={() => (activeAdminTab = 'broadcast')}
        >
          📢 Alerta Global
        </button>
        <button
          type="button"
          class="admin-tab-btn"
          class:active={activeAdminTab === 'infra'}
          onclick={() => (activeAdminTab = 'infra')}
        >
          ⚡ Infra & Voz WebRTC
        </button>
        <button
          type="button"
          class="admin-tab-btn"
          class:active={activeAdminTab === 'servers'}
          onclick={() => (activeAdminTab = 'servers')}
        >
          🛡️ Servidores & Hubs
        </button>
      </div>

      <!-- CORPO DAS ABAS -->
      <div class="admin-body-area">
        {#if activeAdminTab === 'economy'}
          <!-- ABA: ECONOMIA -->
          <div class="admin-card-section">
            <h4 class="sec-title">Gerenciador de Moedas & Economia Loqui</h4>
            <div class="current-balance-display">
              <div class="bal-pill">
                <ZipGem size={18} />
                <span class="bal-label">Seu Saldo Zip:</span>
                <span class="bal-val">{appState.currentUser.zip?.toLocaleString() || 0} Zip</span>
              </div>
              <div class="bal-pill">
                <span class="orb-icon">🔮</span>
                <span class="bal-label">Seu Saldo Orbs:</span>
                <span class="bal-val">{appState.currentUser.orbs?.toLocaleString() || 0} Orbs</span>
              </div>
            </div>

            <div class="quick-injection-grid">
              <div class="inject-col">
                <span class="subhead">Injeção Imediata de Zip (Armory):</span>
                <div class="btn-group-row">
                  <button type="button" class="inject-btn" onclick={() => handleAddZip(10000)}>
                    +10.000 Zip
                  </button>
                  <button type="button" class="inject-btn" onclick={() => handleAddZip(50000)}>
                    +50.000 Zip
                  </button>
                  <button type="button" class="inject-btn highlight" onclick={() => handleAddZip(250000)}>
                    +250.000 Zip
                  </button>
                </div>
              </div>

              <div class="inject-col">
                <span class="subhead">Injeção Imediata de Orbs:</span>
                <div class="btn-group-row">
                  <button type="button" class="inject-btn" onclick={() => handleAddOrbs(5000)}>
                    +5.000 Orbs
                  </button>
                  <button type="button" class="inject-btn" onclick={() => handleAddOrbs(25000)}>
                    +25.000 Orbs
                  </button>
                </div>
              </div>
            </div>
          </div>

        {:else if activeAdminTab === 'broadcast'}
          <!-- ABA: ALERTA GLOBAL -->
          <div class="admin-card-section">
            <h4 class="sec-title">Transmissão Tática Global (HUD Banner)</h4>
            <p class="sec-desc">
              Mensagens emitidas aqui aparecem instantaneamente no topo do aplicativo de todos os usuários em tempo real.
            </p>

            <div class="broadcast-composer">
              <textarea
                class="broadcast-textarea"
                rows="3"
                placeholder="Ex: ⚡ Manutenção programada concluída. Servidores SP com latência reduzida para 10ms."
                bind:value={broadcastInput}
              ></textarea>
              <div class="broadcast-actions">
                <button type="button" class="broadcast-send-btn" onclick={handleSetBroadcast}>
                  🚀 Transmitir Alerta Global
                </button>
                {#if appState.globalBroadcastAlert}
                  <button type="button" class="broadcast-clear-btn" onclick={handleClearBroadcast}>
                    ✕ Limpar Alerta Atual
                  </button>
                {/if}
              </div>
            </div>

            {#if appState.globalBroadcastAlert}
              <div class="active-broadcast-preview">
                <span class="preview-badge">ALERTA ATIVO AGORA:</span>
                <span class="preview-text">📢 {appState.globalBroadcastAlert}</span>
              </div>
            {/if}
          </div>

        {:else if activeAdminTab === 'infra'}
          <!-- ABA: INFRAESTRUTURA WEBRTC -->
          <div class="admin-card-section">
            <h4 class="sec-title">Clusters de Voz WebRTC & Telemetria</h4>
            <div class="infra-nodes-list">
              <div class="node-card active">
                <div class="node-info">
                  <span class="status-dot online"></span>
                  <div>
                    <span class="node-name">São Paulo (LATAM Gamer Edge)</span>
                    <span class="node-host">sp-edge-01.loqui.gg • Codec Opus 384k</span>
                  </div>
                </div>
                <div class="node-metrics">
                  <span class="metric-pill ping">11 ms</span>
                  <span class="metric-pill loss">0.0% perda</span>
                  <span class="metric-pill role">Roteamento Principal</span>
                </div>
              </div>

              <div class="node-card">
                <div class="node-info">
                  <span class="status-dot standby"></span>
                  <div>
                    <span class="node-name">Virgínia (US East Edge)</span>
                    <span class="node-host">va-edge-01.loqui.gg</span>
                  </div>
                </div>
                <div class="node-metrics">
                  <span class="metric-pill">118 ms</span>
                  <span class="metric-pill">Standby</span>
                </div>
              </div>

              <div class="node-card">
                <div class="node-info">
                  <span class="status-dot standby"></span>
                  <div>
                    <span class="node-name">Frankfurt (EU Central Edge)</span>
                    <span class="node-host">fra-edge-01.loqui.gg</span>
                  </div>
                </div>
                <div class="node-metrics">
                  <span class="metric-pill">165 ms</span>
                  <span class="metric-pill">Standby</span>
                </div>
              </div>
            </div>
          </div>

        {:else if activeAdminTab === 'servers'}
          <!-- ABA: SERVIDORES -->
          <div class="admin-card-section">
            <div class="sec-header-row">
              <h4 class="sec-title">Gerenciador de Hubs & Servidores</h4>
              <button type="button" class="create-hub-btn" onclick={handleCreateOfficialHub}>
                + Criar Hub Oficial
              </button>
            </div>

            <div class="server-admin-list">
              {#each appState.servers as srv}
                <div class="admin-srv-row">
                  <div class="srv-left">
                    <span class="srv-avatar">{srv.iconInitials || 'LQ'}</span>
                    <div>
                      <span class="srv-name">{srv.name}</span>
                      <span class="srv-meta">{srv.channels.length} canais • {srv.members?.length || 1} membros</span>
                    </div>
                  </div>
                  <span class="srv-tag">Ativo</span>
                </div>
              {/each}
            </div>
          </div>
        {/if}
      </div>

      <!-- FOOTER -->
      <footer class="admin-footer">
        <span class="footer-note">Painel de Controle Restrito • Loqui Root Engine v2.4</span>
        <button type="button" class="footer-close-btn" onclick={() => appState.closeAdminPanel()}>
          Fechar
        </button>
      </footer>
    </div>
  </div>
{/if}

<style>
  .admin-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.82);
    backdrop-filter: blur(8px);
    z-index: 10000;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 24px;
  }

  .admin-modal-card {
    background: #0b0f15;
    border: 1px solid rgba(16, 185, 129, 0.3);
    border-radius: 16px;
    width: 100%;
    max-width: 780px;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    box-shadow: 0 25px 70px rgba(0, 0, 0, 0.9), 0 0 30px rgba(16, 185, 129, 0.15);
    outline: none;
  }

  .admin-header {
    background: linear-gradient(90deg, rgba(16, 185, 129, 0.12), transparent);
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    padding: 18px 24px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .admin-header-left {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .crown-badge {
    font-size: 1.8rem;
  }

  .admin-title {
    font-size: 1.1rem;
    font-weight: 800;
    color: #f8fafc;
    margin: 0;
  }

  .admin-subtitle {
    font-size: 0.72rem;
    color: #10b981;
    font-weight: 600;
  }

  .admin-close-btn {
    background: transparent;
    border: none;
    color: #64748b;
    font-size: 1.1rem;
    cursor: pointer;
    padding: 4px 8px;
    border-radius: 4px;
    transition: all 0.2s;
  }

  .admin-close-btn:hover {
    color: #fff;
    background: rgba(255, 255, 255, 0.05);
  }

  .admin-toast-banner {
    background: rgba(16, 185, 129, 0.2);
    border-bottom: 1px solid #10b981;
    color: #34d399;
    padding: 8px 24px;
    font-size: 0.78rem;
    font-weight: 700;
    animation: fadeIn 0.2s ease;
  }

  /* TABS */
  .admin-tabs-nav {
    display: flex;
    background: #07090e;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
    padding: 0 16px;
    gap: 6px;
  }

  .admin-tab-btn {
    background: transparent;
    border: none;
    border-bottom: 2px solid transparent;
    color: #94a3b8;
    padding: 12px 14px;
    font-size: 0.78rem;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.2s;
  }

  .admin-tab-btn:hover {
    color: #f8fafc;
  }

  .admin-tab-btn.active {
    color: #10b981;
    border-bottom-color: #10b981;
  }

  /* CORPO */
  .admin-body-area {
    padding: 24px;
    min-height: 320px;
    overflow-y: auto;
  }

  .admin-card-section {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .sec-title {
    font-size: 0.95rem;
    font-weight: 800;
    color: #f1f5f9;
    margin: 0;
  }

  .sec-desc {
    font-size: 0.75rem;
    color: #64748b;
    margin: 0;
  }

  .current-balance-display {
    display: flex;
    gap: 16px;
  }

  .bal-pill {
    background: #070a0f;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 10px;
    padding: 12px 16px;
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .bal-label {
    font-size: 0.75rem;
    color: #94a3b8;
  }

  .bal-val {
    font-size: 0.95rem;
    font-weight: 900;
    color: #34d399;
  }

  .quick-injection-grid {
    display: flex;
    flex-direction: column;
    gap: 14px;
    background: #070a0f;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 12px;
    padding: 16px;
  }

  .subhead {
    font-size: 0.72rem;
    font-weight: 700;
    color: #64748b;
    margin-bottom: 8px;
    display: block;
  }

  .btn-group-row {
    display: flex;
    gap: 10px;
  }

  .inject-btn {
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.1);
    color: #f1f5f9;
    padding: 8px 14px;
    border-radius: 8px;
    font-size: 0.75rem;
    font-weight: 800;
    cursor: pointer;
    transition: all 0.2s;
  }

  .inject-btn:hover {
    background: #10b981;
    color: #042f22;
    border-color: #10b981;
  }

  .inject-btn.highlight {
    border-color: rgba(16, 185, 129, 0.5);
    color: #34d399;
  }

  /* BROADCAST */
  .broadcast-composer {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .broadcast-textarea {
    background: #070a0f;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 8px;
    padding: 12px;
    color: #f1f5f9;
    font-size: 0.8rem;
    outline: none;
    resize: none;
  }

  .broadcast-textarea:focus {
    border-color: #10b981;
  }

  .broadcast-actions {
    display: flex;
    gap: 10px;
  }

  .broadcast-send-btn {
    background: #10b981;
    color: #042f22;
    border: none;
    border-radius: 8px;
    padding: 10px 16px;
    font-size: 0.78rem;
    font-weight: 800;
    cursor: pointer;
    transition: all 0.2s;
  }

  .broadcast-send-btn:hover {
    background: #34d399;
  }

  .broadcast-clear-btn {
    background: rgba(239, 68, 68, 0.15);
    border: 1px solid rgba(239, 68, 68, 0.3);
    color: #f87171;
    border-radius: 8px;
    padding: 10px 14px;
    font-size: 0.78rem;
    font-weight: 700;
    cursor: pointer;
  }

  .active-broadcast-preview {
    background: rgba(16, 185, 129, 0.1);
    border: 1px solid rgba(16, 185, 129, 0.3);
    border-radius: 8px;
    padding: 12px;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .preview-badge {
    font-size: 0.65rem;
    font-weight: 800;
    color: #10b981;
  }

  .preview-text {
    font-size: 0.82rem;
    color: #f1f5f9;
  }

  /* INFRA */
  .infra-nodes-list {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .node-card {
    background: #070a0f;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 10px;
    padding: 14px 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .node-card.active {
    border-color: rgba(16, 185, 129, 0.4);
    background: rgba(16, 185, 129, 0.04);
  }

  .node-info {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .status-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
  }

  .status-dot.online {
    background: #10b981;
    box-shadow: 0 0 8px #10b981;
  }

  .status-dot.standby {
    background: #64748b;
  }

  .node-name {
    display: block;
    font-size: 0.85rem;
    font-weight: 700;
    color: #f1f5f9;
  }

  .node-host {
    display: block;
    font-size: 0.68rem;
    color: #64748b;
  }

  .node-metrics {
    display: flex;
    gap: 8px;
  }

  .metric-pill {
    background: rgba(255, 255, 255, 0.04);
    border-radius: 6px;
    padding: 4px 8px;
    font-size: 0.7rem;
    font-weight: 700;
    color: #94a3b8;
  }

  .metric-pill.ping {
    color: #34d399;
  }

  .metric-pill.loss {
    color: #38bdf8;
  }

  .metric-pill.role {
    background: rgba(16, 185, 129, 0.15);
    color: #34d399;
  }

  /* SERVERS */
  .sec-header-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .create-hub-btn {
    background: #10b981;
    color: #042f22;
    border: none;
    border-radius: 6px;
    padding: 6px 12px;
    font-size: 0.72rem;
    font-weight: 800;
    cursor: pointer;
  }

  .server-admin-list {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .admin-srv-row {
    background: #070a0f;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 8px;
    padding: 10px 14px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .srv-left {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .srv-avatar {
    width: 32px;
    height: 32px;
    background: rgba(16, 185, 129, 0.2);
    color: #34d399;
    font-size: 0.75rem;
    font-weight: 800;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 8px;
  }

  .srv-name {
    display: block;
    font-size: 0.82rem;
    font-weight: 700;
    color: #f1f5f9;
  }

  .srv-meta {
    display: block;
    font-size: 0.68rem;
    color: #64748b;
  }

  .srv-tag {
    background: rgba(16, 185, 129, 0.15);
    color: #34d399;
    font-size: 0.65rem;
    font-weight: 700;
    padding: 3px 8px;
    border-radius: 4px;
  }

  /* FOOTER */
  .admin-footer {
    border-top: 1px solid rgba(255, 255, 255, 0.08);
    padding: 14px 24px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #070a0f;
  }

  .footer-note {
    font-size: 0.7rem;
    color: #475569;
  }

  .footer-close-btn {
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.1);
    color: #f1f5f9;
    padding: 6px 16px;
    border-radius: 6px;
    font-size: 0.75rem;
    font-weight: 700;
    cursor: pointer;
  }

  .footer-close-btn:hover {
    background: rgba(255, 255, 255, 0.12);
  }
</style>
