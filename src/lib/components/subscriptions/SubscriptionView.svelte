<script lang="ts">
  import { appState } from '../../services/app-state.svelte';

  type BillingCycle = 'monthly' | 'yearly';
  let billingCycle = $state<BillingCycle>('monthly');
  let selectedTier = $state<string | null>(null);

  const tiers = [
    {
      id: 'gamer',
      name: 'Loqui Gamer',
      tagline: 'O essencial para jogar sem limites e com personalização.',
      monthlyPrice: 'R$ 9,90',
      yearlyPrice: 'R$ 99,00',
      yearlyDiscount: 'Economize 17%',
      colorGradient: 'linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%)',
      accentColor: '#3b82f6',
      badge: 'Básico',
      features: [
        '🎧 Áudio HD a 128 kbps (Codec Opus puro)',
        '📁 Uploads de arquivos de até 50 MB',
        '🎨 Emojis e figurinhas globais em qualquer servidor',
        '🎖️ Badge "Gamer" exclusivo no seu perfil',
        '💬 Mensagens longas de até 4.000 caracteres',
      ],
    },
    {
      id: 'pro',
      name: 'Loqui Pro',
      tagline: 'Máxima performance, transmissão 1080p60 e prioridade nos servidores.',
      monthlyPrice: 'R$ 24,90',
      yearlyPrice: 'R$ 239,00',
      yearlyDiscount: 'Economize 20%',
      colorGradient: 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
      accentColor: '#10b981',
      badge: 'Mais Popular',
      popular: true,
      features: [
        '🚀 Áudio Ultra HD a 384 kbps (Qualidade de Estúdio)',
        '📺 Streaming de tela 1080p a 60 FPS (Zero perda de FPS)',
        '📁 Uploads gigantes de até 500 MB',
        '⚡ Prioridade de Rota de Voz (Menor ping nos jogos)',
        '💎 2 Impulsos de Servidor (Server Boosts) inclusos',
        '🎙️ Soundboard ilimitado em todas as salas',
        '✨ Badge brilhante "Pro Supporter" + Banners customizados',
      ],
    },
    {
      id: 'elite',
      name: 'Loqui Elite',
      tagline: 'Para líderes de Squad, streamers e equipes competitivas de eSports.',
      monthlyPrice: 'R$ 49,90',
      yearlyPrice: 'R$ 479,00',
      yearlyDiscount: 'Economize 20%',
      colorGradient: 'linear-gradient(135deg, #8b5cf6 0%, #6d28d9 100%)',
      accentColor: '#8b5cf6',
      badge: 'Para Clãs & Times',
      features: [
        '👑 Tudo do plano Pro incluso',
        '🔴 Streaming 4K 60 FPS com Codec AV1 de Alta Eficiência',
        '📦 Uploads ultra-pesados de até 2 GB por arquivo',
        '🎬 Gravação instantânea de clipes em nuvem (estilo ShadowPlay)',
        '🏰 5 Impulsos de Servidor + URL personalizada (loqui.gg/clan)',
        '⭐ Áudio Master a 512 kbps para salas de campeonato',
        '🔥 Badge Dourado "Elite Founder" + Avatar e Banner animados',
      ],
    },
  ];

  function handleSubscribe(tierId: string) {
    selectedTier = tierId;
    alert(
      `Parabéns! Você selecionou o plano ${tierId.toUpperCase()} (${billingCycle === 'monthly' ? 'Mensal' : 'Anual'}). Em breve o checkout seguro estará disponível!`,
    );
  }
</script>

