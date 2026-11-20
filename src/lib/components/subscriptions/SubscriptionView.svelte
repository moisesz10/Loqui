<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import LoquiLogo from '../common/LoquiLogo.svelte';
  import ZipGem from '../common/ZipGem.svelte';
  import { APP_ICONS } from '../../domain/models/app-icons';

  type BillingCycle = 'monthly' | 'yearly';
  let billingCycle = $state<BillingCycle>('monthly');
  let activeSpeedTab = $state<'home' | 'whats-new' | 'best-of-speed' | 'plans' | 'compare'>('home');

  function handleSubscribe(tier: 'speed' | 'speed_pro') {
    appState.toggleSpeedSubscription(tier);
  }

  function scrollToPlans() {
    const el = document.getElementById('plans-cards-section');
    if (el) {
      el.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }

  // Modal de Presente (Gift Speed)
  let isGiftModalOpen = $state(false);
  let giftSelectedTier = $state<'speed' | 'speed_pro'>('speed_pro');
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
  <!-- Sub-navegação Superior (Conforme Capturas 2 a 5) -->
  <nav class="speed-subnav-bar">
    <div class="subnav-left">
      <div class="subnav-logo">
        <LoquiLogo size={22} glow={true} />
      </div>
      <div class="subnav-tabs">
        <button
          class="subnav-tab-btn"
          class:active={activeSpeedTab === 'home'}
          onclick={() => (activeSpeedTab = 'home')}
        >
          Home
        </button>
        <button
          class="subnav-tab-btn"
          class:active={activeSpeedTab === 'whats-new'}
          onclick={() => (activeSpeedTab = 'whats-new')}
        >
          What's New
        </button>
        <button
          class="subnav-tab-btn"
          class:active={activeSpeedTab === 'best-of-speed'}
          onclick={() => (activeSpeedTab = 'best-of-speed')}
        >
          Best of Speed
        </button>
        <button
          class="subnav-tab-btn"
          class:active={activeSpeedTab === 'plans'}
          onclick={() => {
            activeSpeedTab = 'plans';
            scrollToPlans();
          }}
        >
          Plans
        </button>
        <button
          class="subnav-tab-btn"
          class:active={activeSpeedTab === 'compare'}
          onclick={() => (activeSpeedTab = 'compare')}
        >
          Compare
        </button>
      </div>
    </div>

    <div class="subnav-right">
      <button
        class="subnav-app-icons-btn"
        title="Change in-app icon"
        onclick={() => appState.toggleAppIconDrawer(true)}
      >
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <rect x="3" y="3" width="7" height="7" rx="1.5" />
          <rect x="14" y="3" width="7" height="7" rx="1.5" />
          <rect x="14" y="14" width="7" height="7" rx="1.5" />
          <rect x="3" y="14" width="7" height="7" rx="1.5" />
        </svg>
        <span>App Icons</span>
      </button>

      <button class="subnav-wishlist-btn" title="Lista de Desejos" onclick={() => alert('Lista de Desejos')}>
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z" />
        </svg>
      </button>

      <button class="subnav-gift-btn" onclick={() => (isGiftModalOpen = true)}>
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <polyline points="20 12 20 22 4 22 4 12" />
          <rect x="2" y="7" width="20" height="5" />
          <line x1="12" y1="22" x2="12" y2="7" />
          <path d="M12 7H7.5a2.5 2.5 0 0 1 0-5C11 2 12 7 12 7z" />
          <path d="M12 7h4.5a2.5 2.5 0 0 0 0-5C13 2 12 7 12 7z" />
        </svg>
        <span>Gift Speed</span>
      </button>
    </div>
  </nav>

  <!-- 1. Hero Banner Superior com Gradiente (Conforme Captura 1 e 2) -->
  <header class="speed-hero-banner">
    <div class="hero-bg-shapes">
      <div class="shape shape-1"></div>
      <div class="shape shape-2"></div>
    </div>

    <div class="hero-content">
      <div class="hero-logo-row">
        <LoquiLogo size={42} glow={true} />
        <span class="hero-badge-pill">LOQUI SPEED</span>
      </div>

      <h1 class="hero-main-title">PERKS WITH SPEED</h1>
      <p class="hero-pricing-subtitle">Plans start at only $20.00/month. Cancel anytime</p>

      <!-- Botões de Ação Principais -->
      <div class="hero-action-buttons">
        <button class="primary-hero-btn" onclick={scrollToPlans}>
          <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor">
            <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2" />
          </svg>
          <span>Subscribe</span>
        </button>

        <button class="glass-hero-btn" onclick={() => (isGiftModalOpen = true)}>
          <svg
            width="18"
            height="18"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
          >
            <polyline points="20 12 20 22 4 22 4 12" />
            <rect x="2" y="7" width="20" height="5" />
            <line x1="12" y1="22" x2="12" y2="7" />
            <path d="M12 7H7.5a2.5 2.5 0 0 1 0-5C11 2 12 7 12 7z" />
            <path d="M12 7h4.5a2.5 2.5 0 0 0 0-5C13 2 12 7 12 7z" />
          </svg>
          <span>Gift Speed</span>
        </button>
      </div>

      <!-- Seletor Mensal / Anual -->
      <div class="cycle-pill-toggle">
        <button
          class="cycle-pill-btn"
          class:active={billingCycle === 'monthly'}
          onclick={() => (billingCycle = 'monthly')}
        >
          Monthly
        </button>
        <button
          class="cycle-pill-btn"
          class:active={billingCycle === 'yearly'}
          onclick={() => (billingCycle = 'yearly')}
        >
          Yearly
          <span class="discount-badge">Save 17%</span>
        </button>
      </div>
    </div>
  </header>

  <!-- 2. Cards dos Dois Planos: SPEED ($20) e SPEED PRO ($50) -->
  <section id="plans-cards-section" class="plans-cards-section">
    <div class="cards-duo-wrapper">
      <!-- PLANO 1: SPEED (Normal - $20.00 / month) -->
      <div class="plan-card speed-basic-card">
        <div class="plan-card-header">
          <div class="plan-brand">
            <div class="plan-logo-wrap">
              <LoquiLogo size={28} />
            </div>
            <div class="plan-title-col">
              <span class="plan-brand-name">SPEED</span>
              <span class="plan-brand-tier">BASIC</span>
            </div>
          </div>
          <div class="plan-mascot-art mascot-basic">
            <span class="mascot-emoji">🛵</span>
          </div>
        </div>

        <div class="plan-price-block">
          <span class="currency-symbol">$</span>
          <span class="price-number">{billingCycle === 'monthly' ? '20.00' : '200.00'}</span>
          <span class="price-cycle">/ {billingCycle === 'monthly' ? 'month' : 'year'}</span>
        </div>

        <ul class="plan-features-list">
          <li>
            <svg
              class="feat-icon"
              width="16"
              height="16"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2.5"
            >
              <line x1="12" y1="19" x2="12" y2="5" />
              <polyline points="5 12 12 5 19 12" />
            </svg>
            <span><strong>50MB</strong> uploads</span>
          </li>
          <li>
            <span class="feat-emoji">😀</span>
            <span>Custom emoji anywhere</span>
          </li>
          <li>
            <span class="feat-emoji">✨</span>
            <span>Unlimited Super Reactions</span>
          </li>
          <li>
            <span class="feat-emoji">⚡</span>
            <span>Special Speed badge on your profile</span>
          </li>
          <li>
            <span class="feat-emoji">🔗</span>
            <span><strong>3 Profile Links</strong></span>
          </li>
          <li>
            <span class="feat-emoji">🖼️</span>
            <span>Custom video backgrounds</span>
          </li>
        </ul>

        <div class="plan-card-footer">
          <button
            class="plan-subscribe-btn basic-btn"
            class:subscribed={appState.currentUser.speedTier === 'speed'}
            onclick={() => handleSubscribe('speed')}
          >
            {#if appState.currentUser.speedTier === 'speed'}
              ✓ Subscribed
            {:else}
              Subscribe
            {/if}
          </button>
        </div>
      </div>

      <!-- PLANO 2: SPEED PRO ($50.00 / month) - DESTAQUE / MOST POPULAR -->
      <div class="plan-card speed-pro-card">
        <div class="popular-ribbon">MOST POPULAR</div>

        <div class="plan-card-header">
          <div class="plan-brand">
            <div class="plan-logo-wrap pro-logo">
              <LoquiLogo size={28} glow={true} />
            </div>
            <div class="plan-title-col">
              <span class="plan-brand-name pro-gradient-text">SPEED PRO</span>
            </div>
          </div>
          <div class="plan-mascot-art mascot-pro">
            <span class="mascot-emoji">🚀</span>
          </div>
        </div>

        <div class="plan-price-block">
          <span class="currency-symbol">$</span>
          <span class="price-number">{billingCycle === 'monthly' ? '50.00' : '500.00'}</span>
          <span class="price-cycle">/ {billingCycle === 'monthly' ? 'month' : 'year'}</span>
        </div>

        <ul class="plan-features-list">
          <li>
            <svg
              class="feat-icon pro-icon"
              width="16"
              height="16"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2.5"
            >
              <line x1="12" y1="19" x2="12" y2="5" />
              <polyline points="5 12 12 5 19 12" />
            </svg>
            <span><strong>1GB</strong> uploads</span>
          </li>
          <li>
            <span class="feat-emoji">😄</span>
            <span>Custom emoji anywhere and make them animated</span>
          </li>
          <li>
            <span class="feat-emoji">💥</span>
            <span>Unlimited Super Reactions</span>
          </li>
          <li>
            <span class="feat-emoji">📺</span>
            <span>HD video streaming (Up to 4K and 60fps)</span>
          </li>
          <li>
            <span class="feat-emoji">💎</span>
            <span><strong>2 Server Boosts</strong> + 30% off extra Boosts</span>
          </li>
          <li>
            <span class="feat-emoji">🎭</span>
            <span>Custom profiles, animated avatars and more!</span>
          </li>
          <li>
            <span class="feat-emoji">🔗</span>
            <span><strong>6 Profile Links</strong> (Maximum limit)</span>
          </li>
          <li>
            <span class="feat-emoji">🔊</span>
            <span>Custom sounds anywhere & entrance sounds</span>
          </li>
          <li>
            <span class="feat-emoji">💬</span>
            <span>Longer messages up to 4,000 characters</span>
          </li>
        </ul>

        <div class="plan-card-footer">
          <button
            class="plan-subscribe-btn pro-btn"
            class:subscribed={appState.currentUser.speedTier === 'speed_pro'}
            onclick={() => handleSubscribe('speed_pro')}
          >
            {#if appState.currentUser.speedTier === 'speed_pro'}
              ✓ Subscribed
            {:else}
              Subscribe
            {/if}
          </button>
        </div>
      </div>
    </div>
  </section>

  <!-- SEÇÃO WHAT'S NEW (Conforme Capturas 2 e 3) -->
  <section class="whats-new-section">
    <h2 class="speed-section-title">WHAT'S NEW</h2>

    <!-- Card 1: Call of Duty MW4 Blueprint -->
    <div class="cod-featured-card">
      <div class="cod-info-col">
        <div class="cod-brand-badge">
          <span class="cod-tag">CALL OF DUTY</span>
          <span class="mw4-tag">MODERN WARFARE 4</span>
        </div>
        <h3 class="cod-headline">Bring Speed to your loadout</h3>
        <p class="cod-subtext">
          Get the exclusive blueprint for Call of Duty: Modern Warfare 4 made just for Speed members.
        </p>
        <button
          class="unlock-offer-btn"
          onclick={() => alert('Resgatando blueprint exclusiva de Call of Duty MW4!')}
        >
          Unlock Offer
        </button>
      </div>

      <!-- Arte Gráfica da Sniper Rifle com Acabamento Cósmico/Obsidiana Roxa -->
      <div class="cod-weapon-art">
        <div class="weapon-glow-halo"></div>
        <div class="weapon-graphic-wrap">
          <span class="weapon-big-icon">🎯 ━╤デ╦︻</span>
          <span class="blueprint-camo-badge">PURPLE OBSIDIAN BLUEPRINT</span>
        </div>
      </div>
    </div>

    <!-- Cards Lado a Lado: Vice City Makeover & Win more Zip with Speed -->
    <div class="duo-feature-grid">
      <!-- Card 2: Vice City Makeover -->
      <div class="speed-duo-card vice-city-card">
        <div class="duo-art-box vc-art-box">
          <div class="vc-mini-preview">
            <span class="vc-mock-chip">🌆 GTA VI</span>
            <span class="vc-mock-chip neon">VICE CITY</span>
          </div>
        </div>
        <div class="duo-body">
          <h4 class="duo-heading">Give Loqui a Vice City Makeover</h4>
          <p class="duo-copy">
            Speed members get to keep the Vice City Theme for longer. Promoted by Rockstar Games,
            available to everyone through December 13 and to Speed members (excluding Speed Basic)
            through February 20.
            <a href="#learn" onclick={() => appState.toggleViceCityTheme()}>Learn more</a>
          </p>
          <button class="duo-action-btn" onclick={() => appState.toggleViceCityTheme()}>
            Try it out
          </button>
        </div>
      </div>

      <!-- Card 3: Win more Zip with Speed (Com as Esmeraldas Zip!) -->
      <div class="speed-duo-card zip-multiplier-card">
        <div class="duo-art-box zip-art-box">
          <div class="three-gems-cluster">
            <ZipGem size={38} glow={true} />
            <ZipGem size={48} glow={true} />
            <ZipGem size={38} glow={true} />
          </div>
        </div>
        <div class="duo-body">
          <h4 class="duo-heading">Win more Zip with Speed</h4>
          <p class="duo-copy">
            Turn your wins into mega wins with 1.2x rewards when you subscribe to Speed. Cancel anytime.
          </p>
          <button class="duo-action-btn" onclick={() => appState.setHomeTab('quests')}>
            Take me there
          </button>
        </div>
      </div>
    </div>
  </section>

  <!-- SEÇÃO BEST OF SPEED (Conforme Capturas 4 e 5) -->
  <section class="best-of-speed-section">
    <h2 class="speed-section-title">BEST OF SPEED</h2>

    <!-- Card A: Show off your style -->
    <div class="feature-wide-card style-card">
      <div class="wide-info">
        <h3 class="wide-title">Show off your style</h3>
        <p class="wide-desc">
          Add an animated avatar, profile theme, banner image, and more.
        </p>
        <button class="wide-action-btn" onclick={() => appState.openProfileEditor()}>
          Take me there
        </button>
      </div>

      <div class="wide-art style-cards-stack">
        <div class="profile-card-layer l1"><span>Moisés</span></div>
        <div class="profile-card-layer l2"><span>Melody</span></div>
      </div>
    </div>

    <!-- Card B: Make this place your space -->
    <div class="feature-wide-card space-card">
      <div class="wide-art app-space-mock">
        <div class="app-window-shell">
          <div class="window-nav-dots">
            <span class="w-dot red"></span>
            <span class="w-dot yellow"></span>
            <span class="w-dot green"></span>
          </div>
          <div class="window-mock-content">
            <div class="mock-chan-list">
              <span class="chan-pill active"># geral</span>
              <span class="chan-pill"># clipes</span>
            </div>
            <div class="mock-chat-preview">
              <span class="chat-msg-mock">GG Buddies ✦ Loqui Speed</span>
            </div>
          </div>
        </div>
      </div>

      <div class="wide-info">
        <h3 class="wide-title">Make this place your space</h3>
        <p class="wide-desc">
          Choose from 20+ color app themes and custom app icons.
        </p>
        <div class="space-actions-row">
          <button class="wide-action-btn" onclick={() => appState.openSettings('appearance')}>
            Take me there
          </button>
          <button class="wide-action-btn secondary-btn-space" onclick={() => appState.toggleAppIconDrawer(true)}>
            Preview Icons
          </button>
        </div>
      </div>
    </div>

    <!-- Cards Grid C e D (Captura 5) -->
    <div class="duo-feature-grid">
      <!-- Card C: Up your emoji game -->
      <div class="speed-duo-card emoji-perk-card">
        <div class="duo-art-box emoji-explosion-art">
          <div class="burst-emojis">
            <span class="burst-item b1">+1</span>
            <span class="burst-item b2">💜</span>
            <span class="burst-item b3">😃</span>
          </div>
        </div>
        <div class="duo-body">
          <h4 class="duo-heading">Up your emoji game</h4>
          <p class="duo-copy">Hype, roast, and meme with custom emoji anywhere.</p>
        </div>
      </div>

      <!-- Card D: No limits, all fun -->
      <div class="speed-duo-card limits-card">
        <div class="duo-art-box space-mascot-art">
          <div class="mascot-flight">
            <span class="space-piggy">👨‍🚀 🚀 🌌</span>
            <span class="live-tag">LIVE 4K 60FPS</span>
          </div>
        </div>
        <div class="duo-body">
          <h4 class="duo-heading">No limits, all fun</h4>
          <p class="duo-copy">
            Upload larger files and stream in HD up to 4K 60FPS.
          </p>
        </div>
      </div>
    </div>
  </section>

  <!-- 3. Seção: Favorite Speed Perks (Conforme Capturas 2 e 3) -->
  <section class="favorite-perks-section">
    <h2 class="section-heading">Favorite Speed Perks</h2>

    <div class="perks-grid">
      <!-- Perk 1: More Emoji Power -->
      <div class="perk-card">
        <div class="perk-preview-box">
          <div class="emoji-picker-mock">
            <span class="mock-tag">CUSTOM EMOJI</span>
            <div class="emojis-preview-row">
              <span>🚀</span><span>🔥</span><span>⚡</span><span>👑</span><span>🎮</span><span>
                💎
              </span>
            </div>
          </div>
        </div>
        <div class="perk-content">
          <h3 class="perk-title">More Emoji Power</h3>
          <p class="perk-desc">Hype, roast, and meme with custom emoji anywhere.</p>
        </div>
      </div>

      <!-- Perk 2: HD Video -->
      <div class="perk-card">
        <div class="perk-preview-box">
          <div class="video-preview-mock">
            <span class="stream-badge-pill">4K • 60 FPS</span>
            <div class="game-screen-mock">
              <LoquiLogo size={32} glow={true} />
              <span class="ultra-hd-label">ULTRA HD ZERO LAG</span>
            </div>
          </div>
        </div>
        <div class="perk-content">
          <h3 class="perk-title">HD Video</h3>
          <p class="perk-desc">
            Better video resolutions for all your streams. Stream apps and games in sweet, sweet HD.
          </p>
        </div>
      </div>

      <!-- Perk 3: 1GB Uploads -->
      <div class="perk-card">
        <div class="perk-preview-box">
          <div class="upload-preview-mock">
            <div class="file-card-mock">
              <span class="file-icon">📁</span>
              <div class="file-info-col">
                <span class="file-name">CS2_Ace_Highlight.mp4</span>
                <span class="file-size">842 MB / 1,024 MB</span>
              </div>
            </div>
          </div>
        </div>
        <div class="perk-content">
          <h3 class="perk-title">1GB Uploads</h3>
          <p class="perk-desc">Upload what you want with increased 1GB upload size.</p>
        </div>
      </div>

      <!-- Perk 4: Custom App Icons (24 Temas com nossa logo de Headset) -->
      <button type="button" class="perk-card clickable-perk" onclick={() => appState.toggleAppIconDrawer(true)}>
        <div class="perk-preview-box">
          <div class="app-icons-carousel-mock">
            {#each APP_ICONS.slice(0, 7) as ic (ic.id)}
              <div class="mini-app-icon {ic.extraClass || ''}" style={ic.bgStyle} title={ic.name}>
                <LoquiLogo size={18} color={ic.logoColor || '#ffffff'} glow={ic.glow || false} />
              </div>
            {/each}
          </div>
        </div>
        <div class="perk-content">
          <h3 class="perk-title">Custom App Icons (24 Temas)</h3>
          <p class="perk-desc">
            Personalize o ícone do Loqui na barra lateral e no desktop com 24 estilos incríveis com
            nossa logo de headset. Clique para abrir o seletor.
          </p>
        </div>
      </button>

      <!-- Perk 5: Unlimited Super Reactions -->
      <div class="perk-card">
        <div class="perk-preview-box">
          <div class="reaction-anim-mock">
            <div class="reaction-bubble pulse-1">🎉 x99</div>
            <div class="reaction-bubble pulse-2">🔥 x84</div>
            <div class="reaction-bubble pulse-3">⚡ x120</div>
          </div>
        </div>
        <div class="perk-content">
          <h3 class="perk-title">Unlimited Super Reactions</h3>
          <p class="perk-desc">
            We made Super Reactions unlimited so you can unleash the chaos in your chats.
          </p>
        </div>
      </div>

      <!-- Perk 6: Special Sticker Access -->
      <div class="perk-card">
        <div class="perk-preview-box">
          <div class="stickers-preview-row">
            <span class="sticker-bubble">👾</span>
            <span class="sticker-bubble">🐸</span>
            <span class="sticker-bubble">🐱</span>
          </div>
        </div>
        <div class="perk-content">
          <h3 class="perk-title">Special Sticker Access</h3>
          <p class="perk-desc">Use custom stickers anywhere and animate them in voice & text.</p>
        </div>
      </div>

      <!-- Perk 7: Subscriber Badge -->
      <div class="perk-card">
        <div class="perk-preview-box">
          <div class="badge-mock-display">
            <div class="speed-badge-large">
              <LoquiLogo size={24} glow={true} />
            </div>
            <span class="subscriber-name-preview">
              GamerPro <span class="badge-tag">SPEED</span>
            </span>
          </div>
        </div>
        <div class="perk-content">
          <h3 class="perk-title">Subscriber Badge</h3>
          <p class="perk-desc">Get this cool badge for being a Speed subscriber on your profile.</p>
        </div>
      </div>

      <!-- Perk 8: Custom Sounds -->
      <div class="perk-card">
        <div class="perk-preview-box">
          <div class="soundboard-preview-mock">
            <div class="sound-chip">🎺 Airhorn</div>
            <div class="sound-chip">👏 GG</div>
            <div class="sound-chip">🥁 Ba-dum-tss</div>
          </div>
        </div>
        <div class="perk-content">
          <h3 class="perk-title">Custom Sounds</h3>
          <p class="perk-desc">
            Use custom sounds and personalized entrance sounds across voice channels.
          </p>
        </div>
      </div>
    </div>
  </section>

  <!-- 4. Seção: Pick the plan that works best for you (Tabela Comparativa Completa) -->
  <section class="pick-plan-section">
    <h2 class="section-heading">Pick the plan that works best for you</h2>

    <div class="comparison-matrix-card">
      <div class="matrix-header-row">
        <div class="matrix-col col-feature">
          <span class="col-title">Pricing and Features</span>
        </div>
        <div class="matrix-col col-basic">
          <div class="col-brand-header">
            <LoquiLogo size={22} />
            <div class="col-brand-titles">
              <span class="brand-text">SPEED</span>
              <span class="sub-text">BASIC</span>
            </div>
          </div>
          <div class="col-price-tag">
            {billingCycle === 'monthly' ? '$20.00/month' : '$200.00/year'}
          </div>
        </div>
        <div class="matrix-col col-pro active-pro-col">
          <div class="pro-ribbon-tag">MOST POPULAR</div>
          <div class="col-brand-header">
            <LoquiLogo size={24} glow={true} />
            <div class="col-brand-titles">
              <span class="brand-text pro-text">SPEED PRO</span>
            </div>
          </div>
          <div class="col-price-tag pro-price">
            {billingCycle === 'monthly' ? '$50.00/month' : '$500.00/year'}
          </div>
        </div>
      </div>

      <!-- Linhas de Recursos (Conforme Capturas 4, 5 e 6) -->
      <div class="matrix-rows-list">
        <!-- 1. Price -->
        <div class="matrix-row">
          <div class="cell cell-feat">Price</div>
          <div class="cell cell-basic">
            {billingCycle === 'monthly' ? '$20.00/month' : '$200.00/year'}
          </div>
          <div class="cell cell-pro highlight-cell">
            {billingCycle === 'monthly' ? '$50.00/month' : '$500.00/year'}
          </div>
        </div>

        <!-- 2. Profile Links (Conforme solicitado pelo usuário: 3 links normal vs 6 links no pro) -->
        <div class="matrix-row">
          <div class="cell cell-feat">Profile Links</div>
          <div class="cell cell-basic">3 Links</div>
          <div class="cell cell-pro highlight-cell bold-val">6 Links (Double)</div>
        </div>

        <!-- 3. Custom emoji anywhere and make them animated -->
        <div class="matrix-row">
          <div class="cell cell-feat">Custom emoji anywhere and make them animated</div>
          <div class="cell cell-basic"><span class="check-icon">✓</span></div>
          <div class="cell cell-pro highlight-cell"><span class="check-icon">✓</span></div>
        </div>

        <!-- 4. Custom stickers anywhere -->
        <div class="matrix-row">
          <div class="cell cell-feat">Custom stickers anywhere</div>
          <div class="cell cell-basic"><span class="check-icon">✓</span></div>
          <div class="cell cell-pro highlight-cell"><span class="check-icon">✓</span></div>
        </div>

        <!-- 5. Custom App Icons -->
        <div class="matrix-row">
          <div class="cell cell-feat">Custom App Icons</div>
          <div class="cell cell-basic"><span class="check-icon">✓</span></div>
          <div class="cell cell-pro highlight-cell"><span class="check-icon">✓</span></div>
        </div>

        <!-- 6. Super Reactions -->
        <div class="matrix-row">
          <div class="cell cell-feat">Super Reactions</div>
          <div class="cell cell-basic"><span class="check-icon">✓</span></div>
          <div class="cell cell-pro highlight-cell"><span class="check-icon">✓</span></div>
        </div>

        <!-- 7. Larger File Uploads -->
        <div class="matrix-row">
          <div class="cell cell-feat">Larger File Uploads</div>
          <div class="cell cell-basic">50 MB</div>
          <div class="cell cell-pro highlight-cell bold-val">1 GB</div>
        </div>

        <!-- 8. HD streaming -->
        <div class="matrix-row">
          <div class="cell cell-feat">HD streaming</div>
          <div class="cell cell-basic"><span class="cross-icon">✕</span></div>
          <div class="cell cell-pro highlight-cell bold-val">Up to 4K and 60fps</div>
        </div>

        <!-- 9. 2 Boosts + 30% off extra Boosts -->
        <div class="matrix-row">
          <div class="cell cell-feat">2 Boosts + 30% off extra Boosts</div>
          <div class="cell cell-basic"><span class="cross-icon">✕</span></div>
          <div class="cell cell-pro highlight-cell"><span class="check-icon">✓</span></div>
        </div>

        <!-- 10. Animated avatar, banner, and profile theme -->
        <div class="matrix-row">
          <div class="cell cell-feat">Animated avatar, banner, and profile theme</div>
          <div class="cell cell-basic"><span class="cross-icon">✕</span></div>
          <div class="cell cell-pro highlight-cell"><span class="check-icon">✓</span></div>
        </div>

        <!-- 11. Display Name Styles -->
        <div class="matrix-row">
          <div class="cell cell-feat">Display Name Styles</div>
          <div class="cell cell-basic"><span class="cross-icon">✕</span></div>
          <div class="cell cell-pro highlight-cell"><span class="check-icon">✓</span></div>
        </div>

        <!-- 12. Custom per-server profiles -->
        <div class="matrix-row">
          <div class="cell cell-feat">Custom per-server profiles</div>
          <div class="cell cell-basic"><span class="cross-icon">✕</span></div>
          <div class="cell cell-pro highlight-cell"><span class="check-icon">✓</span></div>
        </div>

        <!-- 13. Shop member pricing, and exclusive items -->
        <div class="matrix-row">
          <div class="cell cell-feat">Shop member pricing, and exclusive items</div>
          <div class="cell cell-basic"><span class="cross-icon">✕</span></div>
          <div class="cell cell-pro highlight-cell"><span class="check-icon">✓</span></div>
        </div>

        <!-- 14. Colors for your Loqui theme -->
        <div class="matrix-row">
          <div class="cell cell-feat">Colors for your Loqui theme</div>
          <div class="cell cell-basic"><span class="cross-icon">✕</span></div>
          <div class="cell cell-pro highlight-cell"><span class="check-icon">✓</span></div>
        </div>

        <!-- 15. Speed badge on your profile -->
        <div class="matrix-row">
          <div class="cell cell-feat">Speed badge on your profile</div>
          <div class="cell cell-basic"><span class="check-icon">✓</span></div>
          <div class="cell cell-pro highlight-cell"><span class="check-icon">✓</span></div>
        </div>

        <!-- 16. Custom video backgrounds -->
        <div class="matrix-row">
          <div class="cell cell-feat">Custom video backgrounds</div>
          <div class="cell cell-basic"><span class="check-icon">✓</span></div>
          <div class="cell cell-pro highlight-cell"><span class="check-icon">✓</span></div>
        </div>

        <!-- 17. Custom sounds anywhere -->
        <div class="matrix-row">
          <div class="cell cell-feat">Custom sounds anywhere</div>
          <div class="cell cell-basic"><span class="cross-icon">✕</span></div>
          <div class="cell cell-pro highlight-cell"><span class="check-icon">✓</span></div>
        </div>

        <!-- 18. Custom entrance sounds -->
        <div class="matrix-row">
          <div class="cell cell-feat">Custom entrance sounds</div>
          <div class="cell cell-basic"><span class="cross-icon">✕</span></div>
          <div class="cell cell-pro highlight-cell"><span class="check-icon">✓</span></div>
        </div>

        <!-- 19. Join up to 200 servers -->
        <div class="matrix-row">
          <div class="cell cell-feat">Join up to 200 servers</div>
          <div class="cell cell-basic"><span class="cross-icon">✕</span></div>
          <div class="cell cell-pro highlight-cell"><span class="check-icon">✓</span></div>
        </div>

        <!-- 20. Longer messages up to 4000 characters -->
        <div class="matrix-row">
          <div class="cell cell-feat">Longer messages up to 4000 characters</div>
          <div class="cell cell-basic"><span class="cross-icon">✕</span></div>
          <div class="cell cell-pro highlight-cell"><span class="check-icon">✓</span></div>
        </div>

        <!-- 21. 3 Speed friend passes -->
        <div class="matrix-row">
          <div class="cell cell-feat">3 Speed friend passes</div>
          <div class="cell cell-basic"><span class="cross-icon">✕</span></div>
          <div class="cell cell-pro highlight-cell"><span class="check-icon">✓</span></div>
        </div>

        <!-- 22. Keep Quest avatar decorations rewards longer -->
        <div class="matrix-row">
          <div class="cell cell-feat">Keep Quest avatar decorations rewards longer</div>
          <div class="cell cell-basic"><span class="cross-icon">✕</span></div>
          <div class="cell cell-pro highlight-cell"><span class="check-icon">✓</span></div>
        </div>
      </div>
    </div>

    <!-- Mascote Loqui ao final (como no Discord - Captura 6) -->
    <div class="mascot-section">
      <div class="mascot-sparkles">✨</div>
      <div class="mascot-avatar">🐸</div>
      <div class="mascot-sparkles">✨</div>
    </div>
  </section>

  <!-- 5. Barra Flutuante Inferior Fixa (Conforme Capturas de Tela) -->
  <aside class="sticky-action-pill-bar" aria-label="Ações de Assinatura">
    <button class="pill-btn pill-sub-btn" onclick={scrollToPlans}>
      <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
        <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2" />
      </svg>
      <span>Subscribe</span>
    </button>
    <button class="pill-btn pill-gift-btn" onclick={() => (isGiftModalOpen = true)}>
      <svg
        width="16"
        height="16"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="2"
      >
        <polyline points="20 12 20 22 4 22 4 12" />
        <rect x="2" y="7" width="20" height="5" />
        <line x1="12" y1="22" x2="12" y2="7" />
        <path d="M12 7H7.5a2.5 2.5 0 0 1 0-5C11 2 12 7 12 7z" />
        <path d="M12 7h4.5a2.5 2.5 0 0 0 0-5C13 2 12 7 12 7z" />
      </svg>
      <span>Gift Speed</span>
    </button>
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
          <LoquiLogo size={32} glow={true} />
          <h2>Gift Loqui Speed</h2>
          <p>Envie meses de Speed ou Speed Pro de presente para qualquer amigo no Loqui.</p>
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
                <span class="gt-price">$20.00</span>
              </button>
              <button
                class="gift-tier-opt"
                class:selected={giftSelectedTier === 'speed_pro'}
                onclick={() => (giftSelectedTier = 'speed_pro')}
              >
                <span class="gt-name">Speed Pro ⭐</span>
                <span class="gt-price">$50.00</span>
              </button>
            </div>

            <span class="field-title">Nome de usuário do amigo:</span>
            <input
              type="text"
              class="gift-input"
              placeholder="ex: amigogamer#1234"
              bind:value={giftRecipient}
            />

            <div class="gift-actions">
              <button class="gift-send-btn" onclick={handleSendGift}>Enviar Presente</button>
              <button class="gift-cancel-btn" onclick={() => (isGiftModalOpen = false)}>
                Cancelar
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
    flex: 1;
    background-color: #111214;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    align-items: center;
    color: #f2f3f5;
    padding-bottom: 90px;
    position: relative;
  }

  /* BARRA DE SUB-NAVEGAÇÃO SUPERIOR (Capturas 2 a 5) */
  .speed-subnav-bar {
    width: 100%;
    height: 48px;
    background-color: #0c0d0f;
    border-bottom: 1px solid #1e2024;
    padding: 0 20px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    position: sticky;
    top: 0;
    z-index: 50;
  }

  .subnav-left {
    display: flex;
    align-items: center;
    gap: 16px;
  }

  .subnav-logo {
    display: flex;
    align-items: center;
  }

  .subnav-tabs {
    display: flex;
    gap: 6px;
  }

  .subnav-tab-btn {
    background: transparent;
    border: none;
    color: #949ba4;
    font-size: 13px;
    font-weight: 600;
    padding: 6px 12px;
    border-radius: 6px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .subnav-tab-btn:hover {
    color: #ffffff;
    background: rgba(255, 255, 255, 0.06);
  }

  .subnav-tab-btn.active {
    color: #ffffff;
    background: rgba(255, 255, 255, 0.14);
  }

  .subnav-right {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .subnav-app-icons-btn {
    background: rgba(16, 185, 129, 0.15);
    color: #34d399;
    font-size: 13px;
    font-weight: 600;
    border: 1px solid rgba(16, 185, 129, 0.35);
    border-radius: 6px;
    padding: 6px 12px;
    display: flex;
    align-items: center;
    gap: 6px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .subnav-app-icons-btn:hover {
    background: rgba(16, 185, 129, 0.25);
    border-color: #34d399;
    color: #ffffff;
  }

  .subnav-wishlist-btn {
    background: transparent;
    border: none;
    color: #949ba4;
    cursor: pointer;
    padding: 6px;
    border-radius: 6px;
    display: flex;
    align-items: center;
  }

  .subnav-wishlist-btn:hover {
    color: #ffffff;
    background: rgba(255, 255, 255, 0.08);
  }

  .subnav-gift-btn {
    background: rgba(255, 255, 255, 0.08);
    color: #ffffff;
    font-size: 13px;
    font-weight: 600;
    border: 1px solid rgba(255, 255, 255, 0.15);
    border-radius: 6px;
    padding: 6px 14px;
    display: flex;
    align-items: center;
    gap: 6px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .subnav-gift-btn:hover {
    background: rgba(255, 255, 255, 0.15);
  }

  /* SEÇÕES WHAT'S NEW & BEST OF SPEED (Capturas 2 a 5) */
  .whats-new-section,
  .best-of-speed-section {
    width: 100%;
    max-width: 1000px;
    padding: 40px 24px 20px 24px;
    display: flex;
    flex-direction: column;
    gap: 20px;
  }

  .speed-section-title {
    font-size: 26px;
    font-weight: 900;
    color: #ffffff;
    text-align: center;
    letter-spacing: 0.5px;
    margin: 0 0 10px 0;
  }

  /* COD FEATURED CARD */
  .cod-featured-card {
    background: #181920;
    border: 1px solid #2b2d38;
    border-radius: 16px;
    padding: 32px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 24px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
  }

  @media (max-width: 860px) {
    .cod-featured-card {
      flex-direction: column;
    }
  }

  .cod-info-col {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 8px;
    max-width: 480px;
  }

  .cod-brand-badge {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 11px;
    font-weight: 800;
  }

  .cod-tag {
    color: #949ba4;
  }

  .mw4-tag {
    color: #fbbf24;
  }

  .cod-headline {
    font-size: 24px;
    font-weight: 900;
    color: #ffffff;
    margin: 0;
  }

  .cod-subtext {
    font-size: 14px;
    color: #949ba4;
    line-height: 1.5;
    margin: 0 0 12px 0;
  }

  .unlock-offer-btn {
    align-self: flex-start;
    background: #2b2d31;
    color: #ffffff;
    font-size: 13px;
    font-weight: 700;
    border: none;
    border-radius: 6px;
    padding: 10px 20px;
    cursor: pointer;
    transition: background 0.15s ease;
  }

  .unlock-offer-btn:hover {
    background: #3c3f47;
  }

  .cod-weapon-art {
    position: relative;
    width: 320px;
    height: 140px;
    background: radial-gradient(circle, #3b1054 0%, #0d0617 100%);
    border-radius: 12px;
    border: 1px solid #6b21a8;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    box-shadow: inset 0 0 20px rgba(168, 85, 247, 0.3);
  }

  .weapon-big-icon {
    font-size: 32px;
    color: #c084fc;
    filter: drop-shadow(0 0 10px #a855f7);
  }

  .blueprint-camo-badge {
    font-size: 9px;
    font-weight: 800;
    color: #e9d5ff;
    letter-spacing: 1px;
    margin-top: 8px;
  }

  /* DUO FEATURE GRID */
  .duo-feature-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 20px;
  }

  @media (max-width: 768px) {
    .duo-feature-grid {
      grid-template-columns: 1fr;
    }
  }

  .speed-duo-card {
    background: #181920;
    border: 1px solid #2b2d38;
    border-radius: 14px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.3);
  }

  .duo-art-box {
    height: 140px;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .vc-art-box {
    background: linear-gradient(135deg, #4a044e 0%, #831843 100%);
  }

  .vc-mini-preview {
    display: flex;
    gap: 8px;
  }

  .vc-mock-chip {
    background: rgba(0, 0, 0, 0.5);
    color: #ffffff;
    font-size: 11px;
    font-weight: 800;
    padding: 6px 12px;
    border-radius: 6px;
  }

  .vc-mock-chip.neon {
    background: #ec4899;
    box-shadow: 0 0 10px #ec4899;
  }

  .zip-art-box {
    background: radial-gradient(circle, #064e3b 0%, #09131d 100%);
  }

  .three-gems-cluster {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .emoji-explosion-art {
    background: radial-gradient(circle, #3b1054 0%, #110722 100%);
  }

  .burst-emojis {
    display: flex;
    align-items: center;
    gap: 16px;
    font-size: 32px;
  }

  .burst-item.b1 {
    font-size: 26px;
    font-weight: 900;
    color: #c084fc;
  }

  .space-mascot-art {
    background: radial-gradient(circle, #172554 0%, #030712 100%);
    position: relative;
  }

  .mascot-flight {
    font-size: 36px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
  }

  .live-tag {
    font-size: 9px;
    font-weight: 800;
    background: #ef4444;
    color: #ffffff;
    padding: 2px 6px;
    border-radius: 4px;
  }

  .duo-body {
    padding: 20px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .duo-heading {
    font-size: 18px;
    font-weight: 800;
    color: #ffffff;
    margin: 0;
  }

  .duo-copy {
    font-size: 13px;
    color: #949ba4;
    line-height: 1.5;
    margin: 0 0 10px 0;
  }

  .duo-copy a {
    color: #818cf8;
    text-decoration: underline;
  }

  .duo-action-btn {
    align-self: flex-start;
    background: #2b2d31;
    color: #ffffff;
    font-size: 13px;
    font-weight: 700;
    border: none;
    border-radius: 6px;
    padding: 8px 16px;
    cursor: pointer;
  }

  .duo-action-btn:hover {
    background: #3c3f47;
  }

  /* WIDE CARDS BEST OF SPEED */
  .feature-wide-card {
    background: #181920;
    border: 1px solid #2b2d38;
    border-radius: 16px;
    padding: 32px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 24px;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.35);
  }

  @media (max-width: 860px) {
    .feature-wide-card {
      flex-direction: column;
    }
  }

  .wide-info {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .wide-title {
    font-size: 22px;
    font-weight: 900;
    color: #ffffff;
    margin: 0;
  }

  .wide-desc {
    font-size: 14px;
    color: #949ba4;
    line-height: 1.5;
    margin: 0 0 12px 0;
  }

  .wide-action-btn {
    align-self: flex-start;
    background: #2b2d31;
    color: #ffffff;
    font-size: 13px;
    font-weight: 700;
    border: none;
    border-radius: 6px;
    padding: 8px 18px;
    cursor: pointer;
  }

  .wide-action-btn:hover {
    background: #3c3f47;
  }

  .space-actions-row {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-top: 4px;
  }

  .secondary-btn-space {
    background: rgba(16, 185, 129, 0.2);
    color: #34d399;
    border: 1px solid rgba(16, 185, 129, 0.4);
  }

  .secondary-btn-space:hover {
    background: rgba(16, 185, 129, 0.35);
    color: #ffffff;
  }

  .clickable-perk {
    cursor: pointer;
    transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
  }

  .clickable-perk:hover {
    transform: translateY(-2px);
    border-color: rgba(16, 185, 129, 0.4);
    box-shadow: 0 6px 16px rgba(0, 0, 0, 0.4);
  }

  .style-cards-stack {
    position: relative;
    width: 220px;
    height: 130px;
  }

  .profile-card-layer {
    position: absolute;
    width: 140px;
    height: 90px;
    border-radius: 8px;
    padding: 8px;
    font-size: 11px;
    font-weight: 800;
    color: #ffffff;
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.5);
  }

  .profile-card-layer.l1 {
    background: linear-gradient(135deg, #10b981, #065f46);
    top: 0;
    left: 0;
    z-index: 1;
  }

  .profile-card-layer.l2 {
    background: linear-gradient(135deg, #8b5cf6, #ec4899);
    top: 24px;
    left: 60px;
    z-index: 2;
  }

  .app-space-mock {
    width: 280px;
    height: 130px;
    background: #0f1015;
    border-radius: 10px;
    padding: 8px;
    border: 1px solid #282a35;
  }

  .window-nav-dots {
    display: flex;
    gap: 4px;
    margin-bottom: 8px;
  }

  .w-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
  }
  .w-dot.red { background: #ef4444; }
  .w-dot.yellow { background: #eab308; }
  .w-dot.green { background: #22c55e; }

  .window-mock-content {
    display: flex;
    gap: 8px;
  }

  .mock-chan-list {
    width: 60px;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .chan-pill {
    font-size: 8px;
    color: #949ba4;
    padding: 2px 4px;
    border-radius: 3px;
  }

  .chan-pill.active {
    background: #232733;
    color: #ffffff;
  }

  .mock-chat-preview {
    flex: 1;
    background: #171922;
    border-radius: 4px;
    padding: 6px;
  }

  .chat-msg-mock {
    font-size: 9px;
    color: #c084fc;
    font-weight: 700;
  }

  /* 1. Hero Banner */
  .speed-hero-banner {
    width: 100%;
    background: linear-gradient(135deg, #1e1b4b 0%, #311042 50%, #064e3b 100%);
    padding: 56px 24px 60px 24px;
    display: flex;
    justify-content: center;
    position: relative;
    overflow: hidden;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
  }

  .hero-bg-shapes {
    position: absolute;
    inset: 0;
    pointer-events: none;
  }

  .shape {
    position: absolute;
    border-radius: 50%;
    filter: blur(60px);
    opacity: 0.25;
  }

  .shape-1 {
    width: 320px;
    height: 320px;
    background: #10b981;
    top: -60px;
    left: -40px;
  }

  .shape-2 {
    width: 380px;
    height: 380px;
    background: #a855f7;
    bottom: -80px;
    right: -40px;
  }

  .hero-content {
    max-width: 680px;
    width: 100%;
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    position: relative;
    z-index: 2;
  }

  .hero-logo-row {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 16px;
  }

  .hero-badge-pill {
    background: rgba(16, 185, 129, 0.15);
    border: 1px solid rgba(16, 185, 129, 0.4);
    color: #34d399;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 0.1em;
    padding: 4px 12px;
    border-radius: 9999px;
  }

  .hero-main-title {
    font-size: 38px;
    font-weight: 900;
    letter-spacing: -0.02em;
    color: #ffffff;
    margin: 0 0 8px 0;
    text-shadow: 0 2px 10px rgba(0, 0, 0, 0.4);
  }

  .hero-pricing-subtitle {
    font-size: 16px;
    color: #d1d5db;
    margin: 0 0 24px 0;
  }

  .hero-action-buttons {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 24px;
  }

  .primary-hero-btn {
    background: #ffffff;
    color: #111827;
    font-size: 15px;
    font-weight: 700;
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 12px 28px;
    border-radius: 24px;
    border: none;
    cursor: pointer;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.3);
    transition: all 0.15s ease;
  }

  .primary-hero-btn:hover {
    transform: translateY(-2px);
    background: #f3f4f6;
  }

  .glass-hero-btn {
    background: rgba(255, 255, 255, 0.12);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255, 255, 255, 0.25);
    color: #ffffff;
    font-size: 15px;
    font-weight: 600;
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 12px 24px;
    border-radius: 24px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .glass-hero-btn:hover {
    background: rgba(255, 255, 255, 0.2);
  }

  .cycle-pill-toggle {
    display: flex;
    background: rgba(0, 0, 0, 0.35);
    padding: 4px;
    border-radius: 9999px;
    border: 1px solid rgba(255, 255, 255, 0.1);
  }

  .cycle-pill-btn {
    background: transparent;
    border: none;
    color: #9ca3af;
    font-size: 13px;
    font-weight: 600;
    padding: 6px 16px;
    border-radius: 9999px;
    cursor: pointer;
    display: flex;
    align-items: center;
    gap: 6px;
    transition: all 0.15s ease;
  }

  .cycle-pill-btn.active {
    background: rgba(255, 255, 255, 0.2);
    color: #ffffff;
  }

  .discount-badge {
    background: #10b981;
    color: #ffffff;
    font-size: 10px;
    font-weight: 800;
    padding: 2px 6px;
    border-radius: 9999px;
  }

  /* 2. Cards dos Dois Planos (Speed e Speed Pro) */
  .plans-cards-section {
    width: 100%;
    max-width: 960px;
    padding: 36px 20px 20px 20px;
  }

  .cards-duo-wrapper {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 24px;
  }

  @media (max-width: 768px) {
    .cards-duo-wrapper {
      grid-template-columns: 1fr;
    }
  }

  .plan-card {
    background: #1e1f22;
    border-radius: 14px;
    padding: 28px 24px;
    display: flex;
    flex-direction: column;
    position: relative;
    border: 1px solid rgba(255, 255, 255, 0.08);
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25);
  }

  /* Speed Basic Card */
  .speed-basic-card {
    border-top: 4px solid #00a8fc;
  }

  /* Speed Pro Card */
  .speed-pro-card {
    border: 2px solid #a855f7;
    background: linear-gradient(180deg, rgba(168, 85, 247, 0.08) 0%, #1e1f22 25%);
    box-shadow: 0 6px 28px rgba(168, 85, 247, 0.2);
  }

  .popular-ribbon {
    position: absolute;
    top: -12px;
    left: 50%;
    transform: translateX(-50%);
    background: linear-gradient(135deg, #a855f7, #ec4899);
    color: white;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 0.08em;
    padding: 3px 14px;
    border-radius: 9999px;
  }

  .plan-card-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 16px;
  }

  .plan-brand {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .plan-logo-wrap {
    width: 40px;
    height: 40px;
    border-radius: 8px;
    background: rgba(255, 255, 255, 0.06);
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .plan-logo-wrap.pro-logo {
    background: rgba(168, 85, 247, 0.15);
  }

  .plan-title-col {
    display: flex;
    flex-direction: column;
  }

  .plan-brand-name {
    font-size: 20px;
    font-weight: 900;
    letter-spacing: -0.01em;
    color: #f2f3f5;
  }

  .pro-gradient-text {
    background: linear-gradient(135deg, #a855f7, #ec4899);
    background-clip: text;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }

  .plan-brand-tier {
    font-size: 11px;
    font-weight: 800;
    color: #949ba4;
    letter-spacing: 0.06em;
  }

  .plan-mascot-art {
    font-size: 30px;
  }

  .plan-price-block {
    display: flex;
    align-items: baseline;
    gap: 4px;
    margin-bottom: 24px;
    padding-bottom: 16px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
  }

  .currency-symbol {
    font-size: 20px;
    font-weight: 700;
    color: #f2f3f5;
  }

  .price-number {
    font-size: 32px;
    font-weight: 900;
    color: #ffffff;
  }

  .price-cycle {
    font-size: 14px;
    color: #949ba4;
    margin-left: 2px;
  }

  .plan-features-list {
    list-style: none;
    padding: 0;
    margin: 0 0 28px 0;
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
    color: #dbdee1;
    line-height: 1.4;
  }

  .feat-icon {
    color: #00a8fc;
    flex-shrink: 0;
  }

  .feat-icon.pro-icon {
    color: #a855f7;
  }

  .feat-emoji {
    font-size: 16px;
    flex-shrink: 0;
  }

  .plan-subscribe-btn {
    width: 100%;
    padding: 13px 20px;
    border-radius: 8px;
    font-size: 15px;
    font-weight: 700;
    cursor: pointer;
    border: none;
    transition: all 0.15s ease;
  }

  .basic-btn {
    background: #00a8fc;
    color: #ffffff;
  }

  .basic-btn:hover {
    background: #0094df;
  }

  .basic-btn.subscribed {
    background: #23a55a;
    color: white;
  }

  .pro-btn {
    background: linear-gradient(135deg, #a855f7, #ec4899);
    color: #ffffff;
    box-shadow: 0 4px 14px rgba(168, 85, 247, 0.35);
  }

  .pro-btn:hover {
    opacity: 0.95;
    transform: translateY(-1px);
  }

  .pro-btn.subscribed {
    background: #23a55a;
    color: white;
  }

  /* 3. Favorite Perks Section (Capturas 2 e 3) */
  .favorite-perks-section {
    width: 100%;
    max-width: 960px;
    padding: 40px 20px;
  }

  .section-heading {
    font-size: 26px;
    font-weight: 800;
    text-align: center;
    color: #ffffff;
    margin: 0 0 32px 0;
  }

  .perks-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 20px;
  }

  @media (max-width: 768px) {
    .perks-grid {
      grid-template-columns: 1fr;
    }
  }

  .perk-card {
    background: #1e1f22;
    border-radius: 12px;
    overflow: hidden;
    border: 1px solid rgba(255, 255, 255, 0.06);
    display: flex;
    flex-direction: column;
  }

  .perk-preview-box {
    background: #18191c;
    height: 150px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-bottom: 1px solid rgba(255, 255, 255, 0.04);
  }

  .emoji-picker-mock,
  .video-preview-mock,
  .upload-preview-mock,
  .app-icons-mock-row,
  .reaction-anim-mock,
  .stickers-preview-row,
  .badge-mock-display,
  .soundboard-preview-mock {
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .emoji-picker-mock {
    flex-direction: column;
    gap: 8px;
    background: #2b2d31;
    padding: 10px 18px;
    border-radius: 8px;
  }

  .mock-tag {
    font-size: 10px;
    font-weight: 800;
    color: #949ba4;
    letter-spacing: 0.06em;
  }

  .emojis-preview-row {
    font-size: 22px;
    display: flex;
    gap: 8px;
  }

  .video-preview-mock {
    flex-direction: column;
    gap: 8px;
  }

  .stream-badge-pill {
    background: #e11d48;
    color: white;
    font-size: 10px;
    font-weight: 800;
    padding: 2px 8px;
    border-radius: 4px;
  }

  .game-screen-mock {
    display: flex;
    align-items: center;
    gap: 10px;
    background: #2b2d31;
    padding: 10px 16px;
    border-radius: 8px;
  }

  .ultra-hd-label {
    font-size: 11px;
    font-weight: 800;
    color: #34d399;
  }

  .upload-preview-mock .file-card-mock {
    display: flex;
    align-items: center;
    gap: 10px;
    background: #2b2d31;
    padding: 10px 16px;
    border-radius: 8px;
  }

  .file-icon {
    font-size: 24px;
  }

  .file-info-col {
    display: flex;
    flex-direction: column;
  }

  .file-name {
    font-size: 13px;
    font-weight: 600;
    color: #f2f3f5;
  }

  .file-size {
    font-size: 11px;
    color: #10b981;
    font-weight: 600;
  }

  .app-icons-carousel-mock {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 6px;
    background: #2b2d31;
    border-radius: 14px;
    overflow-x: auto;
    max-width: 90%;
  }

  .mini-app-icon {
    width: 36px;
    height: 36px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.3);
  }

  .reaction-anim-mock {
    gap: 8px;
  }

  .reaction-bubble {
    background: #2b2d31;
    border: 1px solid rgba(255, 255, 255, 0.1);
    padding: 6px 12px;
    border-radius: 9999px;
    font-size: 13px;
    font-weight: 700;
    color: #f2f3f5;
  }

  .stickers-preview-row {
    gap: 16px;
    font-size: 32px;
  }

  .badge-mock-display {
    display: flex;
    align-items: center;
    gap: 12px;
    background: #2b2d31;
    padding: 10px 18px;
    border-radius: 8px;
  }

  .speed-badge-large {
    background: #064e3b;
    padding: 6px;
    border-radius: 8px;
  }

  .subscriber-name-preview {
    font-size: 15px;
    font-weight: 700;
    color: #f2f3f5;
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .badge-tag {
    background: #10b981;
    color: #ffffff;
    font-size: 10px;
    font-weight: 900;
    padding: 2px 6px;
    border-radius: 4px;
  }

  .soundboard-preview-mock {
    gap: 8px;
    flex-wrap: wrap;
    max-width: 240px;
  }

  .sound-chip {
    background: #2b2d31;
    font-size: 12px;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 6px;
    color: #dbdee1;
  }

  .perk-content {
    padding: 20px;
  }

  .perk-title {
    font-size: 17px;
    font-weight: 700;
    color: #f2f3f5;
    margin: 0 0 6px 0;
  }

  .perk-desc {
    font-size: 13px;
    color: #949ba4;
    line-height: 1.45;
    margin: 0;
  }

  /* 4. Pick Plan Matrix Section (Capturas 4, 5 e 6) */
  .pick-plan-section {
    width: 100%;
    max-width: 960px;
    padding: 20px 20px 40px 20px;
  }

  .comparison-matrix-card {
    background: #1e1f22;
    border-radius: 12px;
    border: 1px solid rgba(255, 255, 255, 0.08);
    overflow: hidden;
  }

  .matrix-header-row {
    display: grid;
    grid-template-columns: 2fr 1fr 1fr;
    background: #18191c;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
  }

  .matrix-col {
    padding: 20px;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }

  .col-title {
    font-size: 15px;
    font-weight: 700;
    color: #f2f3f5;
  }

  .col-basic,
  .col-pro {
    align-items: center;
    text-align: center;
  }

  .col-pro.active-pro-col {
    position: relative;
    border-left: 2px solid #a855f7;
    border-right: 2px solid #a855f7;
    background: rgba(168, 85, 247, 0.05);
  }

  .pro-ribbon-tag {
    position: absolute;
    top: 0;
    left: 50%;
    transform: translateX(-50%);
    background: #a855f7;
    color: white;
    font-size: 9px;
    font-weight: 800;
    letter-spacing: 0.08em;
    padding: 2px 10px;
    border-bottom-left-radius: 6px;
    border-bottom-right-radius: 6px;
  }

  .col-brand-header {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 4px;
  }

  .brand-text {
    font-size: 17px;
    font-weight: 900;
    color: #f2f3f5;
  }

  .pro-text {
    background: linear-gradient(135deg, #a855f7, #ec4899);
    background-clip: text;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }

  .col-price-tag {
    font-size: 13px;
    font-weight: 600;
    color: #949ba4;
  }

  .col-price-tag.pro-price {
    color: #a855f7;
    font-weight: 700;
  }

  .matrix-rows-list {
    display: flex;
    flex-direction: column;
  }

  .matrix-row {
    display: grid;
    grid-template-columns: 2fr 1fr 1fr;
    border-bottom: 1px solid rgba(255, 255, 255, 0.04);
  }

  .cell {
    padding: 14px 20px;
    display: flex;
    align-items: center;
    font-size: 13px;
  }

  .cell-feat {
    color: #dbdee1;
    font-weight: 500;
  }

  .cell-basic {
    justify-content: center;
    color: #949ba4;
  }

  .cell-pro {
    justify-content: center;
    color: #f2f3f5;
  }

  .highlight-cell {
    border-left: 2px solid #a855f7;
    border-right: 2px solid #a855f7;
    background: rgba(168, 85, 247, 0.04);
  }

  .bold-val {
    font-weight: 700;
    color: #ffffff;
  }

  .check-icon {
    color: #23a55a;
    font-size: 16px;
    font-weight: 800;
  }

  .cross-icon {
    color: #4e5058;
    font-size: 14px;
    font-weight: 600;
  }

  /* Mascote frog no rodapé */
  .mascot-section {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 12px;
    margin-top: 36px;
  }

  .mascot-avatar {
    font-size: 42px;
    filter: drop-shadow(0 4px 10px rgba(0, 0, 0, 0.3));
  }

  .mascot-sparkles {
    font-size: 20px;
    color: #fbbf24;
  }

  /* 5. Barra Fixa Inferior */
  .sticky-action-pill-bar {
    position: fixed;
    bottom: 24px;
    left: 50%;
    transform: translateX(-50%);
    z-index: 100;
    display: flex;
    align-items: center;
    background: rgba(30, 31, 34, 0.92);
    backdrop-filter: blur(12px);
    padding: 6px;
    border-radius: 9999px;
    border: 1px solid rgba(255, 255, 255, 0.15);
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.5);
    gap: 8px;
  }

  .pill-btn {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 8px 20px;
    border-radius: 9999px;
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
    border: none;
    transition: all 0.15s ease;
  }

  .pill-sub-btn {
    background: #ffffff;
    color: #111827;
  }

  .pill-sub-btn:hover {
    background: #e5e7eb;
  }

  .pill-gift-btn {
    background: rgba(255, 255, 255, 0.1);
    color: #ffffff;
    border: 1px solid rgba(255, 255, 255, 0.15);
  }

  .pill-gift-btn:hover {
    background: rgba(255, 255, 255, 0.18);
  }

  /* Modal de Presente */
  .gift-modal-backdrop {
    position: fixed;
    inset: 0;
    z-index: 10000;
    background: rgba(0, 0, 0, 0.7);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px;
  }

  .gift-modal-card {
    background: #2b2d31;
    border-radius: 12px;
    padding: 28px;
    width: 100%;
    max-width: 440px;
    box-shadow: 0 10px 40px rgba(0, 0, 0, 0.6);
    border: 1px solid rgba(255, 255, 255, 0.08);
  }

  .gift-modal-header {
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    margin-bottom: 20px;
  }

  .gift-modal-header h2 {
    font-size: 20px;
    font-weight: 800;
    color: #f2f3f5;
    margin: 10px 0 6px 0;
  }

  .gift-modal-header p {
    font-size: 13px;
    color: #949ba4;
    margin: 0;
    line-height: 1.4;
  }

  .gift-plan-selector {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    margin: 10px 0 16px 0;
  }

  .gift-tier-opt {
    background: #1e1f22;
    border: 2px solid transparent;
    padding: 12px;
    border-radius: 8px;
    display: flex;
    flex-direction: column;
    align-items: center;
    cursor: pointer;
  }

  .gift-tier-opt.selected {
    border-color: #a855f7;
    background: rgba(168, 85, 247, 0.1);
  }

  .gt-name {
    font-size: 14px;
    font-weight: 700;
    color: #f2f3f5;
  }

  .gt-price {
    font-size: 13px;
    color: #949ba4;
  }

  .field-title {
    font-size: 12px;
    font-weight: 700;
    color: #949ba4;
    text-transform: uppercase;
    display: block;
    margin-bottom: 6px;
  }

  .gift-input {
    width: 100%;
    background: #1e1f22;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 6px;
    padding: 10px 14px;
    color: #f2f3f5;
    font-size: 14px;
    margin-bottom: 20px;
  }

  .gift-input:focus {
    outline: none;
    border-color: #5865f2;
  }

  .gift-actions {
    display: flex;
    justify-content: flex-end;
    gap: 10px;
  }

  .gift-send-btn {
    background: #5865f2;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 10px 18px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
  }

  .gift-send-btn:hover {
    background: #4752c4;
  }

  .gift-cancel-btn {
    background: transparent;
    border: none;
    color: #949ba4;
    font-size: 14px;
    cursor: pointer;
    padding: 10px 14px;
  }

  .gift-cancel-btn:hover {
    color: #f23f43;
  }

  .gift-success-box {
    background: rgba(35, 165, 90, 0.15);
    border: 1px solid #23a55a;
    color: #23a55a;
    padding: 16px;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 600;
    text-align: center;
  }
</style>
