<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import ZipGem from '../common/ZipGem.svelte';
  import LoquiLogo from '../common/LoquiLogo.svelte';

  let activeShopTab = $state<'featured' | 'zip' | 'games'>('featured');
  let searchQuery = $state('');
  let selectedCategory = $state('all');
  let selectedGame = $state('Bloons TD 6');
  let sortBy = $state<'popular' | 'price-asc' | 'newest'>('popular');

  // Modal de Compra e Preview de Item
  interface ShopItem {
    id: string;
    title: string;
    priceBrl?: number;
    priceZip?: number;
    discountPercent?: number;
    type: 'bundle' | 'avatar-deco' | 'profile-effect' | 'in-game' | 'badge';
    badgeLabel?: string;
    iconEmoji: string;
    colorAccent?: string;
  }

  let previewItem = $state<ShopItem | null>(null);
  let purchaseSuccess = $state(false);

  const FEATURED_ZZZ_ITEMS: ShopItem[] = [
    {
      id: 'zzz_1',
      title: '3pc Hoshimi Miyabi Bundle',
      priceBrl: 49.9,
      discountPercent: 43,
      type: 'bundle',
      iconEmoji: '🦊',
      colorAccent: '#38bdf8',
    },
    {
      id: 'zzz_2',
      title: '3pc Ellen Joe Bundle',
      priceBrl: 49.9,
      discountPercent: 43,
      type: 'bundle',
      iconEmoji: '🦈',
      colorAccent: '#f43f5e',
    },
    {
      id: 'zzz_3',
      title: 'Burnice White',
      priceBrl: 28.99,
      type: 'avatar-deco',
      iconEmoji: '🔥',
      colorAccent: '#f59e0b',
    },
    {
      id: 'zzz_4',
      title: 'Eous',
      priceBrl: 28.99,
      type: 'avatar-deco',
      iconEmoji: '🐰',
      colorAccent: '#fb923c',
    },
  ];

  const POPULAR_STYLE_ITEMS: ShopItem[] = [
    {
      id: 'st_1',
      title: '4pc Dark Moon Bundle',
      priceBrl: 72.9,
      discountPercent: 37,
      type: 'bundle',
      iconEmoji: '🌘',
      colorAccent: '#38bdf8',
    },
    {
      id: 'st_2',
      title: '4pc Deadpool Bundle',
      priceBrl: 72.9,
      discountPercent: 37,
      type: 'bundle',
      iconEmoji: '⚔️',
      colorAccent: '#ef4444',
    },
    {
      id: 'st_3',
      title: '4pc Rose Filigree Bundle',
      priceBrl: 45.99,
      type: 'bundle',
      iconEmoji: '🌹',
      colorAccent: '#e879f9',
    },
    {
      id: 'st_4',
      title: '3pc Butterfly Waltz Bundle',
      priceBrl: 39.9,
      discountPercent: 30,
      type: 'bundle',
      iconEmoji: '🦋',
      colorAccent: '#c084fc',
    },
    {
      id: 'st_5',
      title: 'Dark Moon',
      priceBrl: 28.99,
      type: 'avatar-deco',
      iconEmoji: '🌙',
      colorAccent: '#94a3b8',
    },
    {
      id: 'st_6',
      title: '3pc Snow Leopard Bundle',
      priceBrl: 39.9,
      discountPercent: 30,
      type: 'bundle',
      iconEmoji: '🐆',
      colorAccent: '#cbd5e1',
    },
    {
      id: 'st_7',
      title: '4pc Dark Roses Bundle (Black)',
      priceBrl: 45.99,
      discountPercent: 39,
      type: 'bundle',
      iconEmoji: '🥀',
      colorAccent: '#475569',
    },
    {
      id: 'st_8',
      title: 'Dark Moon Crows',
      priceBrl: 28.99,
      type: 'avatar-deco',
      iconEmoji: '🦅',
      colorAccent: '#64748b',
    },
    {
      id: 'st_9',
      title: '3pc Wolf Moon Bundle',
      priceBrl: 39.9,
      discountPercent: 30,
      type: 'bundle',
      iconEmoji: '🐺',
      colorAccent: '#60a5fa',
    },
    {
      id: 'st_10',
      title: '3pc Stalkers Bundle',
      priceBrl: 39.9,
      discountPercent: 30,
      type: 'bundle',
      iconEmoji: '👁️',
      colorAccent: '#a855f7',
    },
    {
      id: 'st_11',
      title: 'Trapped Souls',
      priceBrl: 19.0,
      type: 'avatar-deco',
      iconEmoji: '👻',
      colorAccent: '#94a3b8',
    },
    {
      id: 'st_12',
      title: 'Always Watching',
      priceBrl: 19.0,
      type: 'avatar-deco',
      iconEmoji: '👁️‍🗨️',
      colorAccent: '#f43f5e',
    },
    {
      id: 'st_13',
      title: '4pc The Entity Bundle',
      priceBrl: 72.9,
      discountPercent: 37,
      type: 'bundle',
      iconEmoji: '🕸️',
      colorAccent: '#f97316',
    },
    {
      id: 'st_14',
      title: '4pc Solar Eclipse Bundle',
      priceBrl: 45.99,
      discountPercent: 39,
      type: 'bundle',
      iconEmoji: '☀️',
      colorAccent: '#eab308',
    },
    {
      id: 'st_15',
      title: 'Angry Cat Deco',
      priceBrl: 19.0,
      type: 'avatar-deco',
      iconEmoji: '💢',
      colorAccent: '#ef4444',
    },
    {
      id: 'st_16',
      title: 'Cat Ears',
      priceBrl: 19.0,
      type: 'avatar-deco',
      iconEmoji: '🐱',
      colorAccent: '#f472b6',
    },
    {
      id: 'st_17',
      title: '4pc Jackalope Bundle',
      priceBrl: 45.99,
      discountPercent: 39,
      type: 'bundle',
      iconEmoji: '🦌',
      colorAccent: '#10b981',
    },
    {
      id: 'st_18',
      title: 'Angel Halo & Wings',
      priceBrl: 19.0,
      type: 'avatar-deco',
      iconEmoji: '😇',
      colorAccent: '#fef08a',
    },
    {
      id: 'st_19',
      title: '3pc Bloodweb Bundle',
      priceBrl: 49.9,
      discountPercent: 43,
      type: 'bundle',
      iconEmoji: '🕷️',
      colorAccent: '#dc2626',
    },
    {
      id: 'st_20',
      title: 'Nevermore Raven',
      priceBrl: 19.0,
      type: 'avatar-deco',
      iconEmoji: '🪶',
      colorAccent: '#475569',
    },
    {
      id: 'st_21',
      title: 'Symbiote Border',
      priceBrl: 28.99,
      type: 'avatar-deco',
      iconEmoji: '🖤',
      colorAccent: '#1e293b',
    },
    {
      id: 'st_22',
      title: '4pc Lord Hades Bundle',
      priceBrl: 45.99,
      discountPercent: 39,
      type: 'bundle',
      iconEmoji: '🔥',
      colorAccent: '#06b6d4',
    },
    {
      id: 'st_23',
      title: 'Mariposa Wings',
      priceBrl: 19.0,
      type: 'avatar-deco',
      iconEmoji: '💜',
      colorAccent: '#c084fc',
    },
    {
      id: 'st_24',
      title: 'Venom Claws',
      priceBrl: 28.99,
      type: 'avatar-deco',
      iconEmoji: '⚡',
      colorAccent: '#0f172a',
    },
  ];

  const ZIP_SHOP_EXCLUSIVES: ShopItem[] = [
    {
      id: 'zip_ex_1',
      title: '3-Day Speed Credit',
      priceZip: 1400,
      badgeLabel: 'ZIP EXCLUSIVE',
      type: 'in-game',
      iconEmoji: '⚡',
      colorAccent: '#38bdf8',
    },
    {
      id: 'zip_ex_2',
      title: 'Zip Apprentice Badge',
      priceZip: 120,
      badgeLabel: 'ZIP EXCLUSIVE',
      type: 'badge',
      iconEmoji: '💠',
      colorAccent: '#10b981',
    },
    {
      id: 'zip_ex_3',
      title: '3pc Infinite Swirl Bundle',
      priceZip: 8900,
      discountPercent: 15,
      badgeLabel: 'ZIP EXCLUSIVE',
      type: 'bundle',
      iconEmoji: '🌀',
      colorAccent: '#a855f7',
    },
    {
      id: 'zip_ex_4',
      title: 'Magic Mists',
      priceZip: 3500,
      badgeLabel: 'ZIP EXCLUSIVE',
      type: 'avatar-deco',
      iconEmoji: '🌫️',
      colorAccent: '#818cf8',
    },
  ];

  const ZIP_WORTHY_PICKS: ShopItem[] = [
    {
      id: 'zw_1',
      title: 'North America',
      priceZip: 4100,
      type: 'avatar-deco',
      iconEmoji: '🌎',
      colorAccent: '#3b82f6',
    },
    {
      id: 'zw_2',
      title: 'Panda Onesie',
      priceZip: 4100,
      type: 'avatar-deco',
      iconEmoji: '🐼',
      colorAccent: '#e2e8f0',
    },
    {
      id: 'zw_3',
      title: 'Uzbekistan Flag Banner',
      priceZip: 4100,
      type: 'avatar-deco',
      iconEmoji: '🇺🇿',
      colorAccent: '#06b6d4',
    },
    {
      id: 'zw_4',
      title: 'Lover Girl Autumn',
      priceZip: 4100,
      type: 'avatar-deco',
      iconEmoji: '🌸',
      colorAccent: '#f472b6',
    },
    {
      id: 'zw_5',
      title: 'Neon Cat Hoodie',
      priceZip: 4100,
      type: 'avatar-deco',
      iconEmoji: '🐱',
      colorAccent: '#a855f7',
    },
    {
      id: 'zw_6',
      title: 'Heartbloom Glow',
      priceZip: 4100,
      type: 'avatar-deco',
      iconEmoji: '💖',
      colorAccent: '#ec4899',
    },
    {
      id: 'zw_7',
      title: 'Twilight Galaxy',
      priceZip: 4100,
      type: 'avatar-deco',
      iconEmoji: '🌌',
      colorAccent: '#6366f1',
    },
    {
      id: 'zw_8',
      title: 'Ki Detonate Lightning',
      priceZip: 4100,
      type: 'avatar-deco',
      iconEmoji: '⚡',
      colorAccent: '#eab308',
    },
    {
      id: 'zw_9',
      title: 'Electric Aura',
      priceZip: 4100,
      type: 'avatar-deco',
      iconEmoji: '🔮',
      colorAccent: '#8b5cf6',
    },
    {
      id: 'zw_10',
      title: '3pc Busy Bee Bundle',
      priceZip: 11000,
      discountPercent: 11,
      type: 'bundle',
      iconEmoji: '🐝',
      colorAccent: '#fbbf24',
    },
    {
      id: 'zw_11',
      title: 'Aquarius Waves',
      priceZip: 4100,
      type: 'avatar-deco',
      iconEmoji: '♒',
      colorAccent: '#38bdf8',
    },
    {
      id: 'zw_12',
      title: '2pc Mix String Lights Bundle',
      priceZip: 7600,
      discountPercent: 7,
      type: 'bundle',
      iconEmoji: '💡',
      colorAccent: '#f43f5e',
    },
    {
      id: 'zw_13',
      title: 'Moon Essence',
      priceZip: 4100,
      type: 'avatar-deco',
      iconEmoji: '🌙',
      colorAccent: '#c084fc',
    },
    {
      id: 'zw_14',
      title: 'Black Widow Spider',
      priceZip: 4100,
      type: 'avatar-deco',
      iconEmoji: '🕷️',
      colorAccent: '#06b6d4',
    },
    {
      id: 'zw_15',
      title: 'Neon Glow Ring',
      priceZip: 4100,
      type: 'avatar-deco',
      iconEmoji: '⭕',
      colorAccent: '#ec4899',
    },
    {
      id: 'zw_16',
      title: '2pc Blue Mooncaps Bundle',
      priceZip: 7600,
      discountPercent: 7,
      type: 'bundle',
      iconEmoji: '🍄',
      colorAccent: '#38bdf8',
    },
  ];

  const BLOONS_ITEMS: ShopItem[] = [
    {
      id: 'btd_1',
      title: 'Skywarden Unlock Pack',
      priceBrl: 40.69,
      type: 'in-game',
      iconEmoji: '🐒',
      colorAccent: '#fbbf24',
    },
    {
      id: 'btd_2',
      title: 'Desperado Monkey Unlock Pack',
      priceBrl: 40.69,
      type: 'in-game',
      iconEmoji: '🤠',
      colorAccent: '#f97316',
    },
    {
      id: 'btd_3',
      title: 'Mermonkey Unlock Pack',
      priceBrl: 40.69,
      type: 'in-game',
      iconEmoji: '🧜',
      colorAccent: '#06b6d4',
    },
    {
      id: 'btd_4',
      title: 'Dartling Gunner Unlock Pack',
      priceBrl: 40.69,
      type: 'in-game',
      iconEmoji: '🔫',
      colorAccent: '#10b981',
    },
    {
      id: 'btd_5',
      title: 'Beast Handler Unlock Pack',
      priceBrl: 40.69,
      type: 'in-game',
      iconEmoji: '🐗',
      colorAccent: '#b45309',
    },
    {
      id: 'btd_6',
      title: 'Masters of the Universe Pack',
      priceBrl: 254.61,
      type: 'in-game',
      iconEmoji: '👑',
      colorAccent: '#818cf8',
    },
    {
      id: 'btd_7',
      title: 'Heroes and Skins pack 2',
      priceBrl: 203.68,
      type: 'in-game',
      iconEmoji: '🦸',
      colorAccent: '#ec4899',
    },
    {
      id: 'btd_8',
      title: 'Benjamin Hero Bundle',
      priceBrl: 25.42,
      type: 'in-game',
      iconEmoji: '🎧',
      colorAccent: '#eab308',
    },
    {
      id: 'btd_9',
      title: 'Ezili Hero Bundle',
      priceBrl: 25.42,
      type: 'in-game',
      iconEmoji: '🔮',
      colorAccent: '#a855f7',
    },
    {
      id: 'btd_10',
      title: 'Churchill Hero Bundle',
      priceBrl: 25.42,
      type: 'in-game',
      iconEmoji: '🚜',
      colorAccent: '#22c55e',
    },
    {
      id: 'btd_11',
      title: 'Pat Fusty Hero Bundle',
      priceBrl: 25.42,
      type: 'in-game',
      iconEmoji: '🐻',
      colorAccent: '#f59e0b',
    },
    {
      id: 'btd_12',
      title: 'Rogue Legends Map Pack',
      priceBrl: 50.88,
      type: 'in-game',
      iconEmoji: '🗺️',
      colorAccent: '#38bdf8',
    },
    {
      id: 'btd_13',
      title: 'Sauda Hero Bundle',
      priceBrl: 35.6,
      type: 'in-game',
      iconEmoji: '⚔️',
      colorAccent: '#f43f5e',
    },
    {
      id: 'btd_14',
      title: 'Portable Lake Pro Pack',
      priceBrl: 20.32,
      type: 'in-game',
      iconEmoji: '🏊',
      colorAccent: '#06b6d4',
    },
    {
      id: 'btd_15',
      title: 'Double Cash Mode',
      priceBrl: 91.63,
      type: 'in-game',
      iconEmoji: '🪙',
      colorAccent: '#eab308',
    },
  ];

  const MONKEY_MONEY_PACKS: ShopItem[] = [
    {
      id: 'mm_1',
      title: '1000 Monkey Money',
      priceBrl: 10.14,
      type: 'in-game',
      iconEmoji: '💵',
      colorAccent: '#10b981',
    },
    {
      id: 'mm_2',
      title: '3500 Monkey Money',
      priceBrl: 25.42,
      type: 'in-game',
      iconEmoji: '🛒',
      colorAccent: '#10b981',
    },
    {
      id: 'mm_3',
      title: '16000 Monkey Money',
      priceBrl: 101.81,
      type: 'in-game',
      iconEmoji: '🏦',
      colorAccent: '#10b981',
    },
    {
      id: 'mm_4',
      title: '50000 Monkey Money',
      priceBrl: 254.61,
      type: 'in-game',
      iconEmoji: '💎',
      colorAccent: '#10b981',
    },
  ];

  function openPreview(item: ShopItem) {
    previewItem = item;
    purchaseSuccess = false;
  }

  function handleBuyWithZip(item: ShopItem) {
    const cost = item.priceZip || 0;
    const currentZip = appState.currentUser.zip || 0;
    if (currentZip >= cost) {
      appState.updateProfile({ zip: currentZip - cost });
      purchaseSuccess = true;
    } else {
      alert(
        `Você tem ${currentZip} Zip. Este item custa ${cost} Zip.\nComplete mais missões na aba Quests para ganhar Zip!`,
      );
    }
  }

  function handleBuyWithMoney(item: ShopItem) {
    purchaseSuccess = true;
  }
