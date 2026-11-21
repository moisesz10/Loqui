<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import { persistenceService } from '../../services/persistence-service';
  import { soundService } from '../../services/sound-service';
  import ZipGem from '../common/ZipGem.svelte';
  import LoquiLogo from '../common/LoquiLogo.svelte';
  import {
    type ShopItem,
    LOQUI_FEATURED_BUNDLES,
    LOQUI_AVATAR_FRAMES,
    LOQUI_PROFILE_EFFECTS,
    LOQUI_SOUNDPACKS,
    LOQUI_ZIP_REWARDS,
  } from '../../domain/data/shop-catalog';

  let activeShopTab = $state<'featured' | 'zip' | 'cosmetics' | 'soundpacks'>('featured');
  let searchQuery = $state('');
  let previewItem = $state<ShopItem | null>(null);
  let purchaseSuccess = $state(false);

  function openPreview(item: ShopItem) {
    previewItem = item;
    purchaseSuccess = false;
  }

  function closePreview() {
    previewItem = null;
    purchaseSuccess = false;
  }

  function handleBuyWithZip(item: ShopItem) {
    const cost = item.priceZip || 0;
    const currentZip = appState.currentUser.zip || 0;
    if (currentZip >= cost) {
      appState.updateProfile({ zip: currentZip - cost });
      persistenceService.saveUserProfile(appState.currentUser);
      purchaseSuccess = true;
      soundService.playAchievement();
    } else {
      alert(
        `Você tem ${currentZip} Zip. Este item custa ${cost} Zip.\nComplete mais missões na aba Quests para ganhar Zip gratuitamente!`
      );
    }
  }

  function handleBuyWithMoney(item: ShopItem) {
    purchaseSuccess = true;
    soundService.playAchievement();
  }

  // Filtragem de busca
  function filterItems(items: ShopItem[]) {
    if (!searchQuery.trim()) return items;
    const q = searchQuery.toLowerCase();
    return items.filter(
      (item) =>
        item.title.toLowerCase().includes(q) ||
        item.description.toLowerCase().includes(q) ||
        (item.subtitle && item.subtitle.toLowerCase().includes(q))
    );
  }
</script>

