<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import LoquiLogo from '../common/LoquiLogo.svelte';
  import ZipGem from '../common/ZipGem.svelte';
  import { APP_ICONS } from '../../domain/models/app-icons';

  type BillingCycle = 'monthly' | 'semiannual' | 'annual';
  let billingCycle = $state<BillingCycle>('monthly');
  let activeSpeedTab = $state<'home' | 'plans' | 'perks' | 'compare'>('home');

  function handleSubscribe(tier: 'speed' | 'speed_pro') {
    appState.toggleSpeedSubscription(tier);
  }

  function scrollToSection(id: string) {
    const el = document.getElementById(id);
    if (el) {
      el.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }

  // Preços estruturados por ciclo de faturamento
  const PRICING = {
    speed: {
      monthly: { price: '9,90', period: 'mês', total: 'R$ 9,90', perMonth: 'R$ 9,90/mês', discount: '' },
      semiannual: { price: '49,90', period: '6 meses', total: 'R$ 49,90 cobrado a cada 6 meses', perMonth: 'R$ 8,31/mês', discount: 'Economize 16%' },
      annual: { price: '89,90', period: 'ano', total: 'R$ 89,90 cobrado anualmente', perMonth: 'R$ 7,49/mês', discount: 'Economize 25%' },
    },
    speed_pro: {
      monthly: { price: '24,90', period: 'mês', total: 'R$ 24,90', perMonth: 'R$ 24,90/mês', discount: '' },
      semiannual: { price: '124,90', period: '6 meses', total: 'R$ 124,90 cobrado a cada 6 meses', perMonth: 'R$ 20,81/mês', discount: 'Economize 17%' },
      annual: { price: '229,90', period: 'ano', total: 'R$ 229,90 cobrado anualmente', perMonth: 'R$ 19,15/mês', discount: 'Economize 23%' },
    },
  };

  // Modal de Presente (Gift Speed)
  let isGiftModalOpen = $state(false);
  let giftSelectedTier = $state<'speed' | 'speed_pro'>('speed_pro');
  let giftSelectedCycle = $state<BillingCycle>('monthly');
  let giftRecipient = $state('');
  let giftSuccess = $state(false);

  function handleSendGift() {
    if (!giftRecipient.trim()) return;
    giftSuccess = true;
    setTimeout(() => {
      giftSuccess = false;
      isGiftModalOpen = false;
      giftRecipient = '';
    }, 2500);
  }
</script>

<div class="subscription-page">
  <!-- Sub-navegação Superior Loqui Speed -->
  <nav class="speed-subnav-bar">
    <div class="subnav-left">
      <div class="subnav-logo">
        <LoquiLogo size={24} glow={true} />
        <span class="subnav-brand-text">LOQUI SPEED</span>
      </div>
      <div class="subnav-tabs">
        <button
          class="subnav-tab-btn"
          class:active={activeSpeedTab === 'home'}
          onclick={() => {
            activeSpeedTab = 'home';
            scrollToSection('speed-hero-banner');
          }}
        >
          Início
        </button>
        <button
          class="subnav-tab-btn"
          class:active={activeSpeedTab === 'plans'}
          onclick={() => {
            activeSpeedTab = 'plans';
            scrollToSection('plans-cards-section');
          }}
        >
          Planos
        </button>
        <button
          class="subnav-tab-btn"
          class:active={activeSpeedTab === 'perks'}
          onclick={() => {
            activeSpeedTab = 'perks';
            scrollToSection('speed-features-section');
          }}
        >
          Vantagens
        </button>
        <button
          class="subnav-tab-btn"
          class:active={activeSpeedTab === 'compare'}
          onclick={() => {
            activeSpeedTab = 'compare';
            scrollToSection('comparison-section');
          }}
        >
          Comparar
        </button>
      </div>
    </div>

    <div class="subnav-right">
      <button
        class="subnav-app-icons-btn"
        title="Personalizar Ícone do App"
        onclick={() => appState.toggleAppIconDrawer(true)}
      >
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <rect x="3" y="3" width="7" height="7" rx="1.5" />
          <rect x="14" y="3" width="7" height="7" rx="1.5" />
          <rect x="14" y="14" width="7" height="7" rx="1.5" />
          <rect x="3" y="14" width="7" height="7" rx="1.5" />
        </svg>
        <span>Ícones do Loqui</span>
      </button>

      <button class="subnav-gift-btn" onclick={() => (isGiftModalOpen = true)}>
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <polyline points="20 12 20 22 4 22 4 12" />
          <rect x="2" y="7" width="20" height="5" />
          <line x1="12" y1="22" x2="12" y2="7" />
          <path d="M12 7H7.5a2.5 2.5 0 0 1 0-5C11 2 12 7 12 7z" />
          <path d="M12 7h4.5a2.5 2.5 0 0 0 0-5C13 2 12 7 12 7z" />
        </svg>
        <span>Presentear Amigo</span>
      </button>
    </div>
  </nav>

  <!-- 1. Hero Banner Oficial Loqui Speed -->
  <header id="speed-hero-banner" class="speed-hero-banner">
    <div class="hero-bg-shapes">
      <div class="shape shape-1"></div>
      <div class="shape shape-2"></div>
      <div class="shape shape-3"></div>
    </div>

    <div class="hero-content">
      <div class="hero-logo-row">
        <div class="hero-icon-squircle">
          <LoquiLogo size={48} glow={true} />
        </div>
        <div class="hero-brand-tags">
          <span class="hero-badge-pill">LOQUI SPEED</span>
          <span class="hero-subtag">POTÊNCIA GAMER DEFINITIVA</span>
        </div>
      </div>

      <h1 class="hero-main-title">ELEVANDO SEU JOGO AO LIMITE</h1>
      <p class="hero-pricing-subtitle">
        Áudio Studio 384kbps sem ruído, transmissão em 4K 60FPS, multiplicador de Zip e máxima personalização. Cancele quando quiser.
      </p>

      <!-- Botões de Ação Principais do Hero -->
      <div class="hero-action-buttons">
        <button class="primary-hero-btn" onclick={() => scrollToSection('plans-cards-section')}>
          <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor">
            <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2" />
          </svg>
          <span>Ver Planos & Assinar</span>
        </button>

        <button class="glass-hero-btn" onclick={() => (isGiftModalOpen = true)}>
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polyline points="20 12 20 22 4 22 4 12" />
            <rect x="2" y="7" width="20" height="5" />
            <line x1="12" y1="22" x2="12" y2="7" />
            <path d="M12 7H7.5a2.5 2.5 0 0 1 0-5C11 2 12 7 12 7z" />
            <path d="M12 7h4.5a2.5 2.5 0 0 0 0-5C13 2 12 7 12 7z" />
          </svg>
          <span>Presentear um Amigo</span>
        </button>
      </div>

      <!-- Seletor Triplo: Mensal / Semestral / Anual -->
      <div class="cycle-pill-toggle">
        <button
          class="cycle-pill-btn"
          class:active={billingCycle === 'monthly'}
          onclick={() => (billingCycle = 'monthly')}
        >
          Mensal
        </button>
        <button
          class="cycle-pill-btn"
          class:active={billingCycle === 'semiannual'}
          onclick={() => (billingCycle = 'semiannual')}
        >
          Semestral
          <span class="discount-badge">16% OFF</span>
        </button>
        <button
          class="cycle-pill-btn"
          class:active={billingCycle === 'annual'}
          onclick={() => (billingCycle = 'annual')}
        >
          Anual
          <span class="discount-badge best-val">25% OFF</span>
        </button>
      </div>
    </div>
  </header>

  <!-- 2. Cards dos Dois Planos Oficiais: SPEED e SPEED PRO -->
  <section id="plans-cards-section" class="plans-cards-section">
    <div class="cards-duo-wrapper">
      <!-- PLANO 1: SPEED (Básico / Essencial) -->
      <div class="plan-card speed-basic-card">
        <div class="plan-card-header">
          <div class="plan-brand">
            <div class="plan-logo-wrap">
              <LoquiLogo size={28} glow={false} />
            </div>
            <div class="plan-title-col">
              <span class="plan-brand-name">LOQUI SPEED</span>
              <span class="plan-brand-tier">ESSENCIAL</span>
            </div>
          </div>
          <span class="plan-badge-simple">INDIVIDUAL</span>
        </div>

        <div class="plan-price-block">
          <span class="currency-symbol">R$</span>
          <span class="price-number">{PRICING.speed[billingCycle].price}</span>
          <span class="price-cycle">/ {PRICING.speed[billingCycle].period}</span>
        </div>
        <p class="plan-sub-price-info">{PRICING.speed[billingCycle].perMonth}</p>

        <ul class="plan-features-list">
          <li>
            <svg class="feat-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
              <polyline points="20 6 9 17 4 12" />
            </svg>
            <span>Uploads ampliados para <strong>50 MB</strong></span>
          </li>
          <li>
            <svg class="feat-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
              <polyline points="20 6 9 17 4 12" />
            </svg>
            <span>Multiplicador de <strong>1.2x Zip</strong> em todas as Quests</span>
          </li>
          <li>
            <svg class="feat-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
              <polyline points="20 6 9 17 4 12" />
            </svg>
            <span>Super Reações e Emojis personalizados sem limites</span>
          </li>
          <li>
            <svg class="feat-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
              <polyline points="20 6 9 17 4 12" />
            </svg>
            <span>Emblema <strong>Speed Badge</strong> exclusivo no perfil</span>
          </li>
          <li>
            <svg class="feat-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
              <polyline points="20 6 9 17 4 12" />
            </svg>
            <span>Até <strong>3 Links sociais</strong> no perfil público</span>
          </li>
          <li>
            <svg class="feat-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
              <polyline points="20 6 9 17 4 12" />
            </svg>
            <span>Acesso a temas escuros exclusivos</span>
          </li>
        </ul>

        <div class="plan-card-footer">
          <button
            class="plan-subscribe-btn basic-btn"
            class:subscribed={appState.currentUser.speedTier === 'speed'}
            onclick={() => handleSubscribe('speed')}
          >
            {#if appState.currentUser.speedTier === 'speed'}
              ✓ Plano Ativo no seu Perfil
            {:else}
              Assinar Loqui Speed ({billingCycle === 'monthly' ? 'Mensal' : billingCycle === 'semiannual' ? 'Semestral' : 'Anual'})
            {/if}
          </button>
        </div>
      </div>

      <!-- PLANO 2: SPEED PRO (Destaque / Máxima Performance) -->
      <div class="plan-card speed-pro-card">
        <div class="popular-ribbon">MÁXIMA PERFORMANCE</div>

        <div class="plan-card-header">
          <div class="plan-brand">
            <div class="plan-logo-wrap pro-logo">
              <LoquiLogo size={28} glow={true} />
            </div>
            <div class="plan-title-col">
              <span class="plan-brand-name pro-gradient-text">LOQUI SPEED PRO</span>
              <span class="plan-brand-tier pro-tier-tag">ULTRA-HD & STREAMING</span>
            </div>
          </div>
          <span class="plan-badge-pro">COMPLETO</span>
        </div>

        <div class="plan-price-block">
          <span class="currency-symbol">R$</span>
          <span class="price-number">{PRICING.speed_pro[billingCycle].price}</span>
          <span class="price-cycle">/ {PRICING.speed_pro[billingCycle].period}</span>
        </div>
        <p class="plan-sub-price-info">{PRICING.speed_pro[billingCycle].perMonth}</p>

        <ul class="plan-features-list">
          <li>
            <svg class="feat-icon pro-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
              <polyline points="20 6 9 17 4 12" />
            </svg>
            <span>Uploads gigantes de até <strong>1 GB</strong> por arquivo</span>
          </li>
          <li>
            <svg class="feat-icon pro-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
              <polyline points="20 6 9 17 4 12" />
            </svg>
            <span>Streaming em <strong>4K a 60 FPS</strong> com zero impacto em jogos</span>
          </li>
          <li>
            <svg class="feat-icon pro-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
              <polyline points="20 6 9 17 4 12" />
            </svg>
            <span>Áudio Studio <strong>384 kbps</strong> com cancelamento de ruído por IA</span>
          </li>
          <li>
            <svg class="feat-icon pro-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
              <polyline points="20 6 9 17 4 12" />
            </svg>
            <span><strong>2 Impulsos de Servidor (Boosts)</strong> + 30% desc. adicionais</span>
          </li>
          <li>
            <svg class="feat-icon pro-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
              <polyline points="20 6 9 17 4 12" />
            </svg>
            <span>Até <strong>6 Links sociais</strong> no perfil (limite máximo)</span>
          </li>
          <li>
            <svg class="feat-icon pro-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
              <polyline points="20 6 9 17 4 12" />
            </svg>
            <span>Avatar animado, banner personalizado e molduras exclusivas</span>
          </li>
          <li>
            <svg class="feat-icon pro-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
              <polyline points="20 6 9 17 4 12" />
            </svg>
            <span>Acesso a todos os <strong>24 Ícones Oficiais do Loqui</strong></span>
          </li>
          <li>
            <svg class="feat-icon pro-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
              <polyline points="20 6 9 17 4 12" />
            </svg>
            <span>Mensagens longas de até <strong>4.000 caracteres</strong></span>
          </li>
        </ul>

        <div class="plan-card-footer">
          <button
            class="plan-subscribe-btn pro-btn"
            class:subscribed={appState.currentUser.speedTier === 'speed_pro'}
            onclick={() => handleSubscribe('speed_pro')}
          >
            {#if appState.currentUser.speedTier === 'speed_pro'}
              ✓ Plano Pro Ativo no seu Perfil
            {:else}
              Assinar Loqui Speed Pro ({billingCycle === 'monthly' ? 'Mensal' : billingCycle === 'semiannual' ? 'Semestral' : 'Anual'})
            {/if}
          </button>
        </div>
      </div>
    </div>
  </section>

  <!-- 3. Recursos Nativos e Exclusivos do Loqui Speed -->
  <section id="speed-features-section" class="speed-features-section">
    <div class="section-title-wrap">
      <span class="section-kicker">TECNOLOGIA & DESEMPENHO</span>
      <h2 class="speed-section-title">VANTAGENS EXCLUSIVAS DO LOQUI SPEED</h2>
      <p class="section-lead">Desenvolvido com foco obsessivo em leveza, latência zero e experiência gamer autêntica.</p>
    </div>

    <div class="features-quad-grid">
      <!-- Feature 1: Motor de Áudio Opus Studio -->
      <div class="feature-card">
        <div class="feature-visual-box audio-visual">
          <div class="audio-wave-bars">
            <span class="bar bar-1"></span>
            <span class="bar bar-2"></span>
            <span class="bar bar-3"></span>
            <span class="bar bar-4"></span>
            <span class="bar bar-5"></span>
          </div>
          <span class="feature-tag-badge">OPUS 384 KBPS</span>
        </div>
        <div class="feature-text-block">
          <h3>Áudio Studio & Cancelamento de Ruído</h3>
          <p>Comunicação cristalina de alta fidelidade que remove cliques mecânicos de teclado e ruídos de fundo com zero latência no seu jogo.</p>
        </div>
      </div>

      <!-- Feature 2: Transmissão 4K a 60 FPS -->
      <div class="feature-card">
        <div class="feature-visual-box stream-visual">
          <div class="stream-badge-cluster">
            <span class="stream-pill">4K ULTRA-HD</span>
            <span class="fps-pill">60 FPS FLUIDO</span>
          </div>
          <div class="stream-icon-center">
            <LoquiLogo size={36} glow={true} />
          </div>
        </div>
        <div class="feature-text-block">
          <h3>Transmissão em 4K 60FPS Sem Queda de Frames</h3>
          <p>Compartilhe sua tela e partidas com nitidez máxima sem sobrecarregar sua CPU ou placa de vídeo.</p>
        </div>
      </div>

      <!-- Feature 3: Multiplicador de Zip nas Missões -->
      <div class="feature-card">
        <div class="feature-visual-box zip-visual">
          <div class="zip-triplet-stage">
            <ZipGem size={32} glow={false} />
            <ZipGem size={46} glow={true} />
            <ZipGem size={32} glow={false} />
          </div>
          <span class="feature-tag-badge gem-tag">1.2x MULTIPLICADOR</span>
        </div>
        <div class="feature-text-block">
          <h3>Aceleração de Zip em Quests</h3>
          <p>Assinantes Speed acumulam Zip 20% mais rápido em todas as tarefas e missões da comunidade para resgatar decorações na Loja.</p>
        </div>
      </div>

      <!-- Feature 4: 24 Ícones Oficiais do Loqui -->
      <div class="feature-card">
        <div class="feature-visual-box icons-visual">
          <div class="icons-carousel-mini">
            {#each APP_ICONS.slice(0, 6) as ic (ic.id)}
              <div class="mini-squircle-icon {ic.extraClass || ''}" style={ic.bgStyle} title={ic.name}>
                <LoquiLogo size={18} color={ic.logoColor || '#ffffff'} glow={ic.glow || false} />
              </div>
            {/each}
          </div>
          <button class="open-drawer-action" onclick={() => appState.toggleAppIconDrawer(true)}>
            Ver todos os 24 ícones →
          </button>
        </div>
        <div class="feature-text-block">
          <h3>24 Ícones Oficiais de Aplicativo</h3>
          <p>Personalize a identidade do seu Loqui na barra de tarefas e no sistema com 24 variações de temas estilizados do nosso headset.</p>
        </div>
      </div>
    </div>
  </section>

  <!-- 4. Tabela Comparativa Detalhada (Speed vs Speed Pro) -->
  <section id="comparison-section" class="pick-plan-section">
    <div class="section-title-wrap">
      <span class="section-kicker">COMPARAÇÃO DIRETA</span>
      <h2 class="section-heading">ESCOLHA O PLANO IDEAL PARA SEU ESTILO</h2>
      <p class="section-lead">Transparência total em todos os recursos oferecidos pela Loqui Engine.</p>
    </div>

    <div class="comparison-matrix-card">
      <div class="matrix-header-row">
        <div class="matrix-col col-feature">
          <span class="col-title">Recurso / Benefício</span>
        </div>
        <div class="matrix-col col-basic">
          <div class="col-brand-header">
            <LoquiLogo size={22} />
            <div class="col-brand-titles">
              <span class="brand-text">LOQUI SPEED</span>
              <span class="sub-text">BÁSICO</span>
            </div>
          </div>
          <div class="col-price-tag">
            R$ {PRICING.speed[billingCycle].price} / {PRICING.speed[billingCycle].period}
          </div>
        </div>
        <div class="matrix-col col-pro active-pro-col">
          <div class="pro-ribbon-tag">MÁXIMA PERFORMANCE</div>
          <div class="col-brand-header">
            <LoquiLogo size={24} glow={true} />
            <div class="col-brand-titles">
              <span class="brand-text pro-text">LOQUI SPEED PRO</span>
            </div>
          </div>
          <div class="col-price-tag pro-price">
            R$ {PRICING.speed_pro[billingCycle].price} / {PRICING.speed_pro[billingCycle].period}
          </div>
        </div>
      </div>

      <div class="matrix-rows-list">
        <!-- 1. Limite de Upload -->
        <div class="matrix-row">
          <div class="cell cell-feat">Tamanho Máximo de Arquivos e Clipes</div>
          <div class="cell cell-basic">50 MB</div>
          <div class="cell cell-pro highlight-cell bold-val">1 GB</div>
        </div>

        <!-- 2. Qualidade de Streaming -->
        <div class="matrix-row">
          <div class="cell cell-feat">Compartilhamento de Tela & Streaming</div>
          <div class="cell cell-basic">720p / 30 FPS</div>
          <div class="cell cell-pro highlight-cell bold-val">4K / 60 FPS Ultra-HD</div>
        </div>

        <!-- 3. Qualidade de Áudio em Voz -->
        <div class="matrix-row">
          <div class="cell cell-feat">Taxa de Bits de Áudio (Codec Opus)</div>
          <div class="cell cell-basic">128 kbps HD</div>
          <div class="cell cell-pro highlight-cell bold-val">384 kbps Studio</div>
        </div>

        <!-- 4. Multiplicador de Zip -->
        <div class="matrix-row">
          <div class="cell cell-feat">Aceleração de Recompensas em Quests</div>
          <div class="cell cell-basic">1.2x Zip</div>
          <div class="cell cell-pro highlight-cell bold-val">1.2x Zip + Prioridade em Drops</div>
        </div>

        <!-- 5. Links no Perfil -->
        <div class="matrix-row">
          <div class="cell cell-feat">Links Sociais no Perfil Público</div>
          <div class="cell cell-basic">3 Links</div>
          <div class="cell cell-pro highlight-cell bold-val">6 Links (Máximo)</div>
        </div>

        <!-- 6. Ícones de App -->
        <div class="matrix-row">
          <div class="cell cell-feat">Coleção de 24 Ícones Loqui</div>
          <div class="cell cell-basic"><span class="check-icon">✓</span></div>
          <div class="cell cell-pro highlight-cell"><span class="check-icon">✓</span></div>
        </div>

        <!-- 7. Impulsos de Servidor (Boosts) -->
        <div class="matrix-row">
          <div class="cell cell-feat">Server Boosts Inclusos</div>
          <div class="cell cell-basic"><span class="cross-icon">✕</span></div>
          <div class="cell cell-pro highlight-cell bold-val">2 Boosts Inclusos + 30% desc.</div>
        </div>

        <!-- 8. Emblemas no Perfil -->
        <div class="matrix-row">
          <div class="cell cell-feat">Emblema Speed Badge de Apoiador</div>
          <div class="cell cell-basic"><span class="check-icon">✓</span></div>
          <div class="cell cell-pro highlight-cell bold-val">Emblema Speed Pro Dourado</div>
        </div>

        <!-- 9. Caracteres por Mensagem -->
        <div class="matrix-row">
          <div class="cell cell-feat">Limite de Caracteres por Mensagem</div>
          <div class="cell cell-basic">2.000 caracteres</div>
          <div class="cell cell-pro highlight-cell bold-val">4.000 caracteres</div>
        </div>

        <!-- 10. Limite de Servidores -->
        <div class="matrix-row">
          <div class="cell cell-feat">Participação em Servidores</div>
          <div class="cell cell-basic">100 servidores</div>
          <div class="cell cell-pro highlight-cell bold-val">200 servidores</div>
        </div>
      </div>
    </div>
  </section>

  <!-- 5. Barra Inferior Flutuante Fixa -->
  <aside class="sticky-action-pill-bar" aria-label="Ações Rápidas de Assinatura">
    <div class="sticky-left-info">
      <LoquiLogo size={20} glow={true} />
      <span class="sticky-promo-text">
        Loqui Speed a partir de <strong>R$ {PRICING.speed[billingCycle].price}/{PRICING.speed[billingCycle].period}</strong>
      </span>
    </div>
    <div class="sticky-actions-group">
      <button class="pill-btn pill-sub-btn" onclick={() => scrollToSection('plans-cards-section')}>
        <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
          <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2" />
        </svg>
        <span>Assinar Agora</span>
      </button>
      <button class="pill-btn pill-gift-btn" onclick={() => (isGiftModalOpen = true)}>
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <polyline points="20 12 20 22 4 22 4 12" />
          <rect x="2" y="7" width="20" height="5" />
          <line x1="12" y1="22" x2="12" y2="7" />
          <path d="M12 7H7.5a2.5 2.5 0 0 1 0-5C11 2 12 7 12 7z" />
          <path d="M12 7h4.5a2.5 2.5 0 0 0 0-5C13 2 12 7 12 7z" />
        </svg>
        <span>Presentear</span>
      </button>
    </div>
  </aside>

  <!-- Modal de Presentear Amigo -->
  {#if isGiftModalOpen}
    <div class="gift-modal-backdrop" onclick={() => (isGiftModalOpen = false)} role="presentation">
      <!-- svelte-ignore a11y_click_events_have_key_events -->
      <div
        class="gift-modal-card"
        onclick={(e) => e.stopPropagation()}
        role="dialog"
        tabindex="-1"
        aria-modal="true"
        aria-label="Presentear um Amigo com Speed"
      >
        <div class="gift-modal-header">
          <LoquiLogo size={36} glow={true} />
          <h2>Presentear com Loqui Speed</h2>
          <p>Envie meses de Speed ou Speed Pro de presente para qualquer amigo na plataforma.</p>
        </div>

        {#if giftSuccess}
          <div class="gift-success-box">
            <span>🎉 Presente de Loqui Speed enviado com sucesso para {giftRecipient}!</span>
          </div>
        {:else}
          <div class="gift-form">
            <span class="field-title">Escolha o plano do presente:</span>
            <div class="gift-plan-selector">
              <button
                class="gift-tier-opt"
                class:selected={giftSelectedTier === 'speed'}
                onclick={() => (giftSelectedTier = 'speed')}
              >
                <span class="gt-name">Speed</span>
                <span class="gt-price">R$ {PRICING.speed[giftSelectedCycle].price}</span>
              </button>
              <button
                class="gift-tier-opt"
                class:selected={giftSelectedTier === 'speed_pro'}
                onclick={() => (giftSelectedTier = 'speed_pro')}
              >
                <span class="gt-name">Speed Pro</span>
                <span class="gt-price">R$ {PRICING.speed_pro[giftSelectedCycle].price}</span>
              </button>
            </div>

            <span class="field-title" style="margin-top: 14px;">Duração do presente:</span>
            <div class="gift-cycle-selector">
              <button
                class="gift-cycle-opt"
                class:selected={giftSelectedCycle === 'monthly'}
                onclick={() => (giftSelectedCycle = 'monthly')}
              >
                1 Mês
              </button>
              <button
                class="gift-cycle-opt"
                class:selected={giftSelectedCycle === 'semiannual'}
                onclick={() => (giftSelectedCycle = 'semiannual')}
              >
                6 Meses (Semestral)
              </button>
              <button
                class="gift-cycle-opt"
                class:selected={giftSelectedCycle === 'annual'}
                onclick={() => (giftSelectedCycle = 'annual')}
              >
                1 Ano (Anual)
              </button>
            </div>

            <label class="field-label" for="gift-user-input" style="margin-top: 16px;">
              Nome de Usuário ou Tag do Amigo:
            </label>
            <input
              id="gift-user-input"
              type="text"
              class="gift-text-input"
              placeholder="Ex: @macabro ou anderson85ps"
              bind:value={giftRecipient}
            />

            <div class="gift-modal-actions">
              <button class="btn-cancel" onclick={() => (isGiftModalOpen = false)}>Cancelar</button>
              <button
                class="btn-send-gift"
                disabled={!giftRecipient.trim()}
                onclick={handleSendGift}
              >
                Confirmar Presente (R$ {PRICING[giftSelectedTier][giftSelectedCycle].price})
              </button>
            </div>
          </div>
        {/if}
      </div>
    </div>
  {/if}
</div>

<style>
  .subscription-page {
    width: 100%;
    height: 100%;
    overflow-y: auto;
    background-color: #080023;
    color: #f3f4f6;
    padding-bottom: 90px;
    font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
  }

  /* SUB-NAVEGAÇÃO SUPERIOR */
  .speed-subnav-bar {
    position: sticky;
    top: 0;
    z-index: 100;
    background: rgba(7, 8, 11, 0.94);
    backdrop-filter: blur(14px);
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 32px;
  }

  .subnav-left {
    display: flex;
    align-items: center;
    gap: 24px;
  }

  .subnav-logo {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .subnav-brand-text {
    font-family: 'JetBrains Mono', monospace;
    font-weight: 900;
    font-size: 14px;
    letter-spacing: 0.05em;
    color: #8E6FFF;
  }

  .subnav-tabs {
    display: flex;
    align-items: center;
    gap: 4px;
  }

  .subnav-tab-btn {
    background: transparent;
    border: none;
    color: #babcd8;
    font-size: 13.5px;
    font-weight: 600;
    padding: 7px 14px;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.15s;
  }

  .subnav-tab-btn:hover {
    color: #ffffff;
    background: rgba(255, 255, 255, 0.06);
  }

  .subnav-tab-btn.active {
    color: #8E6FFF;
    background: rgba(172, 145, 255, 0.12);
  }

  .subnav-right {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .subnav-app-icons-btn,
  .subnav-gift-btn {
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.1);
    color: #ededed;
    font-size: 13px;
    font-weight: 600;
    padding: 7px 14px;
    border-radius: 8px;
    display: flex;
    align-items: center;
    gap: 8px;
    cursor: pointer;
    transition: all 0.15s;
  }

  .subnav-app-icons-btn:hover,
  .subnav-gift-btn:hover {
    background: rgba(172, 145, 255, 0.15);
    border-color: #8E6FFF;
    color: #ffffff;
  }

  /* 1. HERO BANNER */
  .speed-hero-banner {
    position: relative;
    padding: 70px 24px 60px 24px;
    text-align: center;
    background: radial-gradient(ellipse at 50% 0%, #24113d 0%, #061c14 45%, #080023 100%);
    overflow: hidden;
    border-bottom: 1px solid rgba(172, 145, 255, 0.18);
  }

  .hero-bg-shapes {
    position: absolute;
    inset: 0;
    pointer-events: none;
  }

  .shape {
    position: absolute;
    border-radius: 50%;
    filter: blur(80px);
    opacity: 0.35;
  }

  .shape-1 {
    width: 420px;
    height: 420px;
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    top: -150px;
    left: 20%;
  }

  .shape-2 {
    width: 380px;
    height: 380px;
    background: #5e30ff;
    top: -100px;
    right: 25%;
  }

  .shape-3 {
    width: 300px;
    height: 300px;
    background: #582cdf;
    bottom: -100px;
    left: 45%;
  }

  .hero-content {
    position: relative;
    max-width: 860px;
    margin: 0 auto;
    display: flex;
    flex-direction: column;
    align-items: center;
  }

  .hero-logo-row {
    display: flex;
    align-items: center;
    gap: 16px;
    margin-bottom: 22px;
  }

  .hero-icon-squircle {
    width: 64px;
    height: 64px;
    border-radius: 18px;
    background: rgba(172, 145, 255, 0.15);
    border: 1.5px solid rgba(172, 145, 255, 0.4);
    box-shadow: 0 0 25px rgba(172, 145, 255, 0.3);
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .hero-brand-tags {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 4px;
  }

  .hero-badge-pill {
    font-family: 'JetBrains Mono', monospace;
    font-size: 14px;
    font-weight: 900;
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #052e16;
    padding: 3px 10px;
    border-radius: 6px;
    letter-spacing: 0.08em;
  }

  .hero-subtag {
    font-size: 11px;
    font-weight: 700;
    color: #c4b5fd;
    letter-spacing: 0.1em;
  }

  .hero-main-title {
    font-size: 42px;
    font-weight: 900;
    color: #ffffff;
    letter-spacing: -0.02em;
    margin: 0 0 16px 0;
    text-shadow: 0 4px 20px rgba(0, 0, 0, 0.6);
  }

  .hero-pricing-subtitle {
    font-size: 16.5px;
    color: #cbd5e1;
    max-width: 680px;
    line-height: 1.55;
    margin: 0 0 32px 0;
  }

  .hero-action-buttons {
    display: flex;
    align-items: center;
    gap: 14px;
    margin-bottom: 38px;
  }

  .primary-hero-btn {
    background: linear-gradient(135deg, #8E6FFF 0%, #5e30ff 100%);
    color: #042f2e;
    font-size: 15px;
    font-weight: 800;
    padding: 13px 28px;
    border: none;
    border-radius: 10px;
    display: flex;
    align-items: center;
    gap: 10px;
    cursor: pointer;
    box-shadow: 0 0 24px rgba(172, 145, 255, 0.45);
    transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
  }

  .primary-hero-btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 0 32px rgba(172, 145, 255, 0.7);
  }

  .glass-hero-btn {
    background: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.15);
    color: #ffffff;
    font-size: 15px;
    font-weight: 700;
    padding: 13px 24px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    gap: 10px;
    cursor: pointer;
    backdrop-filter: blur(8px);
    transition: all 0.2s;
  }

  .glass-hero-btn:hover {
    background: rgba(255, 255, 255, 0.14);
    border-color: rgba(255, 255, 255, 0.3);
  }

  /* SELETOR TRIPLO: MENSAL, SEMESTRAL, ANUAL */
  .cycle-pill-toggle {
    display: flex;
    align-items: center;
    gap: 6px;
    background: #0d121b;
    border: 1px solid rgba(255, 255, 255, 0.1);
    padding: 5px;
    border-radius: 12px;
    box-shadow: 0 4px 18px rgba(0, 0, 0, 0.5);
  }

  .cycle-pill-btn {
    background: transparent;
    border: none;
    color: #babcd8;
    font-size: 14px;
    font-weight: 700;
    padding: 9px 20px;
    border-radius: 8px;
    display: flex;
    align-items: center;
    gap: 8px;
    cursor: pointer;
    transition: all 0.2s;
  }

  .cycle-pill-btn:hover {
    color: #ffffff;
  }

  .cycle-pill-btn.active {
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #042f2e;
    box-shadow: 0 0 16px rgba(172, 145, 255, 0.4);
  }

  .discount-badge {
    font-size: 11px;
    font-weight: 900;
    background: rgba(0, 0, 0, 0.3);
    color: #ffffff;
    padding: 2px 7px;
    border-radius: 5px;
    letter-spacing: 0.04em;
  }

  .cycle-pill-btn.active .discount-badge {
    background: #24113d;
    color: #c4b5fd;
  }

  /* 2. CARDS DOS PLANOS */
  .plans-cards-section {
    max-width: 1100px;
    margin: -30px auto 70px auto;
    padding: 0 24px;
    position: relative;
    z-index: 10;
  }

  .cards-duo-wrapper {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 28px;
  }

  @media (max-width: 860px) {
    .cards-duo-wrapper {
      grid-template-columns: 1fr;
    }
  }

  .plan-card {
    background: #0d0a21;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 18px;
    padding: 36px 32px;
    display: flex;
    flex-direction: column;
    box-shadow: 0 12px 36px rgba(0, 0, 0, 0.5);
    position: relative;
    transition: transform 0.2s, border-color 0.2s;
  }

  .plan-card:hover {
    transform: translateY(-4px);
    border-color: rgba(172, 145, 255, 0.35);
  }

  .speed-pro-card {
    background: radial-gradient(ellipse at 50% 0%, #0d2218 0%, #0a110e 60%, #090d0b 100%);
    border: 2px solid #8E6FFF;
    box-shadow: 0 12px 40px rgba(0, 0, 0, 0.7), 0 0 28px rgba(172, 145, 255, 0.2);
  }

  .popular-ribbon {
    position: absolute;
    top: -13px;
    left: 50%;
    transform: translateX(-50%);
    background: linear-gradient(135deg, #8E6FFF 0%, #5e30ff 100%);
    color: #042f2e;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 900;
    padding: 4px 14px;
    border-radius: 20px;
    letter-spacing: 0.08em;
    box-shadow: 0 0 16px rgba(172, 145, 255, 0.5);
  }

  .plan-card-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 24px;
  }

  .plan-brand {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .plan-logo-wrap {
    width: 44px;
    height: 44px;
    border-radius: 12px;
    background: #151922;
    border: 1px solid rgba(255, 255, 255, 0.1);
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .pro-logo {
    background: rgba(172, 145, 255, 0.15);
    border-color: rgba(172, 145, 255, 0.4);
    box-shadow: 0 0 16px rgba(172, 145, 255, 0.25);
  }

  .plan-title-col {
    display: flex;
    flex-direction: column;
    text-align: left;
  }

  .plan-brand-name {
    font-size: 18px;
    font-weight: 900;
    letter-spacing: -0.01em;
    color: #ffffff;
  }

  .pro-gradient-text {
    background: linear-gradient(135deg, #ffffff 30%, #ac91ff 100%);
    background-clip: text;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }

  .plan-brand-tier {
    font-size: 11px;
    font-weight: 700;
    color: #babcd8;
    letter-spacing: 0.05em;
  }

  .pro-tier-tag {
    color: #ac91ff;
  }

  .plan-badge-simple,
  .plan-badge-pro {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 800;
    padding: 3px 8px;
    border-radius: 6px;
    background: rgba(255, 255, 255, 0.06);
    color: #cbd5e1;
  }

  .plan-badge-pro {
    background: rgba(172, 145, 255, 0.15);
    border: 1px solid rgba(172, 145, 255, 0.35);
    color: #ac91ff;
  }

  .plan-price-block {
    display: flex;
    align-items: baseline;
    gap: 4px;
    margin-bottom: 4px;
  }

  .currency-symbol {
    font-size: 22px;
    font-weight: 700;
    color: #babcd8;
  }

  .price-number {
    font-size: 44px;
    font-weight: 900;
    letter-spacing: -0.03em;
    color: #ffffff;
  }

  .price-cycle {
    font-size: 15px;
    font-weight: 600;
    color: #babcd8;
  }

  .plan-sub-price-info {
    font-size: 13px;
    color: #8E6FFF;
    font-weight: 600;
    margin: 0 0 24px 0;
  }

  .plan-features-list {
    list-style: none;
    padding: 0;
    margin: 0 0 32px 0;
    display: flex;
    flex-direction: column;
    gap: 14px;
    flex: 1;
  }

  .plan-features-list li {
    display: flex;
    align-items: center;
    gap: 12px;
    font-size: 14px;
    color: #cbd5e1;
    line-height: 1.4;
  }

  .feat-icon {
    color: #babcd8;
    flex-shrink: 0;
  }

  .pro-icon {
    color: #8E6FFF;
  }

  .plan-card-footer {
    margin-top: auto;
  }

  .plan-subscribe-btn {
    width: 100%;
    padding: 14px;
    font-size: 15px;
    font-weight: 800;
    border-radius: 10px;
    border: none;
    cursor: pointer;
    transition: all 0.2s;
  }

  .basic-btn {
    background: #1f2937;
    color: #f3f4f6;
    border: 1px solid #374151;
  }

  .basic-btn:hover {
    background: #374151;
    color: #ffffff;
  }

  .pro-btn {
    background: linear-gradient(135deg, #8E6FFF 0%, #5e30ff 100%);
    color: #042f2e;
    box-shadow: 0 0 20px rgba(172, 145, 255, 0.4);
  }

  .pro-btn:hover {
    box-shadow: 0 0 30px rgba(172, 145, 255, 0.7);
    transform: translateY(-2px);
  }

  .plan-subscribe-btn.subscribed {
    background: rgba(172, 145, 255, 0.2);
    border: 1px solid #8E6FFF;
    color: #ac91ff;
  }

  /* 3. RECURSOS EXCLUSIVOS */
  .speed-features-section {
    max-width: 1100px;
    margin: 0 auto 80px auto;
    padding: 0 24px;
  }

  .section-title-wrap {
    text-align: center;
    margin-bottom: 44px;
  }

  .section-kicker {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 900;
    color: #8E6FFF;
    letter-spacing: 0.1em;
  }

  .speed-section-title,
  .section-heading {
    font-size: 28px;
    font-weight: 900;
    letter-spacing: -0.01em;
    color: #ffffff;
    margin: 8px 0;
  }

  .section-lead {
    font-size: 15px;
    color: #babcd8;
    margin: 0;
  }

  .features-quad-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 24px;
  }

  @media (max-width: 768px) {
    .features-quad-grid {
      grid-template-columns: 1fr;
    }
  }

  .feature-card {
    background: #0d0a21;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 16px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    transition: all 0.2s;
  }

  .feature-card:hover {
    border-color: rgba(172, 145, 255, 0.35);
    transform: translateY(-2px);
  }

  .feature-visual-box {
    height: 150px;
    background: #090c10;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    position: relative;
  }

  .audio-wave-bars {
    display: flex;
    align-items: flex-end;
    gap: 6px;
    height: 48px;
    margin-bottom: 12px;
  }

  .audio-wave-bars .bar {
    width: 6px;
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    border-radius: 3px;
    box-shadow: 0 0 10px rgba(172, 145, 255, 0.6);
  }

  .bar-1 { height: 18px; }
  .bar-2 { height: 38px; }
  .bar-3 { height: 48px; }
  .bar-4 { height: 28px; }
  .bar-5 { height: 20px; }

  .feature-tag-badge {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 800;
    color: #c4b5fd;
    background: rgba(172, 145, 255, 0.15);
    border: 1px solid rgba(172, 145, 255, 0.3);
    padding: 3px 8px;
    border-radius: 6px;
  }

  .stream-badge-cluster {
    display: flex;
    gap: 8px;
    margin-bottom: 12px;
  }

  .stream-pill,
  .fps-pill {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 800;
    padding: 3px 8px;
    border-radius: 6px;
    background: rgba(255, 255, 255, 0.08);
    color: #ffffff;
  }

  .fps-pill {
    background: rgba(172, 145, 255, 0.2);
    color: #ac91ff;
  }

  .zip-triplet-stage {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 12px;
  }

  .icons-carousel-mini {
    display: flex;
    gap: 10px;
    margin-bottom: 12px;
  }

  .mini-squircle-icon {
    width: 32px;
    height: 32px;
    border-radius: 9px;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.4);
  }

  .open-drawer-action {
    background: transparent;
    border: none;
    color: #8E6FFF;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
  }

  .feature-text-block {
    padding: 24px;
    text-align: left;
  }

  .feature-text-block h3 {
    font-size: 17px;
    font-weight: 800;
    color: #ffffff;
    margin: 0 0 8px 0;
  }

  .feature-text-block p {
    font-size: 13.5px;
    color: #babcd8;
    line-height: 1.5;
    margin: 0;
  }

  /* 4. TABELA COMPARATIVA */
  .pick-plan-section {
    max-width: 1100px;
    margin: 0 auto 60px auto;
    padding: 0 24px;
  }

  .comparison-matrix-card {
    background: #0d0a21;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 18px;
    overflow: hidden;
  }

  .matrix-header-row {
    display: grid;
    grid-template-columns: 2fr 1fr 1fr;
    background: #090c10;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
  }

  .matrix-col {
    padding: 24px 20px;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }

  .col-feature {
    text-align: left;
    font-weight: 700;
    font-size: 15px;
    color: #cbd5e1;
  }

  .col-basic,
  .col-pro {
    align-items: center;
    text-align: center;
  }

  .active-pro-col {
    background: rgba(172, 145, 255, 0.06);
    position: relative;
    border-left: 1px solid rgba(172, 145, 255, 0.2);
    border-right: 1px solid rgba(172, 145, 255, 0.2);
  }

  .col-brand-header {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 6px;
  }

  .brand-text {
    font-size: 14px;
    font-weight: 800;
    color: #ffffff;
  }

  .pro-text {
    color: #ac91ff;
  }

  .col-price-tag {
    font-size: 13px;
    font-weight: 600;
    color: #babcd8;
  }

  .pro-price {
    color: #c4b5fd;
  }

  .matrix-rows-list .matrix-row {
    display: grid;
    grid-template-columns: 2fr 1fr 1fr;
    border-bottom: 1px solid rgba(255, 255, 255, 0.04);
  }

  .matrix-rows-list .matrix-row:last-child {
    border-bottom: none;
  }

  .matrix-row:hover {
    background: rgba(255, 255, 255, 0.02);
  }

  .cell {
    padding: 16px 20px;
    font-size: 13.5px;
    display: flex;
    align-items: center;
  }

  .cell-feat {
    color: #cbd5e1;
    font-weight: 500;
  }

  .cell-basic,
  .cell-pro {
    justify-content: center;
    color: #babcd8;
    text-align: center;
  }

  .highlight-cell {
    background: rgba(172, 145, 255, 0.03);
    border-left: 1px solid rgba(172, 145, 255, 0.15);
    border-right: 1px solid rgba(172, 145, 255, 0.15);
    color: #e2e8f0;
  }

  .bold-val {
    font-weight: 700;
    color: #ffffff;
  }

  .check-icon {
    color: #8E6FFF;
    font-weight: 800;
    font-size: 16px;
  }

  .cross-icon {
    color: #4b5563;
    font-size: 13px;
  }

  /* 5. STICKY ACTION PILL BAR */
  .sticky-action-pill-bar {
    position: fixed;
    bottom: 20px;
    left: 50%;
    transform: translateX(-50%);
    background: rgba(13, 17, 23, 0.95);
    backdrop-filter: blur(14px);
    border: 1px solid rgba(172, 145, 255, 0.35);
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.8), 0 0 20px rgba(172, 145, 255, 0.2);
    border-radius: 999px;
    padding: 8px 18px 8px 24px;
    display: flex;
    align-items: center;
    gap: 24px;
    z-index: 990;
  }

  .sticky-left-info {
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 13.5px;
    color: #cbd5e1;
  }

  .sticky-actions-group {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .pill-btn {
    border: none;
    font-size: 13px;
    font-weight: 700;
    padding: 9px 18px;
    border-radius: 999px;
    display: flex;
    align-items: center;
    gap: 8px;
    cursor: pointer;
    transition: all 0.15s;
  }

  .pill-sub-btn {
    background: linear-gradient(135deg, #8E6FFF 0%, #5e30ff 100%);
    color: #042f2e;
    box-shadow: 0 0 14px rgba(172, 145, 255, 0.4);
  }

  .pill-sub-btn:hover {
    box-shadow: 0 0 20px rgba(172, 145, 255, 0.6);
  }

  .pill-gift-btn {
    background: rgba(255, 255, 255, 0.08);
    color: #ffffff;
    border: 1px solid rgba(255, 255, 255, 0.12);
  }

  .pill-gift-btn:hover {
    background: rgba(255, 255, 255, 0.14);
  }

  /* MODAL DE PRESENTE */
  .gift-modal-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.75);
    backdrop-filter: blur(8px);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 2000;
  }

  .gift-modal-card {
    background: #0d0a21;
    border: 1px solid rgba(172, 145, 255, 0.35);
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.9), 0 0 30px rgba(172, 145, 255, 0.2);
    border-radius: 18px;
    width: 90%;
    max-width: 480px;
    padding: 32px;
    text-align: center;
  }

  .gift-modal-header h2 {
    font-size: 22px;
    font-weight: 800;
    color: #ffffff;
    margin: 12px 0 6px 0;
  }

  .gift-modal-header p {
    font-size: 13.5px;
    color: #babcd8;
    margin: 0 0 24px 0;
  }

  .gift-form {
    display: flex;
    flex-direction: column;
    text-align: left;
  }

  .field-title,
  .field-label {
    font-size: 13px;
    font-weight: 700;
    color: #cbd5e1;
    margin-bottom: 8px;
  }

  .gift-plan-selector,
  .gift-cycle-selector {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
  }

  .gift-cycle-selector {
    grid-template-columns: 1fr 1fr 1fr;
  }

  .gift-tier-opt,
  .gift-cycle-opt {
    background: #151922;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 10px;
    padding: 12px;
    cursor: pointer;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;
    color: #babcd8;
    transition: all 0.15s;
    font-size: 12px;
  }

  .gift-tier-opt.selected,
  .gift-cycle-opt.selected {
    background: rgba(172, 145, 255, 0.12);
    border-color: #8E6FFF;
    color: #ffffff;
  }

  .gt-name {
    font-weight: 800;
    font-size: 14px;
  }

  .gt-price {
    color: #8E6FFF;
    font-weight: 700;
  }

  .gift-text-input {
    background: #151922;
    border: 1px solid rgba(255, 255, 255, 0.1);
    color: #ffffff;
    font-size: 14px;
    padding: 12px 14px;
    border-radius: 8px;
    outline: none;
    margin-bottom: 24px;
  }

  .gift-text-input:focus {
    border-color: #8E6FFF;
  }

  .gift-modal-actions {
    display: flex;
    align-items: center;
    justify-content: flex-end;
    gap: 12px;
  }

  .btn-cancel {
    background: transparent;
    border: none;
    color: #babcd8;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    padding: 10px 16px;
  }

  .btn-send-gift {
    background: linear-gradient(135deg, #8E6FFF 0%, #5e30ff 100%);
    color: #042f2e;
    font-size: 14px;
    font-weight: 800;
    padding: 11px 22px;
    border: none;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.15s;
  }

  .btn-send-gift:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  .gift-success-box {
    padding: 24px;
    background: rgba(172, 145, 255, 0.15);
    border: 1px solid #8E6FFF;
    border-radius: 12px;
    color: #c4b5fd;
    font-size: 15px;
    font-weight: 700;
  }
</style>