</script>

<div class="shop-container" role="main" aria-label="Loqui Shop">
  <!-- BARRA SUPERIOR DE NAVEGAÇÃO DA LOJA (Conforme Capturas 4 a 15) -->
  <header class="shop-top-bar">
    <div class="shop-nav-left">
      <div class="shop-brand-icon">
        <svg
          width="22"
          height="22"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
        >
          <path d="M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4Z" />
          <line x1="3" y1="6" x2="21" y2="6" />
          <path d="M16 10a4 4 0 0 1-8 0" />
        </svg>
      </div>

      <nav class="shop-tabs-nav" aria-label="Abas da Loja">
        <button
          class="shop-tab-btn"
          class:active={activeShopTab === 'featured'}
          onclick={() => (activeShopTab = 'featured')}
        >
          Featured
        </button>

        <button
          class="shop-tab-btn"
          class:active={activeShopTab === 'zip'}
          onclick={() => (activeShopTab = 'zip')}
        >
          <ZipGem size={16} glow={true} />
          <span>Zip Shop</span>
        </button>

        <button
          class="shop-tab-btn"
          class:active={activeShopTab === 'games'}
          onclick={() => (activeShopTab = 'games')}
        >
          <span>Game Shops</span>
          <span class="dropdown-arrow">▾</span>
        </button>
      </nav>
    </div>

    <!-- DIREITA: BUSCA, WISHLIST E SALDO ZIP -->
    <div class="shop-nav-right">
      <div class="shop-search-box">
        <svg
          width="15"
          height="15"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
        >
          <circle cx="11" cy="11" r="8" />
          <line x1="21" y1="21" x2="16.65" y2="16.65" />
        </svg>
        <input
          type="text"
          placeholder="Search the Shop"
          bind:value={searchQuery}
          class="shop-search-input"
        />
      </div>

      <button
        class="shop-icon-btn"
        title="Sua Lista de Desejos"
        onclick={() => alert('Abrindo sua lista de desejos!')}
      >
        <svg
          width="18"
          height="18"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
        >
          <path
            d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"
          />
        </svg>
      </button>

      <button
        class="zip-balance-pill"
        onclick={() => (activeShopTab = 'zip')}
        title="Seu saldo de Zip - Ganhe mais em Quests!"
      >
        <ZipGem size={18} glow={true} />
        <span class="zip-amount">{appState.currentUser.zip ?? 0}</span>
      </button>
    </div>
  </header>

  <!-- CORPO PRINCIPAL DA LOJA -->
  <div class="shop-content-scroll">
    <!-- ==================== ABA 1: FEATURED ==================== -->
    {#if activeShopTab === 'featured'}
      <!-- HERO BANNER: ZENLESS ZONE ZERO (Conforme Captura 4) -->
      <section class="zzz-hero-banner">
        <div class="zzz-banner-overlay"></div>
        <div class="zzz-content">
          <div class="zzz-logo-group">
            <span class="zzz-tagline">WELCOME TO NEW ERIDU</span>
            <h1 class="zzz-title">ZENLESS ZONE ZERO</h1>
          </div>
          <button
            class="shop-collection-btn"
            onclick={() => alert('Visualizando coleção Zenless Zone Zero!')}
          >
            Shop the Collection
          </button>
        </div>

        <!-- Carrossel de 4 Itens Zenless Zone Zero -->
        <div class="zzz-cards-row">
          {#each FEATURED_ZZZ_ITEMS as item}
            <button class="shop-item-card zzz-card" onclick={() => openPreview(item)}>
              <div class="item-preview-box" style="background: {item.colorAccent}15;">
                <div class="mock-avatar-preview">
                  <span class="deco-emoji">{item.iconEmoji}</span>
                </div>
              </div>
              <div class="item-info">
                <span class="item-title">{item.title}</span>
                <div class="price-row">
                  <span class="item-price">R${item.priceBrl?.toFixed(2)}</span>
                  {#if item.discountPercent}
                    <span class="discount-pill">(-{item.discountPercent}%)</span>
                  {/if}
                </div>
              </div>
            </button>
          {/each}
        </div>
      </section>

      <!-- BANNERS PROMOCIONAIS DUPLOS: DEADPOOL/WOLVERINE E DEAD BY DAYLIGHT (Conforme Captura 4) -->
      <div class="promo-duo-banners">
        <div class="duo-banner deadpool-banner">
          <div class="duo-content">
            <span class="duo-brand">MARVEL</span>
            <h2 class="duo-title">DEADPOOL / WOLVERINE</h2>
            <button class="take-me-there-btn" onclick={() => alert('Coleção Deadpool & Wolverine')}>
              Take me there
            </button>
          </div>
          <div class="duo-art">⚔️ 🟡</div>
        </div>

        <div class="duo-banner dbd-banner">
          <div class="duo-content">
            <span class="duo-brand">BEHAVIOUR</span>
            <h2 class="duo-title">DEAD BY DAYLIGHT</h2>
            <button class="take-me-there-btn" onclick={() => alert('Coleção Dead by Daylight')}>
              Take me there
            </button>
          </div>
          <div class="duo-art">🪓 🕸️</div>
        </div>
      </div>

      <!-- SEÇÃO FIND YOUR STYLE (Conforme Capturas 5 a 8) -->
      <section class="find-style-section">
        <div class="style-header-row">
          <h2 class="section-title">Find your style</h2>
          <div class="sort-controls">
            <label class="sort-label" for="sort-select">Sort by</label>
            <select id="sort-select" bind:value={sortBy} class="sort-select">
              <option value="popular">Popular</option>
              <option value="price-asc">Price: Low to High</option>
              <option value="newest">Newest</option>
            </select>
            <button
              class="shuffle-btn"
              onclick={() => alert('Reordenando catálogo aleatoriamente!')}
            >
              Shuffle!
            </button>
          </div>
        </div>

        <!-- Grid de Itens Populares -->
        <div class="items-catalog-grid">
          {#each POPULAR_STYLE_ITEMS as item}
            <button class="catalog-card" onclick={() => openPreview(item)}>
              <div class="catalog-art-wrap" style="border-color: {item.colorAccent}30;">
                <div class="avatar-ring-mock">
                  <div class="avatar-inner-circle">
                    <LoquiLogo size={28} glow={false} />
                  </div>
                  <span class="avatar-overlay-deco">{item.iconEmoji}</span>
                </div>
              </div>

              <div class="catalog-meta">
                <span class="catalog-item-name">{item.title}</span>
                <div class="catalog-price-row">
                  {#if item.priceZip}
                    <div class="zip-tag">
                      <ZipGem size={14} />
                      <span>{item.priceZip}</span>
                    </div>
                  {:else}
                    <span class="brl-price">R${item.priceBrl?.toFixed(2)}</span>
                  {/if}
                  {#if item.discountPercent}
                    <span class="catalog-discount">(-{item.discountPercent}%)</span>
                  {/if}
                </div>
              </div>
            </button>
          {/each}
        </div>

        <!-- Rodapé do Catálogo: Shop All -->
        <div class="shop-all-footer">
          <span class="there-is-more">There's so much more</span>
          <button class="shop-all-btn" onclick={() => alert('Carregando todos os 500+ itens!')}>
            Shop All
          </button>
        </div>
      </section>

      <!-- ==================== ABA 2: ZIP SHOP ==================== -->
    {:else if activeShopTab === 'zip'}
      <!-- HERO LOQUI ZIP (Conforme Captura 9) -->
      <section class="zip-shop-hero">
        <div class="zip-hero-bg"></div>
        <div class="zip-hero-content">
          <div class="zip-hero-left">
            <h1 class="zip-hero-heading">Introducing Loqui Zip</h1>
            <p class="zip-hero-lead">Reward Your Play. Earn through Quests. Spend in the Shop.</p>
          </div>
          <button class="go-quest-btn" onclick={() => appState.setHomeTab('quests')}>
            Go to Quest Home
          </button>
        </div>

        <!-- 4 Cards Exclusivos do Zip Shop (Captura 9) -->
        <div class="zip-exclusives-row">
          {#each ZIP_SHOP_EXCLUSIVES as item}
            <button class="shop-item-card zip-exclusive-card" onclick={() => openPreview(item)}>
              <span class="exclusive-pill">{item.badgeLabel}</span>
              <div class="item-preview-box">
                <span class="deco-emoji large">{item.iconEmoji}</span>
              </div>
              <div class="item-info">
                <span class="item-title">{item.title}</span>
                <div class="price-row">
                  <div class="zip-tag">
                    <ZipGem size={16} glow={true} />
                    <span>{item.priceZip}</span>
                  </div>
                  {#if item.discountPercent}
                    <span class="discount-pill">(-{item.discountPercent}%)</span>
                  {/if}
                </div>
              </div>
            </button>
          {/each}
        </div>
      </section>

      <!-- BANNER EXPLICATIVO: What can I get with Zip? -->
      <section class="what-is-zip-banner">
        <div class="wiz-content">
          <h2 class="wiz-title">What can I get with Zip?</h2>
          <p class="wiz-desc">
            Spend Zip on special exclusives or grab your favorites from the main Shop.
            <a href="#quests" onclick={() => appState.setHomeTab('quests')}>
              Saiba mais em Quests.
            </a>
          </p>
        </div>
        <div class="wiz-art">
          <ZipGem size={64} glow={true} />
        </div>
      </section>

      <!-- GRADE DE PRODUTOS COMPRÁVEIS COM ZIP (Capturas 10 a 13) -->
      <section class="zip-picks-section">
        <div class="style-header-row">
          <h2 class="section-title">Zip-Worthy Popular Picks</h2>
          <div class="sort-controls">
            <label class="sort-label" for="sort-zip-select">Sort by</label>
            <select id="sort-zip-select" bind:value={sortBy} class="sort-select">
              <option value="popular">Popular</option>
              <option value="price-asc">Zip: Low to High</option>
            </select>
          </div>
        </div>

        <div class="items-catalog-grid">
          {#each ZIP_WORTHY_PICKS as item}
            <button class="catalog-card" onclick={() => openPreview(item)}>
              <div class="catalog-art-wrap">
                <div class="avatar-ring-mock">
                  <div class="avatar-inner-circle">
                    <LoquiLogo size={28} glow={false} />
                  </div>
                  <span class="avatar-overlay-deco">{item.iconEmoji}</span>
                </div>
              </div>

              <div class="catalog-meta">
                <span class="catalog-item-name">{item.title}</span>
                <div class="catalog-price-row">
                  <div class="zip-tag">
                    <ZipGem size={15} glow={true} />
                    <span>{item.priceZip} Zip</span>
                  </div>
                  {#if item.discountPercent}
                    <span class="catalog-discount">(-{item.discountPercent}%)</span>
                  {/if}
                </div>
              </div>
            </button>
          {/each}
        </div>
      </section>

      <!-- ==================== ABA 3: GAME SHOPS ==================== -->
    {:else if activeShopTab === 'games'}
      <!-- LOJA DE JOGOS (BLOONS TD 6 - Conforme Capturas 14 e 15) -->
      <section class="game-shop-header">
        <div class="game-selector-row">
          <span class="game-selector-label">Game Shop:</span>
          <select bind:value={selectedGame} class="game-select-input">
            <option value="Bloons TD 6">🎈 Bloons TD 6</option>
            <option value="Arknights Endfield">🦊 Arknights Endfield</option>
            <option value="PUBG">🪖 PUBG BATTLEGROUNDS</option>
          </select>
        </div>
      </section>

      <!-- ITENS BLOONS TD 6 POPULARES -->
      <section class="game-items-section">
        <h2 class="section-title">Popular in {selectedGame}</h2>
        <div class="items-catalog-grid">
          {#each BLOONS_ITEMS as item}
            <button class="catalog-card game-item-card" onclick={() => openPreview(item)}>
              <span class="in-game-tag">In-game item</span>
              <div class="game-art-box">
                <span class="game-emoji">{item.iconEmoji}</span>
              </div>
              <div class="catalog-meta">
                <span class="catalog-item-name">{item.title}</span>
                <span class="brl-price">R${item.priceBrl?.toFixed(2)}</span>
              </div>
            </button>
          {/each}
        </div>
      </section>

      <!-- MONKEY MONEY PACKS (Captura 15) -->
      <section class="monkey-money-section">
        <h2 class="section-title">Monkey Money Currency</h2>
        <div class="items-catalog-grid">
          {#each MONKEY_MONEY_PACKS as item}
            <button class="catalog-card money-card" onclick={() => openPreview(item)}>
              <span class="in-game-tag">In-game item</span>
              <div class="game-art-box">
                <span class="game-emoji">{item.iconEmoji}</span>
              </div>
              <div class="catalog-meta">
                <span class="catalog-item-name">{item.title}</span>
                <span class="brl-price">R${item.priceBrl?.toFixed(2)}</span>
              </div>
            </button>
          {/each}
        </div>
      </section>
    {/if}
  </div>

  <!-- MODAL DE PREVIEW E COMPRA DE ITEM -->
  {#if previewItem}
    <div class="preview-backdrop" onclick={() => (previewItem = null)} role="presentation">
      <!-- svelte-ignore a11y_click_events_have_key_events -->
      <div
        class="preview-modal"
        onclick={(e) => e.stopPropagation()}
        role="dialog"
        tabindex="-1"
        aria-label="Detalhes do item da loja"
      >
        <button class="close-modal-btn" onclick={() => (previewItem = null)}>✕</button>

        <div class="modal-body-layout">
          <!-- Lado Esquerdo: Preview no Avatar do Usuário -->
          <div class="modal-left-preview">
            <div class="avatar-preview-stage">
              <img src={appState.currentUser.avatarUrl} alt="Avatar" class="stage-avatar-img" />
              <div class="stage-deco-overlay">
                <span class="stage-emoji">{previewItem.iconEmoji}</span>
              </div>
            </div>
            <span class="stage-hint">Preview ao vivo no seu perfil</span>
          </div>

          <!-- Lado Direito: Informações e Compra -->
          <div class="modal-right-info">
            <span class="item-type-tag">{previewItem.type.toUpperCase()}</span>
            <h3 class="modal-item-title">{previewItem.title}</h3>

            <p class="modal-item-desc">
              Decoração e efeito visual colecionável para seu perfil no Loqui. Use em todos os
              servidores e canais de voz sem limites!
            </p>

            <div class="modal-price-block">
              {#if previewItem.priceZip}
                <div class="modal-zip-price">
                  <ZipGem size={24} glow={true} />
                  <span class="modal-zip-val">{previewItem.priceZip} Zip</span>
                </div>
              {:else}
                <div class="modal-brl-price">
                  <span>R$ {previewItem.priceBrl?.toFixed(2)}</span>
                </div>
              {/if}
            </div>

            {#if purchaseSuccess}
              <div class="purchase-success-alert">
                🎉 Item Adquirido com Sucesso! Equipado no seu perfil.
              </div>
            {:else}
              <div class="modal-actions-col">
                {#if previewItem.priceZip}
                  <button
                    class="buy-zip-btn"
                    onclick={() => previewItem && handleBuyWithZip(previewItem)}
                  >
                    <ZipGem size={18} /> Comprar com {previewItem.priceZip} Zip
                  </button>
                {:else}
                  <button
                    class="buy-real-btn"
                    onclick={() => previewItem && handleBuyWithMoney(previewItem)}
                  >
                    Comprar por R$ {previewItem.priceBrl?.toFixed(2)}
                  </button>
                  <button
                    class="gift-btn"
                    onclick={() => alert('Presenteando este item para um amigo!')}
                  >
                    🎁 Presentear Amigo
                  </button>
                {/if}
              </div>
            {/if}
          </div>
        </div>
      </div>
    </div>
  {/if}
</div>

<style>
  .shop-container {
    flex: 1;
    display: flex;
    flex-direction: column;
    min-width: 0;
    height: 100%;
    background-color: var(--bg-chat, #101115);
    color: #f3f4f6;
    overflow: hidden;
  }

  /* BARRA SUPERIOR */
  .shop-top-bar {
    height: 48px;
    padding: 0 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    background-color: var(--bg-sidebar-channels, #0a0b0e);
    border-bottom: 1px solid var(--border-subtle, #1a1c22);
    flex-shrink: 0;
  }

  .shop-nav-left {
    display: flex;
    align-items: center;
    gap: 16px;
  }

  .shop-brand-icon {
    color: #949ba4;
    display: flex;
    align-items: center;
  }

  .shop-tabs-nav {
    display: flex;
    gap: 6px;
  }

  .shop-tab-btn {
    background: transparent;
    border: none;
    color: #949ba4;
    font-size: 14px;
    font-weight: 600;
    padding: 6px 12px;
    border-radius: 6px;
    cursor: pointer;
    display: flex;
    align-items: center;
    gap: 6px;
    transition: all 0.15s ease;
  }

  .shop-tab-btn:hover {
    color: #f3f4f6;
    background: rgba(255, 255, 255, 0.05);
  }

  .shop-tab-btn.active {
    color: #ffffff;
    background: rgba(255, 255, 255, 0.12);
  }

  .dropdown-arrow {
    font-size: 10px;
    opacity: 0.7;
  }

  /* DIREITA: BUSCA E SALDO */
  .shop-nav-right {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .shop-search-box {
    display: flex;
    align-items: center;
    gap: 8px;
    background: #1e1f22;
    border: 1px solid #2b2d31;
    border-radius: 6px;
    padding: 4px 10px;
    color: #949ba4;
  }

  .shop-search-input {
    background: transparent;
    border: none;
    outline: none;
    color: #f3f4f6;
    font-size: 13px;
    width: 140px;
  }

  .shop-icon-btn {
    background: transparent;
    border: none;
    color: #949ba4;
    cursor: pointer;
    padding: 6px;
    border-radius: 6px;
    display: flex;
    align-items: center;
    transition:
      background 0.15s,
      color 0.15s;
  }

  .shop-icon-btn:hover {
    background: rgba(255, 255, 255, 0.08);
    color: #ffffff;
  }

  .zip-balance-pill {
    display: flex;
    align-items: center;
    gap: 6px;
    background: rgba(16, 185, 129, 0.12);
    border: 1px solid rgba(16, 185, 129, 0.35);
    padding: 4px 12px;
    border-radius: 16px;
    cursor: pointer;
    transition: all 0.2s ease;
  }

  .zip-balance-pill:hover {
    background: rgba(16, 185, 129, 0.22);
    border-color: #10b981;
    transform: translateY(-1px);
  }

  .zip-amount {
    font-size: 13px;
    font-weight: 700;
    color: #34d399;
  }

  /* SCROLL CONTENT */
  .shop-content-scroll {
    flex: 1;
    overflow-y: auto;
    padding: 24px;
    display: flex;
    flex-direction: column;
    gap: 32px;
  }

  /* ZENLESS ZONE ZERO HERO */
  .zzz-hero-banner {
    position: relative;
    border-radius: 16px;
    background: linear-gradient(135deg, #09090b 0%, #1e1b4b 50%, #064e3b 100%);
    border: 1px solid #334155;
    padding: 32px;
    display: flex;
    flex-direction: column;
    gap: 24px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.4);
  }

  .zzz-content {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .zzz-tagline {
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2px;
    color: #22d3ee;
  }

  .zzz-title {
    font-size: 32px;
    font-weight: 900;
    color: #ffffff;
    margin: 4px 0 0 0;
  }

  .shop-collection-btn {
    background: #ffffff;
    color: #09090b;
    font-size: 13px;
    font-weight: 700;
    border: none;
    border-radius: 8px;
    padding: 10px 20px;
    cursor: pointer;
    transition: transform 0.15s ease;
  }

  .shop-collection-btn:hover {
    transform: scale(1.03);
  }

  .zzz-cards-row {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
  }

  @media (max-width: 980px) {
    .zzz-cards-row {
      grid-template-columns: repeat(2, 1fr);
    }
  }

  .shop-item-card {
    background: #181920;
    border: 1px solid #272a33;
    border-radius: 12px;
    padding: 14px;
    cursor: pointer;
    display: flex;
    flex-direction: column;
    gap: 12px;
    transition:
      transform 0.2s ease,
      border-color 0.2s ease;
    text-align: left;
  }

  .shop-item-card:hover {
    transform: translateY(-3px);
    border-color: #5865f2;
  }

  .item-preview-box {
    height: 120px;
    border-radius: 8px;
    background: #23272f;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .mock-avatar-preview {
    width: 64px;
    height: 64px;
    border-radius: 50%;
    background: #2b2d31;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 2px solid #475569;
  }

  .deco-emoji {
    font-size: 32px;
  }

  .deco-emoji.large {
    font-size: 48px;
  }

  .item-info {
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .item-title {
    font-size: 14px;
    font-weight: 600;
    color: #f3f4f6;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .price-row {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .item-price {
    font-size: 13px;
    font-weight: 700;
    color: #ffffff;
  }

  .discount-pill {
    background: rgba(34, 197, 94, 0.2);
    color: #4ade80;
    font-size: 11px;
    font-weight: 700;
    padding: 1px 6px;
    border-radius: 4px;
  }

  /* PROMO DUO BANNERS */
  .promo-duo-banners {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 20px;
  }

  @media (max-width: 860px) {
    .promo-duo-banners {
      grid-template-columns: 1fr;
    }
  }

  .duo-banner {
    border-radius: 14px;
    padding: 24px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.3);
  }

  .deadpool-banner {
    background: linear-gradient(135deg, #7f1d1d 0%, #450a0a 100%);
    border: 1px solid #b91c1c;
  }

  .dbd-banner {
    background: linear-gradient(135deg, #431407 0%, #1c1917 100%);
    border: 1px solid #78350f;
  }

  .duo-brand {
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1.5px;
    color: rgba(255, 255, 255, 0.7);
  }

  .duo-title {
    font-size: 20px;
    font-weight: 900;
    color: #ffffff;
    margin: 4px 0 14px 0;
  }

  .take-me-there-btn {
    background: #ffffff;
    color: #09090b;
    font-size: 12px;
    font-weight: 700;
    border: none;
    border-radius: 6px;
    padding: 8px 16px;
    cursor: pointer;
  }

  .duo-art {
    font-size: 48px;
    opacity: 0.85;
  }

  /* FIND YOUR STYLE SECTION */
  .find-style-section {
    display: flex;
    flex-direction: column;
    gap: 18px;
  }

  .style-header-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .section-title {
    font-size: 20px;
    font-weight: 800;
    color: #ffffff;
    margin: 0;
  }

  .sort-controls {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .sort-label {
    font-size: 13px;
    color: #949ba4;
  }

  .sort-select {
    background: #1e1f22;
    border: 1px solid #2b2d31;
    color: #f3f4f6;
    font-size: 13px;
    padding: 6px 10px;
    border-radius: 6px;
    cursor: pointer;
  }

  .shuffle-btn {
    background: #2b2d31;
    color: #f3f4f6;
    font-size: 13px;
    font-weight: 600;
    border: none;
    padding: 6px 14px;
    border-radius: 6px;
    cursor: pointer;
  }

  /* CATALOG GRID */
  .items-catalog-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
  }

  @media (max-width: 1100px) {
    .items-catalog-grid {
      grid-template-columns: repeat(3, 1fr);
    }
  }

  @media (max-width: 768px) {
    .items-catalog-grid {
      grid-template-columns: repeat(2, 1fr);
    }
  }

  .catalog-card {
    background: #181920;
    border: 1px solid #23272f;
    border-radius: 12px;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 12px;
    cursor: pointer;
    transition:
      transform 0.2s,
      border-color 0.2s;
    text-align: left;
  }

  .catalog-card:hover {
    transform: translateY(-3px);
    border-color: #5865f2;
  }

  .catalog-art-wrap {
    height: 120px;
    background: #111216;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 1px solid #202227;
  }

  .avatar-ring-mock {
    position: relative;
    width: 64px;
    height: 64px;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .avatar-inner-circle {
    width: 52px;
    height: 52px;
    border-radius: 50%;
    background: #272a33;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .avatar-overlay-deco {
    position: absolute;
    top: -4px;
    right: -4px;
    font-size: 26px;
  }

  .catalog-meta {
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .catalog-item-name {
    font-size: 14px;
    font-weight: 600;
    color: #f3f4f6;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .catalog-price-row {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .brl-price {
    font-size: 13px;
    font-weight: 700;
    color: #ffffff;
  }

  .catalog-discount {
    font-size: 11px;
    font-weight: 700;
    color: #4ade80;
  }

  .zip-tag {
    display: flex;
    align-items: center;
    gap: 4px;
    font-size: 13px;
    font-weight: 700;
    color: #34d399;
  }

  .shop-all-footer {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 32px 0 16px 0;
    gap: 12px;
  }

  .there-is-more {
    font-size: 14px;
    color: #949ba4;
  }

  .shop-all-btn {
    background: #5865f2;
    color: #ffffff;
    font-size: 14px;
    font-weight: 700;
    border: none;
    border-radius: 8px;
    padding: 10px 32px;
    cursor: pointer;
  }

  /* ZIP SHOP HERO */
  .zip-shop-hero {
    position: relative;
    border-radius: 16px;
    background: linear-gradient(135deg, #064e3b 0%, #0f172a 50%, #1e1b4b 100%);
    border: 1px solid #10b981;
    padding: 32px;
    display: flex;
    flex-direction: column;
    gap: 24px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.4);
  }

  .zip-hero-content {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .zip-hero-heading {
    font-size: 32px;
    font-weight: 900;
    color: #ffffff;
    margin: 0;
  }

  .zip-hero-lead {
    font-size: 14px;
    color: #6ee7b7;
    margin: 4px 0 0 0;
  }

  .go-quest-btn {
    background: #10b981;
    color: #022c22;
    font-size: 13px;
    font-weight: 800;
    border: none;
    border-radius: 8px;
    padding: 10px 20px;
    cursor: pointer;
    box-shadow: 0 4px 12px rgba(16, 185, 129, 0.4);
  }

  .zip-exclusives-row {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
  }

  .zip-exclusive-card {
    position: relative;
    background: #0f172a;
    border-color: #047857;
  }

  .exclusive-pill {
    position: absolute;
    top: 8px;
    left: 8px;
    font-size: 9px;
    font-weight: 800;
    background: rgba(16, 185, 129, 0.2);
    border: 1px solid #10b981;
    color: #34d399;
    padding: 2px 6px;
    border-radius: 4px;
    letter-spacing: 0.5px;
  }

  .what-is-zip-banner {
    background: #15102a;
    border: 1px solid #3b2865;
    border-radius: 14px;
    padding: 24px 32px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .wiz-title {
    font-size: 20px;
    font-weight: 800;
    color: #ffffff;
    margin: 0 0 6px 0;
  }

  .wiz-desc {
    font-size: 13px;
    color: #cbd5e1;
    margin: 0;
  }

  .wiz-desc a {
    color: #34d399;
    text-decoration: underline;
  }

  /* GAME SHOPS */
  .game-shop-header {
    background: #181920;
    border: 1px solid #23272f;
    border-radius: 12px;
    padding: 16px;
  }

  .game-selector-row {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .game-selector-label {
    font-size: 14px;
    font-weight: 700;
    color: #f3f4f6;
  }

  .game-select-input {
    background: #101115;
    border: 1px solid #2b2d31;
    color: #ffffff;
    font-size: 14px;
    font-weight: 600;
    padding: 6px 14px;
    border-radius: 6px;
    cursor: pointer;
  }

  .game-item-card {
    position: relative;
  }

  .in-game-tag {
    font-size: 10px;
    color: #949ba4;
    text-transform: uppercase;
    font-weight: 700;
  }

  .game-art-box {
    height: 100px;
    background: #111216;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .game-emoji {
    font-size: 42px;
  }

  /* MODAL PREVIEW */
  .preview-backdrop {
    position: fixed;
    inset: 0;
    z-index: 10000;
    background: rgba(0, 0, 0, 0.75);
    backdrop-filter: blur(4px);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px;
  }

  .preview-modal {
    position: relative;
    width: 100%;
    max-width: 540px;
    background: #181920;
    border: 1px solid #2f333d;
    border-radius: 14px;
    padding: 28px;
    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.6);
  }

  .close-modal-btn {
    position: absolute;
    top: 14px;
    right: 14px;
    background: transparent;
    border: none;
    color: #949ba4;
    font-size: 18px;
    cursor: pointer;
  }

  .modal-body-layout {
    display: flex;
    gap: 24px;
  }

  .modal-left-preview {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 10px;
  }

  .avatar-preview-stage {
    position: relative;
    width: 110px;
    height: 110px;
    border-radius: 50%;
    background: #23272f;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.5);
  }

  .stage-avatar-img {
    width: 90px;
    height: 90px;
    border-radius: 50%;
    object-fit: cover;
  }

  .stage-deco-overlay {
    position: absolute;
    top: -6px;
    right: -6px;
    font-size: 38px;
    filter: drop-shadow(0 2px 6px rgba(0, 0, 0, 0.6));
  }

  .stage-hint {
    font-size: 11px;
    color: #949ba4;
  }

  .modal-right-info {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .item-type-tag {
    font-size: 10px;
    font-weight: 800;
    color: #5865f2;
    letter-spacing: 1px;
  }

  .modal-item-title {
    font-size: 18px;
    font-weight: 800;
    color: #ffffff;
    margin: 0;
  }

  .modal-item-desc {
    font-size: 12px;
    color: #949ba4;
    line-height: 1.5;
    margin: 0;
  }

  .modal-price-block {
    margin: 10px 0;
  }

  .modal-zip-price {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .modal-zip-val {
    font-size: 20px;
    font-weight: 900;
    color: #34d399;
  }

  .modal-brl-price {
    font-size: 20px;
    font-weight: 900;
    color: #ffffff;
  }

  .modal-actions-col {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .buy-zip-btn {
    background: #10b981;
    color: #022c22;
    font-size: 14px;
    font-weight: 800;
    border: none;
    border-radius: 8px;
    padding: 10px;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
  }

  .buy-real-btn {
    background: #5865f2;
    color: #ffffff;
    font-size: 14px;
    font-weight: 700;
    border: none;
    border-radius: 8px;
    padding: 10px;
    cursor: pointer;
  }

  .gift-btn {
    background: #2b2d31;
    color: #ffffff;
    font-size: 13px;
    font-weight: 600;
    border: none;
    border-radius: 8px;
    padding: 8px;
    cursor: pointer;
  }

  .purchase-success-alert {
    background: rgba(16, 185, 129, 0.2);
    border: 1px solid #10b981;
    color: #34d399;
    font-size: 13px;
    font-weight: 600;
    padding: 10px;
    border-radius: 6px;
    text-align: center;
  }
</style>