<div class="subscription-container">
  <!-- Hero Banner -->
  <header class="sub-hero">
    <div class="hero-badge">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
        <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2" />
      </svg>
      <span>EXPERIÊNCIA GAMER DEFINITIVA</span>
    </div>
    <h1 class="hero-title">Evolua sua comunicação com o Loqui</h1>
    <p class="hero-subtitle">
      Qualidade de áudio de estúdio, transmissão em 60 FPS sem perda de desempenho no seu jogo e
      recursos exclusivos para o seu esquadrão.
    </p>

    <!-- Seletor Mensal / Anual -->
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
        <span class="discount-tag">Economize até 20%</span>
      </button>
    </div>
  </header>

  <!-- Grade dos 3 Planos -->
  <div class="tiers-grid">
    {#each tiers as tier (tier.id)}
      <div class="tier-card" class:popular={tier.popular}>
        {#if tier.badge}
          <div class="tier-top-badge" style={`background: ${tier.colorGradient}`}>
            {tier.badge}
          </div>
        {/if}

        <div class="card-header">
          <h2 class="tier-name">{tier.name}</h2>
          <p class="tier-tagline">{tier.tagline}</p>
          <div class="price-box">
            <span class="price-val">
              {billingCycle === 'monthly' ? tier.monthlyPrice : tier.yearlyPrice}
            </span>
            <span class="price-cycle">
              /{billingCycle === 'monthly' ? 'mês' : 'ano'}
            </span>
          </div>
          {#if billingCycle === 'yearly'}
            <span class="savings-text">{tier.yearlyDiscount}</span>
          {/if}
        </div>

        <button
          class="subscribe-btn"
          style={`background: ${tier.colorGradient}`}
          onclick={() => handleSubscribe(tier.id)}
        >
          Assinar {tier.name}
        </button>

        <div class="features-list">
          <span class="features-header">VANTAGENS INCLUSAS:</span>
          {#each tier.features as feature}
            <div class="feature-item">
              <span class="feature-text">{feature}</span>
            </div>
          {/each}
        </div>
      </div>
    {/each}
  </div>

  <!-- Comparativo Rápido com Discord -->
  <section class="comparison-banner">
    <div class="comp-col">
      <span class="comp-label">Discord Nitro</span>
      <span class="comp-desc">
        App pesado (+800MB RAM), queda de FPS em tela cheia e limites em uploads.
      </span>
    </div>
    <div class="comp-vs">VS</div>
    <div class="comp-col highlight">
      <span class="comp-label">Loqui Pro</span>
      <span class="comp-desc">
        App ultra-leve (~38MB RAM), 0% de impacto na GPU e servidores de voz de alta prioridade.
      </span>
    </div>
  </section>
</div>

<style>
  .subscription-container {
    flex: 1;
    background-color: var(--bg-chat, #101115);
    overflow-y: auto;
    padding: 40px 24px;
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
    max-width: 680px;
    margin-bottom: 40px;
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
    margin-bottom: 16px;
  }

  .hero-title {
    font-size: 32px;
    font-weight: 800;
    color: #ffffff;
    margin: 0 0 12px 0;
    line-height: 1.2;
  }

  .hero-subtitle {
    font-size: 15px;
    color: var(--text-muted, #9ca3af);
    line-height: 1.5;
    margin: 0 0 24px 0;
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

  /* GRID DOS 3 PLANOS */
  .tiers-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 20px;
    max-width: 1040px;
    width: 100%;
    margin-bottom: 40px;
  }

  .tier-card {
    background-color: var(--bg-card, #1a1c23);
    border: 1px solid var(--border-subtle, #282c37);
    border-radius: 14px;
    padding: 28px 24px;
    display: flex;
    flex-direction: column;
    position: relative;
    transition:
      transform 0.2s ease,
      border-color 0.2s ease,
      box-shadow 0.2s ease;
  }

  .tier-card:hover {
    transform: translateY(-4px);
    border-color: #4b5563;
    box-shadow: 0 12px 24px rgba(0, 0, 0, 0.4);
  }

  .tier-card.popular {
    border: 2px solid #10b981;
    box-shadow: 0 0 24px rgba(16, 185, 129, 0.15);
  }

  .tier-top-badge {
    position: absolute;
    top: -12px;
    left: 50%;
    transform: translateX(-50%);
    color: #ffffff;
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    padding: 3px 12px;
    border-radius: 9999px;
  }

  .card-header {
    margin-bottom: 20px;
  }

  .tier-name {
    font-size: 20px;
    font-weight: 700;
    color: #ffffff;
    margin: 0 0 6px 0;
  }

  .tier-tagline {
    font-size: 12px;
    color: var(--text-muted, #9ca3af);
    min-height: 36px;
    margin: 0 0 16px 0;
    line-height: 1.4;
  }

  .price-box {
    display: flex;
    align-items: baseline;
    gap: 4px;
  }

  .price-val {
    font-size: 28px;
    font-weight: 800;
    color: #ffffff;
  }

  .price-cycle {
    font-size: 14px;
    color: var(--text-muted, #9ca3af);
  }

  .savings-text {
    display: block;
    font-size: 11px;
    font-weight: 600;
    color: #10b981;
    margin-top: 4px;
  }

  .subscribe-btn {
    width: 100%;
    color: #ffffff;
    border: none;
    font-size: 14px;
    font-weight: 700;
    padding: 12px;
    border-radius: 8px;
    cursor: pointer;
    margin-bottom: 24px;
    transition:
      opacity 0.15s ease,
      filter 0.15s ease;
  }

  .subscribe-btn:hover {
    filter: brightness(1.1);
  }

  .features-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .features-header {
    font-size: 11px;
    font-weight: 700;
    color: var(--text-muted, #9ca3af);
    letter-spacing: 0.05em;
    margin-bottom: 4px;
  }

  .feature-item {
    display: flex;
    align-items: flex-start;
    gap: 8px;
    font-size: 13px;
    line-height: 1.4;
    color: #e5e7eb;
  }

  /* COMPARATIVO */
  .comparison-banner {
    max-width: 800px;
    width: 100%;
    background-color: var(--bg-card, #1a1c23);
    border: 1px solid var(--border-subtle, #282c37);
    border-radius: 12px;
    padding: 20px 24px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 20px;
  }

  .comp-col {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .comp-label {
    font-size: 15px;
    font-weight: 700;
    color: #9ca3af;
  }

  .comp-col.highlight .comp-label {
    color: #10b981;
  }

  .comp-desc {
    font-size: 12px;
    color: var(--text-muted, #9ca3af);
    line-height: 1.4;
  }

  .comp-vs {
    font-size: 14px;
    font-weight: 800;
    color: #4b5563;
    padding: 0 10px;
  }
</style>
