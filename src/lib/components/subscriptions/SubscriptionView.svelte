<script lang="ts">
  import { appState } from '../../services/app-state.svelte';

  type BillingCycle = 'monthly' | 'yearly';
  let billingCycle = $state<BillingCycle>('monthly');

  function handleToggleSubscription() {
    appState.toggleSpeedSubscription();
  }
</script>

<div class="subscription-container">
  <!-- Hero Section -->
  <header class="sub-hero">
    <div class="hero-badge">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
        <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2" />
      </svg>
      <span>O PLANO DEFINITIVO PARA GAMERS</span>
    </div>
    <h1 class="hero-title">Loqui Speed</h1>
    <p class="hero-subtitle">
      Sem múltiplos planos confusos. Um único plano com todos os superpoderes desbloqueados: mais
      links no perfil, áudio de estúdio, transmissão 4K e uploads massivos.
    </p>

    <!-- Toggle Mensal / Anual -->
    <div class="cycle-toggle-wrapper">
      <button
        class="cycle-btn"
        class:active={billingCycle === 'monthly'}
        onclick={() => (billingCycle = 'monthly')}
      >
        Mensal
      </button>
      <button
        class="cycle-btn"
        class:active={billingCycle === 'yearly'}
        onclick={() => (billingCycle = 'yearly')}
      >
        Anual
        <span class="discount-tag">Economize 20%</span>
      </button>
    </div>
  </header>

  <!-- Card Principal Loqui Speed -->
  <div class="speed-flagship-card">
    <div class="speed-glow-accent"></div>
    <div class="card-inner">
      <div class="speed-card-header">
        <div class="speed-title-wrap">
          <div class="speed-icon-box">
            <svg width="28" height="28" viewBox="0 0 24 24" fill="currentColor">
              <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2" />
            </svg>
          </div>
          <div>
            <h2 class="speed-name">Loqui Speed Pass</h2>
            <p class="speed-tag">Todos os benefícios em um único lugar.</p>
          </div>
        </div>

        <div class="pricing-badge">
          <div class="price-val">
            {billingCycle === 'monthly' ? 'R$ 19,90' : 'R$ 190,00'}
            <span class="price-cycle">/{billingCycle === 'monthly' ? 'mês' : 'ano'}</span>
          </div>
          {#if billingCycle === 'yearly'}
            <span class="savings-text">Equivale a R$ 15,83/mês</span>
          {/if}
        </div>
      </div>

      <!-- Botão de Ação -->
      <div class="action-row">
        <button
          class="speed-cta-btn"
          class:subscribed={appState.currentUser.isSpeedSubscriber}
          onclick={handleToggleSubscription}
        >
          {#if appState.currentUser.isSpeedSubscriber}
            ✓ Assinatura Speed Ativa (Clique para Cancelar Simulação)
          {:else}
            ⚡ Assinar Loqui Speed Agora
          {/if}
        </button>
        <span class="sub-guarantee">Sem fidelidade. Cancele com 1 clique a qualquer momento.</span>
      </div>

      <!-- Grade dos Super Benefícios -->
      <div class="speed-benefits-grid">
        <!-- 1. Destaque dos 6 Links -->
        <div class="benefit-card highlight">
          <div class="b-icon">🔗</div>
          <div class="b-texts">
            <h3 class="b-title">Até 6 Links no Perfil (Dobro do Gratuito!)</h3>
            <p class="b-desc">
              Exiba todas as suas redes no perfil: Steam, Twitch, YouTube, Kick, Faceit, X/Twitter e
              links customizados.
            </p>
          </div>
        </div>

        <!-- 2. Áudio Master 512 kbps -->
        <div class="benefit-card">
          <div class="b-icon">🎧</div>
          <div class="b-texts">
            <h3 class="b-title">Áudio Master a 512 kbps</h3>
            <p class="b-desc">
              Codec Opus em taxa de estúdio sem compressão destrutiva. Ouça cada passo no
              CS2/Valorant com nitidez absoluta.
            </p>
          </div>
        </div>

        <!-- 3. Streaming 4K 60 FPS com AV1 -->
        <div class="benefit-card">
          <div class="b-icon">📺</div>
          <div class="b-texts">
            <h3 class="b-title">Transmissão 4K a 60 FPS</h3>
            <p class="b-desc">
              Codec AV1 acelerado pela GPU. Transmita suas partidas sem perder nenhum quadro de FPS
              no jogo.
            </p>
          </div>
        </div>

        <!-- 4. Uploads de até 2 GB -->
        <div class="benefit-card">
          <div class="b-icon">📁</div>
          <div class="b-texts">
            <h3 class="b-title">Uploads de até 2 GB por Arquivo</h3>
            <p class="b-desc">
              Compartilhe vídeos completos de partidas, replays, mods e gravações pesadas sem
              precisar compactar.
            </p>
          </div>
        </div>

        <!-- 5. Gravação Instantânea de Clipes -->
        <div class="benefit-card">
          <div class="b-icon">🎬</div>
          <div class="b-texts">
            <h3 class="b-title">Gravação de Clipes em Nuvem</h3>
            <p class="b-desc">
              Buffer de gravação de 60 segundos com um atalho de tecla. Salve suas jogadas épicas na
              hora.
            </p>
          </div>
        </div>

        <!-- 6. 2 Boosts de Servidor + Badge Speed -->
        <div class="benefit-card">
          <div class="b-icon">💎</div>
          <div class="b-texts">
            <h3 class="b-title">2 Impulsos de Servidor + Insígnia Dourada</h3>
            <p class="b-desc">
              Ajude a turbinar seu clã ou servidor de amigos e receba a insígnia animada de apoiador
              Speed no perfil.
            </p>
          </div>
        </div>
      </div>
    </div>
  </div>

  <!-- Tabela Comparativa: Normal vs Loqui Speed -->
  <section class="comparison-section">
    <h2 class="comp-table-title">Comparativo: Normal vs Loqui Speed</h2>

    <div class="comparison-table">
      <div class="table-row table-header">
        <span class="cell-feature">Recurso</span>
        <span class="cell-normal">Plano Normal (Gratuito)</span>
        <span class="cell-speed">Loqui Speed ⚡</span>
      </div>

      <div class="table-row">
        <span class="cell-feature">Espaços para Links no Perfil</span>
        <span class="cell-normal">3 Links</span>
        <span class="cell-speed bold-green">6 Links Sociais 🔥</span>
      </div>

      <div class="table-row">
        <span class="cell-feature">Qualidade de Áudio da Voz</span>
        <span class="cell-normal">96 kbps (Padrão)</span>
        <span class="cell-speed bold-green">Até 512 kbps (Studio Master)</span>
      </div>

      <div class="table-row">
        <span class="cell-feature">Transmissão de Tela</span>
        <span class="cell-normal">720p 30 FPS</span>
        <span class="cell-speed bold-green">Até 4K 60 FPS (AV1 Zero Lag)</span>
      </div>

      <div class="table-row">
        <span class="cell-feature">Limite de Envio de Arquivos</span>
        <span class="cell-normal">10 MB</span>
        <span class="cell-speed bold-green">2 GB (200x maior)</span>
      </div>

      <div class="table-row">
        <span class="cell-feature">Consumo de Memória do App</span>
        <span class="cell-normal">~38 MB de RAM</span>
        <span class="cell-speed bold-green">~38 MB de RAM (Igual)</span>
      </div>

      <div class="table-row">
        <span class="cell-feature">Impulsos de Servidor (Boosts)</span>
        <span class="cell-normal">—</span>
        <span class="cell-speed bold-green">2 Impulsos Todo Mês</span>
      </div>

      <div class="table-row">
        <span class="cell-feature">Badge Exclusivo no Perfil</span>
        <span class="cell-normal">—</span>
        <span class="cell-speed bold-green">Badge Dourado Loqui Speed</span>
      </div>
    </div>
  </section>
</div>

<style>
  .subscription-container {
    flex: 1;
    background-color: var(--bg-chat, #101115);
    overflow-y: auto;
    padding: 40px 24px 60px 24px;
    display: flex;
    flex-direction: column;
    align-items: center;
    color: var(--text-primary, #f3f4f6);
  }

  .sub-hero {
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    max-width: 720px;
    margin-bottom: 32px;
  }

  .hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background-color: rgba(16, 185, 129, 0.12);
    border: 1px solid rgba(16, 185, 129, 0.3);
    color: #10b981;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.05em;
    padding: 4px 12px;
    border-radius: 9999px;
    margin-bottom: 14px;
  }

  .hero-title {
    font-size: 38px;
    font-weight: 900;
    color: #ffffff;
    margin: 0 0 10px 0;
    line-height: 1.2;
    background: linear-gradient(135deg, #ffffff 0%, #10b981 100%);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
  }

  .hero-subtitle {
    font-size: 15px;
    color: var(--text-muted, #9ca3af);
    line-height: 1.5;
    margin: 0 0 20px 0;
  }

  /* TOGGLE MENSAL / ANUAL */
  .cycle-toggle-wrapper {
    display: flex;
    background-color: var(--bg-card, #1a1c23);
    border: 1px solid var(--border-subtle, #282c37);
    padding: 4px;
    border-radius: 10px;
  }

  .cycle-btn {
    background: transparent;
    border: none;
    color: var(--text-muted, #9ca3af);
    font-size: 14px;
    font-weight: 600;
    padding: 8px 18px;
    border-radius: 7px;
    cursor: pointer;
    display: flex;
    align-items: center;
    gap: 8px;
    transition: all 0.15s ease;
  }

  .cycle-btn.active {
    background-color: #2e3444;
    color: #ffffff;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
  }

  .discount-tag {
    background-color: #10b981;
    color: #ffffff;
    font-size: 10px;
    font-weight: 700;
    padding: 2px 6px;
    border-radius: 4px;
  }

  /* CARD FLAGSHIP DO SPEED */
  .speed-flagship-card {
    max-width: 900px;
    width: 100%;
    background: linear-gradient(145deg, #181b22 0%, #101318 100%);
    border: 2px solid #10b981;
    border-radius: 20px;
    position: relative;
    box-shadow: 0 10px 40px rgba(16, 185, 129, 0.15);
    overflow: hidden;
    margin-bottom: 48px;
  }

  .speed-glow-accent {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 4px;
    background: linear-gradient(90deg, #34d399, #10b981, #059669);
  }

  .card-inner {
    padding: 32px;
  }

  .speed-card-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 24px;
    flex-wrap: wrap;
    gap: 16px;
  }

  .speed-title-wrap {
    display: flex;
    align-items: center;
    gap: 16px;
  }

  .speed-icon-box {
    width: 52px;
    height: 52px;
    background: linear-gradient(135deg, #10b981, #059669);
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #ffffff;
    box-shadow: 0 4px 16px rgba(16, 185, 129, 0.4);
  }

  .speed-name {
    font-size: 24px;
    font-weight: 800;
    color: #ffffff;
    margin: 0;
  }

  .speed-tag {
    font-size: 13px;
    color: var(--text-muted, #9ca3af);
    margin: 2px 0 0 0;
  }

  .pricing-badge {
    text-align: right;
  }

  .price-val {
    font-size: 32px;
    font-weight: 900;
    color: #10b981;
  }

  .price-cycle {
    font-size: 14px;
    color: var(--text-muted, #9ca3af);
    font-weight: 500;
  }

  .savings-text {
    display: block;
    font-size: 12px;
    font-weight: 600;
    color: #34d399;
  }

  .action-row {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8px;
    margin-bottom: 32px;
  }

  .speed-cta-btn {
    width: 100%;
    background: linear-gradient(135deg, #10b981 0%, #059669 100%);
    color: #ffffff;
    border: none;
    font-size: 16px;
    font-weight: 800;
    padding: 16px;
    border-radius: 10px;
    cursor: pointer;
    box-shadow: 0 6px 20px rgba(16, 185, 129, 0.35);
    transition:
      transform 0.15s ease,
      filter 0.15s ease;
  }

  .speed-cta-btn:hover {
    transform: translateY(-2px);
    filter: brightness(1.1);
  }

  .speed-cta-btn.subscribed {
    background: #22c55e;
  }

  .sub-guarantee {
    font-size: 12px;
    color: var(--text-muted, #9ca3af);
  }

  /* BENEFÍCIOS GRID */
  .speed-benefits-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 16px;
  }

  .benefit-card {
    background-color: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 12px;
    padding: 16px;
    display: flex;
    gap: 14px;
    align-items: flex-start;
    transition:
      background-color 0.15s ease,
      border-color 0.15s ease;
  }

  .benefit-card:hover {
    background-color: rgba(255, 255, 255, 0.06);
    border-color: rgba(16, 185, 129, 0.3);
  }

  .benefit-card.highlight {
    background: rgba(16, 185, 129, 0.08);
    border: 1px solid rgba(16, 185, 129, 0.3);
  }

  .b-icon {
    font-size: 24px;
    flex-shrink: 0;
  }

  .b-texts {
    display: flex;
    flex-direction: column;
    gap: 3px;
  }

  .b-title {
    font-size: 14px;
    font-weight: 700;
    color: #ffffff;
    margin: 0;
  }

  .b-desc {
    font-size: 12px;
    color: var(--text-muted, #9ca3af);
    line-height: 1.4;
    margin: 0;
  }

  /* TABELA COMPARATIVA */
  .comparison-section {
    max-width: 900px;
    width: 100%;
  }

  .comp-table-title {
    font-size: 20px;
    font-weight: 700;
    color: #ffffff;
    margin: 0 0 16px 0;
    text-align: center;
  }

  .comparison-table {
    background-color: var(--bg-card, #1a1c23);
    border: 1px solid var(--border-subtle, #282c37);
    border-radius: 14px;
    overflow: hidden;
  }

  .table-row {
    display: grid;
    grid-template-columns: 2fr 1.5fr 1.5fr;
    padding: 14px 20px;
    border-bottom: 1px solid var(--border-subtle, #282c37);
    font-size: 13px;
    align-items: center;
  }

  .table-row:last-child {
    border-bottom: none;
  }

  .table-header {
    background-color: rgba(0, 0, 0, 0.2);
    font-weight: 700;
    color: #ffffff;
    font-size: 12px;
    text-transform: uppercase;
    letter-spacing: 0.05em;
  }

  .cell-feature {
    color: #f3f4f6;
    font-weight: 600;
  }

  .cell-normal {
    color: var(--text-muted, #9ca3af);
  }

  .cell-speed {
    color: #ffffff;
  }

  .bold-green {
    color: #10b981;
    font-weight: 700;
  }
</style>