<div class="shop-container" role="main" aria-label="Loqui Marketplace">
  <!-- BARRA SUPERIOR DE NAVEGAÇÃO DA LOJA -->
  <header class="shop-top-bar">
    <div class="shop-nav-left">
      <div class="shop-brand-chip">
        <LoquiLogo size={22} glow={true} />
        <span class="shop-brand-name">Loqui Store</span>
      </div>

      <nav class="shop-tabs-nav" aria-label="Abas da Loja">
        <button
          class="shop-tab-btn"
          class:active={activeShopTab === 'featured'}
          onclick={() => (activeShopTab = 'featured')}
        >
          <span>Destaques & Bundles</span>
        </button>

        <button
          class="shop-tab-btn"
          class:active={activeShopTab === 'zip'}
          onclick={() => (activeShopTab = 'zip')}
        >
          <ZipGem size={16} glow={true} />
          <span>Loja de Recompensas Zip</span>
        </button>

        <button
          class="shop-tab-btn"
          class:active={activeShopTab === 'cosmetics'}
          onclick={() => (activeShopTab = 'cosmetics')}
        >
          <span>Molduras & Efeitos</span>
        </button>

        <button
          class="shop-tab-btn"
          class:active={activeShopTab === 'soundpacks'}
          onclick={() => (activeShopTab = 'soundpacks')}
        >
          <span>Soundpacks de Voz</span>
        </button>
      </nav>
    </div>

    <!-- DIREITA: BUSCA E SALDO DE MOEDAS ZIP -->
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
          placeholder="Buscar no catálogo..."
          bind:value={searchQuery}
          class="shop-search-input"
        />
      </div>

      <button
        class="zip-balance-pill"
        onclick={() => (activeShopTab = 'zip')}
        title="Seu saldo de Zip - Ganhe mais cumprindo Quests!"
      >
        <ZipGem size={18} glow={true} />
        <span class="zip-amount">{appState.currentUser.zip ?? 0}</span>
        <span class="zip-label">ZIP</span>
      </button>
    </div>
  </header>

  <!-- CORPO PRINCIPAL DA LOJA -->
  <div class="shop-content-scroll">
    <!-- ==================== ABA 1: FEATURED (DESTAQUES) ==================== -->
    {#if activeShopTab === 'featured'}
      <!-- Hero Banner da Loja -->
      <section class="shop-hero-banner">
        <div class="hero-left-content">
          <span class="hero-pill">LANÇAMENTO OFICIAL</span>
          <h1 class="hero-title">Coleção Loqui Speed Cyberpunk</h1>
          <p class="hero-desc">
            Equipe a nova moldura Speed Emerald e o efeito High-Voltage Lightning no seu perfil.
            Disponível com 35% de desconto para assinantes e resgatável com Zip!
          </p>
          <div class="hero-actions">
            <button
              class="hero-primary-btn"
              onclick={() => openPreview(LOQUI_FEATURED_BUNDLES[0])}
            >
              Explorar Coleção
            </button>
            <button
              class="hero-secondary-btn"
              onclick={() => appState.setHomeTab('speed')}
            >
              Ver Vantagens Speed
            </button>
          </div>
        </div>
        <div class="hero-right-badge">
          <LoquiLogo size={90} glow={true} />
        </div>
      </section>

      <!-- Grade de Pacotes em Destaque -->
      <section class="shop-section">
        <div class="section-header">
          <h2 class="section-title">Pacotes & Bundles Exclusivos</h2>
          <span class="section-subtitle">Conjuntos completos de personalização com desconto especial</span>
        </div>

        <div class="bundles-grid">
          {#each filterItems(LOQUI_FEATURED_BUNDLES) as item (item.id)}
            <div
              class="bundle-card"
              style="border-top: 3px solid {item.colorAccent};"
              role="button"
              tabindex="0"
              onclick={() => openPreview(item)}
              onkeydown={(e) => e.key === 'Enter' && openPreview(item)}
            >
              <div class="card-top-row">
                <span class="card-badge" style="background: {item.colorAccent}22; color: {item.colorAccent}; border-color: {item.colorAccent}44;">
                  {item.badgeLabel}
                </span>
                {#if item.discountPercent}
                  <span class="discount-pill">-{item.discountPercent}%</span>
                {/if}
              </div>

              <div class="bundle-icon-wrap" style="background: {item.colorAccent}15; border-color: {item.colorAccent}33;">
                <span class="bundle-icon">{item.iconEmoji}</span>
              </div>

              <div class="bundle-info">
                <h3 class="bundle-title">{item.title}</h3>
                {#if item.subtitle}
                  <span class="bundle-subtitle">{item.subtitle}</span>
                {/if}
                <p class="bundle-desc">{item.description}</p>
              </div>

              <div class="card-bottom-pricing">
                <div class="price-stack">
                  {#if item.priceBrl}
                    <span class="price-money">R$ {item.priceBrl.toFixed(2).replace('.', ',')}</span>
                  {/if}
                  {#if item.priceZip}
                    <div class="price-zip-row">
                      <ZipGem size={14} />
                      <span class="price-zip-num">{item.priceZip.toLocaleString()} Zip</span>
                    </div>
                  {/if}
                </div>
                <button class="preview-cta-btn">Provar</button>
              </div>
            </div>
          {/each}
        </div>
      </section>

    <!-- ==================== ABA 2: LOJA DE RECOMPENSAS ZIP ==================== -->
    {:else if activeShopTab === 'zip'}
      <section class="zip-hero-card">
        <div class="zip-hero-info">
          <div class="zip-title-row">
            <ZipGem size={28} glow={true} />
            <h2 class="zip-hero-title">Loja de Resgate de Zip</h2>
          </div>
          <p class="zip-hero-sub">
            Gaste os Zip que você conquistou jogando e cumprindo Quests. Todos os itens aqui são
            desbloqueados 100% grátis com seu tempo de jogo!
          </p>
        </div>
        <div class="zip-balance-large">
          <span class="balance-tag">SEU SALDO ATUAL:</span>
          <div class="balance-number-row">
            <ZipGem size={26} glow={true} />
            <span class="balance-val">{appState.currentUser.zip ?? 0}</span>
          </div>
          <button class="get-more-zip-btn" onclick={() => appState.setHomeTab('quests')}>
            + Ganhar mais Zip em Quests
          </button>
        </div>
      </section>

      <section class="shop-section">
        <div class="section-header">
          <h2 class="section-title">Recompensas e Vouchers Disponíveis</h2>
          <span class="section-subtitle">Resgate agora e equipe imediatamente no seu perfil</span>
        </div>

        <div class="items-catalog-grid">
          {#each filterItems(LOQUI_ZIP_REWARDS) as item (item.id)}
            <div
              class="catalog-item-card"
              role="button"
              tabindex="0"
              onclick={() => openPreview(item)}
              onkeydown={(e) => e.key === 'Enter' && openPreview(item)}
            >
              <div class="item-icon-box" style="background: {item.colorAccent}15; border-color: {item.colorAccent}44;">
                <span class="item-emoji">{item.iconEmoji}</span>
              </div>
              <div class="item-details">
                <div class="item-header-meta">
                  {#if item.badgeLabel}
                    <span class="zip-card-badge">{item.badgeLabel}</span>
                  {/if}
                </div>
                <h4 class="item-name">{item.title}</h4>
                <p class="item-desc">{item.description}</p>
                <div class="item-buy-row">
                  <div class="zip-cost">
                    <ZipGem size={16} glow={true} />
                    <span>{item.priceZip?.toLocaleString()} Zip</span>
                  </div>
                  <button class="buy-chip-btn">Resgatar</button>
                </div>
              </div>
            </div>
          {/each}
        </div>
      </section>

    <!-- ==================== ABA 3: MOLDURAS & EFEITOS ==================== -->
    {:else if activeShopTab === 'cosmetics'}
      <section class="shop-section">
        <div class="section-header">
          <h2 class="section-title">Molduras de Avatar Loqui</h2>
          <span class="section-subtitle">Anéis de iluminação neon e molduras de prestígio para seu avatar</span>
        </div>

        <div class="items-catalog-grid">
          {#each filterItems(LOQUI_AVATAR_FRAMES) as item (item.id)}
            <div
              class="catalog-item-card"
              role="button"
              tabindex="0"
              onclick={() => openPreview(item)}
              onkeydown={(e) => e.key === 'Enter' && openPreview(item)}
            >
              <div class="item-icon-box" style="background: {item.colorAccent}15; border-color: {item.colorAccent}44;">
                <span class="item-emoji">{item.iconEmoji}</span>
              </div>
              <div class="item-details">
                <h4 class="item-name">{item.title}</h4>
                <p class="item-desc">{item.description}</p>
                <div class="item-buy-row">
                  <span class="price-money">R$ {item.priceBrl?.toFixed(2).replace('.', ',')}</span>
                  <button class="buy-chip-btn">Provar</button>
                </div>
              </div>
            </div>
          {/each}
        </div>
      </section>

      <section class="shop-section">
        <div class="section-header">
          <h2 class="section-title">Efeitos de Cartão de Perfil</h2>
          <span class="section-subtitle">Animações de alta fidelidade renderizadas no fundo do seu perfil</span>
        </div>

        <div class="items-catalog-grid">
          {#each filterItems(LOQUI_PROFILE_EFFECTS) as item (item.id)}
            <div
              class="catalog-item-card"
              role="button"
              tabindex="0"
              onclick={() => openPreview(item)}
              onkeydown={(e) => e.key === 'Enter' && openPreview(item)}
            >
              <div class="item-icon-box" style="background: {item.colorAccent}15; border-color: {item.colorAccent}44;">
                <span class="item-emoji">{item.iconEmoji}</span>
              </div>
              <div class="item-details">
                <h4 class="item-name">{item.title}</h4>
                <p class="item-desc">{item.description}</p>
                <div class="item-buy-row">
                  <span class="price-money">R$ {item.priceBrl?.toFixed(2).replace('.', ',')}</span>
                  <button class="buy-chip-btn">Provar</button>
                </div>
              </div>
            </div>
          {/each}
        </div>
      </section>

    <!-- ==================== ABA 4: SOUNDPACKS DE VOZ ==================== -->
    {:else if activeShopTab === 'soundpacks'}
      <section class="shop-section">
        <div class="section-header">
          <h2 class="section-title">Soundpacks Gamer de Voz</h2>
          <span class="section-subtitle">Pacotes de efeitos sonoros customizados para entradas, saídas e alertas</span>
        </div>

        <div class="items-catalog-grid">
          {#each filterItems(LOQUI_SOUNDPACKS) as item (item.id)}
            <div
              class="catalog-item-card"
              role="button"
              tabindex="0"
              onclick={() => openPreview(item)}
              onkeydown={(e) => e.key === 'Enter' && openPreview(item)}
            >
              <div class="item-icon-box" style="background: {item.colorAccent}15; border-color: {item.colorAccent}44;">
                <span class="item-emoji">{item.iconEmoji}</span>
              </div>
              <div class="item-details">
                {#if item.badgeLabel}
                  <span class="zip-card-badge">{item.badgeLabel}</span>
                {/if}
                <h4 class="item-name">{item.title}</h4>
                <p class="item-desc">{item.description}</p>
                <div class="item-buy-row">
                  <span class="price-money">R$ {item.priceBrl?.toFixed(2).replace('.', ',')}</span>
                  <button class="buy-chip-btn">Ouvir Prévia</button>
                </div>
              </div>
            </div>
          {/each}
        </div>
      </section>
    {/if}
  </div>

  <!-- MODAL DE PRÉ-VISUALIZAÇÃO / PROVADOR EM TEMPO REAL (LIVE FITTING ROOM) -->
  {#if previewItem}
    <div class="preview-backdrop" role="presentation" onclick={closePreview}>
      <!-- svelte-ignore a11y_click_events_have_key_events -->
      <div
        class="preview-modal"
        role="dialog"
        tabindex="-1"
        aria-modal="true"
        aria-label="Provador Loqui Store"
        onclick={(e) => e.stopPropagation()}
      >
        <button class="preview-close-btn" onclick={closePreview} aria-label="Fechar">
          ✕
        </button>

        <div class="preview-modal-content">
          <!-- Coluna 1: Provador com Avatar Real do Usuário -->
          <div class="stage-avatar-fitting">
            <span class="stage-tag">PROVADOR EM TEMPO REAL</span>
            <div class="avatar-fitting-wrap" style="box-shadow: 0 0 30px {previewItem.colorAccent}66; border-color: {previewItem.colorAccent};">
              <img
                src={appState.currentUser.avatarUrl}
                alt="Seu Avatar"
                class="fitting-avatar-img"
              />
              <div class="fitting-glow-overlay" style="border: 2px solid {previewItem.colorAccent};"></div>
            </div>
            <span class="fitting-caption">Exibindo em {appState.currentUser.displayName}</span>
          </div>

          <!-- Coluna 2: Detalhes do Produto e Botões de Compra -->
          <div class="item-purchase-details">
            <div class="item-title-cluster">
              <span class="category-pill" style="color: {previewItem.colorAccent};">
                {previewItem.type.toUpperCase()}
              </span>
              <h2 class="preview-item-title">{previewItem.title}</h2>
              {#if previewItem.subtitle}
                <span class="preview-item-sub">{previewItem.subtitle}</span>
              {/if}
            </div>

            <p class="preview-item-desc">{previewItem.description}</p>

            {#if purchaseSuccess}
              <div class="purchase-success-box">
                <span class="success-icon">✓</span>
                <div>
                  <strong>Item Adquirido com Sucesso!</strong>
                  <p>O item foi adicionado ao seu inventário e salvo no seu perfil.</p>
                </div>
              </div>
            {:else}
              <div class="price-choice-container">
                {#if previewItem.priceZip}
                  <button
                    class="action-buy-btn zip-buy-btn"
                    onclick={() => handleBuyWithZip(previewItem!)}
                  >
                    <div class="btn-left">
                      <ZipGem size={20} glow={true} />
                      <span>Resgatar com Zip</span>
                    </div>
                    <span class="cost-badge">{previewItem.priceZip.toLocaleString()} Zip</span>
                  </button>
                {/if}

                {#if previewItem.priceBrl}
                  <button
                    class="action-buy-btn money-buy-btn"
                    onclick={() => handleBuyWithMoney(previewItem!)}
                  >
                    <span>Comprar por R$ {previewItem.priceBrl.toFixed(2).replace('.', ',')}</span>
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
    display: flex;
    flex-direction: column;
    height: 100%;
    background: #0b0d11;
    color: #e2e8f0;
    overflow: hidden;
  }

  /* BARRA SUPERIOR */
  .shop-top-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 24px;
    background: #0d0f14;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
    flex-shrink: 0;
  }

  .shop-nav-left {
    display: flex;
    align-items: center;
    gap: 20px;
  }

  .shop-brand-chip {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 4px 10px;
    background: rgba(16, 185, 129, 0.1);
    border: 1px solid rgba(16, 185, 129, 0.25);
    border-radius: 8px;
  }

  .shop-brand-name {
    font-size: 13px;
    font-weight: 800;
    color: #10b981;
    letter-spacing: 0.04em;
  }

  .shop-tabs-nav {
    display: flex;
    gap: 8px;
  }

  .shop-tab-btn {
    background: transparent;
    border: none;
    color: #8b929a;
    font-size: 13px;
    font-weight: 700;
    padding: 6px 12px;
    border-radius: 6px;
    cursor: pointer;
    display: flex;
    align-items: center;
    gap: 6px;
    transition: all 0.15s ease;
  }

  .shop-tab-btn:hover {
    color: #ffffff;
    background: rgba(255, 255, 255, 0.06);
  }

  .shop-tab-btn.active {
    color: #ffffff;
    background: #1a1d24;
    border: 1px solid rgba(255, 255, 255, 0.08);
  }

  .shop-nav-right {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .shop-search-box {
    display: flex;
    align-items: center;
    gap: 8px;
    background: #14161c;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 6px;
    padding: 6px 10px;
    width: 220px;
  }

  .shop-search-input {
    background: transparent;
    border: none;
    outline: none;
    color: #ffffff;
    font-size: 12px;
    width: 100%;
  }

  .zip-balance-pill {
    display: flex;
    align-items: center;
    gap: 6px;
    background: rgba(16, 185, 129, 0.12);
    border: 1px solid rgba(16, 185, 129, 0.3);
    border-radius: 20px;
    padding: 4px 12px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .zip-balance-pill:hover {
    background: rgba(16, 185, 129, 0.2);
    transform: scale(1.02);
  }

  .zip-amount {
    font-size: 13px;
    font-weight: 900;
    color: #10b981;
  }

  .zip-label {
    font-size: 10px;
    font-weight: 800;
    color: #8b929a;
  }

  /* CORPO DA LOJA */
  .shop-content-scroll {
    flex: 1;
    overflow-y: auto;
    padding: 24px;
    display: flex;
    flex-direction: column;
    gap: 32px;
  }

  .shop-content-scroll::-webkit-scrollbar {
    width: 6px;
  }

  .shop-content-scroll::-webkit-scrollbar-track {
    background: transparent;
  }

  .shop-content-scroll::-webkit-scrollbar-thumb {
    background: rgba(255, 255, 255, 0.12);
    border-radius: 3px;
  }

  .shop-content-scroll::-webkit-scrollbar-thumb:hover {
    background: rgba(16, 185, 129, 0.4);
  }

  /* HERO BANNER */
  .shop-hero-banner {
    background: linear-gradient(135deg, #064e3b 0%, #0f172a 60%, #0b0d11 100%);
    border: 1px solid rgba(16, 185, 129, 0.3);
    border-radius: 12px;
    padding: 28px 32px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.6), 0 0 40px rgba(16, 185, 129, 0.08);
  }

  .hero-left-content {
    max-width: 600px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .hero-pill {
    align-self: flex-start;
    background: #10b981;
    color: #000000;
    font-size: 10px;
    font-weight: 900;
    padding: 2px 8px;
    border-radius: 4px;
    letter-spacing: 0.06em;
  }

  .hero-title {
    font-size: 26px;
    font-weight: 900;
    color: #ffffff;
    margin: 0;
  }

  .hero-desc {
    font-size: 13px;
    color: #cbd5e1;
    line-height: 1.5;
    margin: 0;
  }

  .hero-actions {
    display: flex;
    gap: 12px;
    margin-top: 6px;
  }

  .hero-primary-btn {
    background: #10b981;
    color: #000000;
    border: none;
    border-radius: 6px;
    padding: 8px 18px;
    font-size: 13px;
    font-weight: 800;
    cursor: pointer;
    box-shadow: 0 0 14px rgba(16, 185, 129, 0.4);
    transition: background 0.15s ease;
  }

  .hero-primary-btn:hover {
    background: #34d399;
  }

  .hero-secondary-btn {
    background: rgba(255, 255, 255, 0.08);
    color: #ffffff;
    border: 1px solid rgba(255, 255, 255, 0.15);
    border-radius: 6px;
    padding: 8px 18px;
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
    transition: background 0.15s ease;
  }

  .hero-secondary-btn:hover {
    background: rgba(255, 255, 255, 0.15);
  }

  /* SEÇÕES & GRIDS */
  .shop-section {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .section-header {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .section-title {
    font-size: 18px;
    font-weight: 900;
    color: #ffffff;
    margin: 0;
  }

  .section-subtitle {
    font-size: 12px;
    color: #8b929a;
  }

  /* BUNDLES GRID */
  .bundles-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
    gap: 16px;
  }

  .bundle-card {
    background: #14161c;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 10px;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 12px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .bundle-card:hover {
    transform: translateY(-2px);
    border-color: rgba(255, 255, 255, 0.15);
    box-shadow: 0 10px 24px rgba(0, 0, 0, 0.6);
  }

  .card-top-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .card-badge {
    font-size: 10px;
    font-weight: 800;
    padding: 2px 6px;
    border-radius: 4px;
    border: 1px solid transparent;
  }

  .discount-pill {
    background: #ef4444;
    color: #ffffff;
    font-size: 10px;
    font-weight: 900;
    padding: 2px 6px;
    border-radius: 4px;
  }

  .bundle-icon-wrap {
    width: 48px;
    height: 48px;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 1px solid transparent;
  }

  .bundle-icon {
    font-size: 24px;
  }

  .bundle-info {
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .bundle-title {
    font-size: 14px;
    font-weight: 800;
    color: #ffffff;
    margin: 0;
  }

  .bundle-subtitle {
    font-size: 11px;
    color: #10b981;
    font-weight: 700;
  }

  .bundle-desc {
    font-size: 11px;
    color: #8b929a;
    line-height: 1.4;
    margin: 0;
  }

  .card-bottom-pricing {
    margin-top: auto;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-top: 10px;
    border-top: 1px solid rgba(255, 255, 255, 0.05);
  }

  .price-stack {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .price-money {
    font-size: 14px;
    font-weight: 900;
    color: #ffffff;
  }

  .price-zip-row {
    display: flex;
    align-items: center;
    gap: 4px;
    font-size: 11px;
    font-weight: 700;
    color: #10b981;
  }

  .preview-cta-btn {
    background: #1a1d24;
    color: #ffffff;
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 6px;
    padding: 6px 12px;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .preview-cta-btn:hover {
    border-color: #10b981;
    color: #10b981;
  }

  /* ITENS CATALOG GRID */
  .items-catalog-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
    gap: 14px;
  }

  .catalog-item-card {
    background: #14161c;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 10px;
    padding: 14px;
    display: flex;
    gap: 12px;
    align-items: flex-start;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .catalog-item-card:hover {
    transform: translateY(-2px);
    border-color: rgba(255, 255, 255, 0.15);
    background: #181b22;
  }

  .item-icon-box {
    width: 44px;
    height: 44px;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    border: 1px solid transparent;
  }

  .item-emoji {
    font-size: 22px;
  }

  .item-details {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 3px;
  }

  .item-name {
    font-size: 13px;
    font-weight: 800;
    color: #ffffff;
    margin: 0;
  }

  .item-desc {
    font-size: 11px;
    color: #8b929a;
    line-height: 1.3;
    margin: 0;
  }

  .item-buy-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-top: 6px;
  }

  .zip-cost {
    display: flex;
    align-items: center;
    gap: 4px;
    font-size: 12px;
    font-weight: 900;
    color: #10b981;
  }

  .buy-chip-btn {
    background: #1a1d24;
    border: 1px solid rgba(255, 255, 255, 0.08);
    color: #ffffff;
    font-size: 11px;
    font-weight: 700;
    padding: 4px 10px;
    border-radius: 4px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .buy-chip-btn:hover {
    background: #10b981;
    color: #000000;
  }

  /* ZIP HERO CARD */
  .zip-hero-card {
    background: linear-gradient(135deg, #064e3b 0%, #1e1b4b 100%);
    border: 1px solid rgba(16, 185, 129, 0.3);
    border-radius: 12px;
    padding: 24px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .zip-title-row {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .zip-hero-title {
    font-size: 20px;
    font-weight: 900;
    color: #ffffff;
    margin: 0;
  }

  .zip-hero-sub {
    font-size: 12px;
    color: #cbd5e1;
    max-width: 500px;
    margin: 4px 0 0 0;
  }

  .zip-balance-large {
    background: #0d0f14;
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 10px;
    padding: 12px 18px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
  }

  .balance-tag {
    font-size: 9px;
    font-weight: 800;
    color: #8b929a;
  }

  .balance-number-row {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .balance-val {
    font-size: 22px;
    font-weight: 900;
    color: #10b981;
  }

  .get-more-zip-btn {
    background: transparent;
    border: none;
    color: #10b981;
    font-size: 11px;
    font-weight: 700;
    cursor: pointer;
  }

  .get-more-zip-btn:hover {
    text-decoration: underline;
  }

  /* MODAL DE PROVADOR / PREVIEW */
  .preview-backdrop {
    position: fixed;
    inset: 0;
    z-index: 10005;
    background: rgba(0, 0, 0, 0.82);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px;
    backdrop-filter: blur(8px);
  }

  .preview-modal {
    width: 100%;
    max-width: 660px;
    background: #111318;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 14px;
    position: relative;
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.9);
    overflow: hidden;
  }

  .preview-close-btn {
    position: absolute;
    top: 14px;
    right: 14px;
    background: transparent;
    border: none;
    color: #8b929a;
    font-size: 18px;
    cursor: pointer;
    width: 32px;
    height: 32px;
    border-radius: 6px;
  }

  .preview-close-btn:hover {
    color: #ffffff;
    background: rgba(255, 255, 255, 0.08);
  }

  .preview-modal-content {
    display: grid;
    grid-template-columns: 240px 1fr;
    gap: 20px;
    padding: 24px;
  }

  .stage-avatar-fitting {
    background: #090a0d;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 10px;
    padding: 20px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 14px;
  }

  .stage-tag {
    font-size: 9px;
    font-weight: 900;
    color: #8b929a;
    letter-spacing: 0.06em;
  }

  .avatar-fitting-wrap {
    position: relative;
    width: 90px;
    height: 90px;
    border-radius: 50%;
    border: 3px solid transparent;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .fitting-avatar-img {
    width: 80px;
    height: 80px;
    border-radius: 50%;
    object-fit: cover;
  }

  .fitting-glow-overlay {
    position: absolute;
    inset: -6px;
    border-radius: 50%;
    pointer-events: none;
    animation: pulseGlow 2s infinite ease-in-out;
  }

  .fitting-caption {
    font-size: 11px;
    color: #8b929a;
    font-weight: 600;
  }

  .item-purchase-details {
    display: flex;
    flex-direction: column;
    gap: 12px;
    justify-content: center;
  }

  .category-pill {
    font-size: 10px;
    font-weight: 900;
    letter-spacing: 0.06em;
  }

  .preview-item-title {
    font-size: 18px;
    font-weight: 900;
    color: #ffffff;
    margin: 2px 0 0 0;
  }

  .preview-item-sub {
    font-size: 12px;
    color: #10b981;
    font-weight: 700;
  }

  .preview-item-desc {
    font-size: 12px;
    color: #94a3b8;
    line-height: 1.5;
    margin: 0;
  }

  .price-choice-container {
    display: flex;
    flex-direction: column;
    gap: 8px;
    margin-top: 8px;
  }

  .action-buy-btn {
    border: none;
    border-radius: 6px;
    padding: 10px 16px;
    font-size: 13px;
    font-weight: 800;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: space-between;
    transition: all 0.15s ease;
  }

  .zip-buy-btn {
    background: #10b981;
    color: #000000;
    box-shadow: 0 0 14px rgba(16, 185, 129, 0.3);
  }

  .zip-buy-btn:hover {
    background: #34d399;
  }

  .money-buy-btn {
    background: #1e222a;
    color: #ffffff;
    border: 1px solid rgba(255, 255, 255, 0.1);
    justify-content: center;
  }

  .money-buy-btn:hover {
    background: #252b35;
  }

  .cost-badge {
    background: rgba(0, 0, 0, 0.25);
    padding: 2px 8px;
    border-radius: 4px;
  }

  .purchase-success-box {
    display: flex;
    align-items: center;
    gap: 12px;
    background: rgba(16, 185, 129, 0.12);
    border: 1px solid rgba(16, 185, 129, 0.3);
    border-radius: 8px;
    padding: 12px 14px;
    color: #10b981;
    font-size: 12px;
  }

  .success-icon {
    font-size: 20px;
    font-weight: 900;
  }

  @keyframes pulseGlow {
    0%, 100% {
      opacity: 0.7;
      transform: scale(1);
    }
    50% {
      opacity: 1;
      transform: scale(1.04);
    }
  }
</style>
