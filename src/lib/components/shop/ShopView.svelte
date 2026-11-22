<script lang="ts">
  import { appState } from '../../services/app-state.svelte';
  import { persistenceService } from '../../services/persistence-service';
  import { soundService } from '../../services/sound-service';
  import ZipGem from '../common/ZipGem.svelte';
  import LoquiLogo from '../common/LoquiLogo.svelte';
  import CosmeticIcon from './CosmeticIcon.svelte';
  import {
    type ShopItem,
    type ItemRarity,
    LOQUI_FEATURED_BUNDLES,
    LOQUI_AVATAR_FRAMES,
    LOQUI_PROFILE_EFFECTS,
    LOQUI_SOUNDPACKS,
    LOQUI_ZIP_REWARDS,
  } from '../../domain/data/shop-catalog';

  type ShopTab = 'featured' | 'frames' | 'effects' | 'soundpacks' | 'zip';

  let activeShopTab = $state<ShopTab>('featured');
  let searchQuery = $state('');
  let previewItem = $state<ShopItem | null>(null);
  let fittedFrame = $state<ShopItem | null>(null);
  let fittedEffect = $state<ShopItem | null>(null);
  let isPlayingAudioSample = $state<string | null>(null);
  let purchaseSuccess = $state(false);

  function equipInFittingRoom(item: ShopItem, e?: Event) {
    if (e) e.stopPropagation();
    if (item.type === 'avatar-frame') {
      fittedFrame = item;
    } else if (item.type === 'profile-effect') {
      fittedEffect = item;
    } else if (item.type === 'bundle') {
      fittedFrame = LOQUI_AVATAR_FRAMES.find((f) => f.colorAccent === item.colorAccent) || LOQUI_AVATAR_FRAMES[0];
      fittedEffect = LOQUI_PROFILE_EFFECTS.find((e) => e.colorAccent === item.colorAccent) || LOQUI_PROFILE_EFFECTS[0];
    }
    if (item.soundSampleId) {
      playSoundPreview(item);
    }
  }

  function clearFittingRoom() {
    fittedFrame = null;
    fittedEffect = null;
  }

  function playSoundPreview(item: ShopItem, e?: Event) {
    if (e) e.stopPropagation();
    if (!item.soundSampleId) return;
    isPlayingAudioSample = item.id;
    soundService.playSample(item.soundSampleId);
    setTimeout(() => {
      if (isPlayingAudioSample === item.id) {
        isPlayingAudioSample = null;
      }
    }, 600);
  }

  function openPurchaseModal(item: ShopItem, e?: Event) {
    if (e) e.stopPropagation();
    previewItem = item;
    purchaseSuccess = false;
    equipInFittingRoom(item);
  }

  function closePurchaseModal() {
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
    } else {
      alert(
        `Saldo insuficiente: você possui ${currentZip} Zip e este item custa ${cost.toLocaleString()} Zip.\nComplete Quests para ganhar Zip gratuitamente!`
      );
    }
  }

  function handleBuyWithMoney(item: ShopItem) {
    purchaseSuccess = true;
  }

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

  function getRarityLabel(rarity: ItemRarity): string {
    switch (rarity) {
      case 'mythic':
        return 'MÍTICO';
      case 'legendary':
        return 'LENDÁRIO';
      case 'speed-exclusive':
        return 'SPEED';
      case 'studio-pro':
        return 'STUDIO';
      case 'rare':
      default:
        return 'RARO';
    }
  }
</script>

<div class="shop-wrapper" role="main" aria-label="Loqui Armory">
  <!-- BARRA DE NAVEGAÇÃO SUPERIOR UNIFICADA (PADRÃO LOQUI) -->
  <header class="shop-sub-navbar">
    <div class="nav-left-cluster">
      <div class="shop-title-badge">
        <LoquiLogo size={20} glow={true} />
        <span class="shop-name">Loqui Armory</span>
      </div>

      <!-- Abas Limpas de Categoria -->
      <nav class="clean-tab-list" aria-label="Categorias da Loja">
        <button
          type="button"
          class="clean-tab-btn"
          class:active={activeShopTab === 'featured'}
          onclick={() => (activeShopTab = 'featured')}
        >
          Destaques
          <span class="tab-badge">{LOQUI_FEATURED_BUNDLES.length}</span>
        </button>

        <button
          type="button"
          class="clean-tab-btn"
          class:active={activeShopTab === 'frames'}
          onclick={() => (activeShopTab = 'frames')}
        >
          Molduras & Auras
          <span class="tab-badge">{LOQUI_AVATAR_FRAMES.length}</span>
        </button>

        <button
          type="button"
          class="clean-tab-btn"
          class:active={activeShopTab === 'effects'}
          onclick={() => (activeShopTab = 'effects')}
        >
          Efeitos de Perfil
          <span class="tab-badge">{LOQUI_PROFILE_EFFECTS.length}</span>
        </button>

        <button
          type="button"
          class="clean-tab-btn"
          class:active={activeShopTab === 'soundpacks'}
          onclick={() => (activeShopTab = 'soundpacks')}
        >
          Soundpacks de Voz
          <span class="tab-badge">{LOQUI_SOUNDPACKS.length}</span>
        </button>

        <button
          type="button"
          class="clean-tab-btn zip-tab"
          class:active={activeShopTab === 'zip'}
          onclick={() => (activeShopTab = 'zip')}
        >
          <ZipGem size={14} glow={true} />
          Cofre Zip
          <span class="tab-badge zip-badge">{LOQUI_ZIP_REWARDS.length}</span>
        </button>
      </nav>
    </div>

    <!-- Cluster Direito: Busca e Saldo Zip Limpo -->
    <div class="nav-right-cluster">
      <div class="search-box-clean">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <circle cx="11" cy="11" r="8" />
          <line x1="21" y1="21" x2="16.65" y2="16.65" />
        </svg>
        <input
          type="text"
          placeholder="Buscar no Armory..."
          bind:value={searchQuery}
          class="search-input"
        />
        {#if searchQuery}
          <button type="button" class="clear-btn" onclick={() => (searchQuery = '')}>✕</button>
        {/if}
      </div>

      <div class="zip-chip-clean">
        <ZipGem size={16} glow={true} />
        <span class="zip-val">{(appState.currentUser.zip ?? 0).toLocaleString()}</span>
        <button
          type="button"
          class="zip-earn-link"
          onclick={() => appState.setHomeTab('quests')}
          title="Ganhar Zip em Quests"
        >
          + Ganhar
        </button>
      </div>
    </div>
  </header>

  <!-- CORPO PRINCIPAL COM SCROLL -->
  <div class="shop-scroll-area">
    <!-- HERO SHOWCASE: DESTAQUE DA TEMPORADA (CYBER GENESIS) -->
    {#if activeShopTab === 'featured' && !searchQuery}
      <section class="hero-showcase-clean">
        <div class="hero-info-side">
          <div class="hero-meta-row">
            <span class="season-pill">SEASON 1 • OPERATIVO ZERO</span>
            <span class="countdown-tag">Termina em 4d 18h</span>
          </div>

          <h2 class="hero-title">Coleção Mítica Cyber Genesis</h2>
          <p class="hero-desc">
            Aura Neon Emerald sincronizada por áudio, Efeito High-Voltage de raios de perfil,
            Soundpack Neo-Tokyo e Insígnia Holográfica exclusiva.
          </p>

          <div class="hero-specs-list">
            <span class="hero-spec-tag">✦ Aura Reativa</span>
            <span class="hero-spec-tag">✦ Efeito 4K</span>
            <span class="hero-spec-tag">✦ Soundpack</span>
            <span class="hero-spec-tag">✦ Insígnia</span>
          </div>

          <div class="hero-actions-row">
            <button
              type="button"
              class="hero-primary-cta"
              onclick={() => openPurchaseModal(LOQUI_FEATURED_BUNDLES[0])}
            >
              <span>Desbloquear Coleção</span>
              <span class="hero-price-chip">R$ 34,90 <small>R$ 54,90</small></span>
            </button>

            <button
              type="button"
              class="hero-ghost-cta"
              onclick={() => equipInFittingRoom(LOQUI_FEATURED_BUNDLES[0])}
            >
              ⚡ Provar no Avatar
            </button>

            <button
              type="button"
              class="hero-audio-cta"
              class:playing={isPlayingAudioSample === LOQUI_FEATURED_BUNDLES[0].id}
              onclick={(e) => playSoundPreview(LOQUI_FEATURED_BUNDLES[0], e)}
            >
              ▶ Áudio Cyber
            </button>
          </div>
        </div>

        <!-- Avatar Holográfico à Direita -->
        <div class="hero-avatar-side">
          <div class="avatar-stage-wrap">
            <div class="spinning-aura"></div>
            <img src={appState.currentUser.avatarUrl} alt="Avatar" class="stage-avatar-img" />
          </div>
          <span class="stage-tag-pill">MÍTICO • 4 ITENS INCLUSOS</span>
        </div>
      </section>
    {/if}

    <!-- DOCK FLUTUANTE DO PROVADOR AO VIVO (APENAS QUANDO HÁ ITENS EM TESTE) -->
    {#if fittedFrame || fittedEffect}
      <aside class="fitting-dock-clean" aria-label="Provador ao Vivo">
        <div class="dock-avatar-preview">
          <div class="dock-frame-ring" style="border-color: {fittedFrame?.colorAccent || '#8E6FFF'};">
            <img src={appState.currentUser.avatarUrl} alt="Provador" class="dock-avatar-thumb" />
          </div>
        </div>

        <div class="dock-meta">
          <span class="dock-title">PROVADOR AO VIVO</span>
          <span class="dock-sub">
            {fittedFrame ? `Moldura: ${fittedFrame.title}` : ''}
            {fittedFrame && fittedEffect ? ' • ' : ''}
            {fittedEffect ? `Efeito: ${fittedEffect.title}` : ''}
          </span>
        </div>

        <div class="dock-actions">
          <button
            type="button"
            class="dock-buy-btn"
            onclick={() => openPurchaseModal(fittedFrame || fittedEffect!)}
          >
            Comprar Seleção
          </button>
          <button type="button" class="dock-clear-btn" onclick={clearFittingRoom}>
            ✕ Limpar
          </button>
        </div>
      </aside>
    {/if}

    <!-- GRID DE PRODUTOS PADRONIZADO (DESIGN LIMPO & COESO) -->
    <main class="shop-grid-section">
      <!-- ABA: DESTAQUES (COLEÇÕES & PACOTES MÍTICOS - CARDS MAIORES E ÚNICOS) -->
      {#if activeShopTab === 'featured'}
        <div class="grid-heading-row">
          <div>
            <h3 class="grid-title">Coleções Míticas da Temporada</h3>
            <p class="grid-subtitle">Conjuntos completos de prestígio com cosméticos reativos e soundpacks exclusivos</p>
          </div>
          <span class="grid-count">{filterItems(LOQUI_FEATURED_BUNDLES).length} Coleções Disponíveis</span>
        </div>

        <div class="prestige-bundles-grid">
          {#each filterItems(LOQUI_FEATURED_BUNDLES) as item (item.id)}
            <div
              class="prestige-bundle-card"
              style="--theme-accent: {item.colorAccent}; --theme-secondary: {item.secondaryColor || item.colorAccent};"
              role="button"
              tabindex="0"
              onclick={() => openPurchaseModal(item)}
              onkeydown={(e) => e.key === 'Enter' && openPurchaseModal(item)}
            >
              <!-- Aura Ambiental ao Redor do Card -->
              <div class="bundle-ambient-aura"></div>

              <!-- TEATRO DE ARTE / PALCO VISUAL (52% do Card) -->
              <div class="bundle-art-theater">
                <div class="theater-glow-orb"></div>
                <div class="theater-grid-mesh"></div>

                <!-- Badges Superiores Flutuantes -->
                <div class="theater-top-badges">
                  <span class="prestige-rarity-badge {item.rarity}">
                    ✦ {getRarityLabel(item.rarity)}
                  </span>
                  {#if item.discountPercent}
                    <span class="prestige-discount-chip">-{item.discountPercent}%</span>
                  {/if}
                </div>

                <!-- Ícone Herói Grande Flutuante (76px) -->
                <div class="theater-hero-icon-wrap">
                  <CosmeticIcon id={item.iconSvgId} size={76} colorAccent={item.colorAccent} glow={true} animated={true} />
                </div>

                <!-- Ações Rápidas no Palco Visual -->
                <div class="theater-hover-actions">
                  <button
                    type="button"
                    class="theater-action-pill"
                    onclick={(e) => equipInFittingRoom(item, e)}
                  >
                    ⚡ Provar no Avatar
                  </button>
                  {#if item.soundSampleId}
                    <button
                      type="button"
                      class="theater-action-pill audio"
                      class:playing={isPlayingAudioSample === item.id}
                      onclick={(e) => playSoundPreview(item, e)}
                    >
                      ▶ Áudio
                    </button>
                  {/if}
                </div>
              </div>

              <!-- CORPO DE INFORMAÇÕES E TOKENS DOS ITENS -->
              <div class="bundle-body">
                <div class="bundle-titles">
                  <h4 class="bundle-name">{item.title}</h4>
                  {#if item.subtitle}
                    <span class="bundle-tagline">{item.subtitle}</span>
                  {/if}
                </div>

                <p class="bundle-lore">{item.description}</p>

                <!-- Tokens Visuais dos Itens Inclusos no Pacote -->
                {#if item.includes && item.includes.length > 0}
                  <div class="bundle-includes-strip">
                    <span class="includes-label">{item.bundleItemsCount || item.includes.length} ITENS INCLUSOS:</span>
                    <div class="tokens-row">
                      {#each item.includes as inc}
                        <div class="token-pill" title="{inc.type}: {inc.label}">
                          <span class="token-icon">{inc.iconTag}</span>
                          <span class="token-text">{inc.label}</span>
                        </div>
                      {/each}
                    </div>
                  </div>
                {/if}

                <!-- Rodapé de Preço e Desbloqueio -->
                <div class="bundle-pricing-row">
                  <div class="bundle-prices-col">
                    <div class="bundle-fiat-row">
                      <span class="current-fiat">R$ {item.priceBrl?.toFixed(2).replace('.', ',')}</span>
                      {#if item.originalPriceBrl}
                        <span class="original-fiat">R$ {item.originalPriceBrl.toFixed(2).replace('.', ',')}</span>
                      {/if}
                    </div>
                    {#if item.priceZip}
                      <div class="bundle-zip-row">
                        <ZipGem size={13} glow={true} />
                        <span class="zip-amount">{item.priceZip.toLocaleString()} Zip</span>
                      </div>
                    {/if}
                  </div>

                  <button type="button" class="bundle-unlock-cta">
                    <span>Desbloquear</span>
                    <span class="arrow-glyph">→</span>
                  </button>
                </div>
              </div>
            </div>
          {/each}
        </div>

      <!-- ABA: MOLDURAS & AURAS -->
      {:else if activeShopTab === 'frames'}
        <div class="grid-heading-row">
          <h3 class="grid-title">Auras & Molduras de Avatar</h3>
          <span class="grid-count">{filterItems(LOQUI_AVATAR_FRAMES).length} Molduras</span>
        </div>

        <div class="clean-product-grid">
          {#each filterItems(LOQUI_AVATAR_FRAMES) as item (item.id)}
            <div
              class="clean-item-card"
              role="button"
              tabindex="0"
              onclick={() => openPurchaseModal(item)}
              onkeydown={(e) => e.key === 'Enter' && openPurchaseModal(item)}
            >
              <div class="card-top">
                <span class="rarity-tag {item.rarity}">{getRarityLabel(item.rarity)}</span>
                {#if item.isSpeedExclusive}
                  <span class="speed-perk-tag">SPEED</span>
                {/if}
              </div>

              <div class="card-visual">
                <CosmeticIcon id={item.iconSvgId} size={50} colorAccent={item.colorAccent} glow={true} />
              </div>

              <div class="card-text">
                <h4 class="item-title">{item.title}</h4>
                <p class="item-desc">{item.description}</p>
              </div>

              <div class="card-footer">
                <div class="price-stack">
                  {#if item.priceBrl}
                    <span class="fiat-val">R$ {item.priceBrl.toFixed(2).replace('.', ',')}</span>
                  {/if}
                  {#if item.priceZip}
                    <span class="zip-val">
                      <ZipGem size={13} /> {item.priceZip.toLocaleString()} Zip
                    </span>
                  {/if}
                </div>

                <div class="card-actions">
                  <button
                    type="button"
                    class="btn-try"
                    onclick={(e) => equipInFittingRoom(item, e)}
                  >
                    Provar
                  </button>
                  <button type="button" class="btn-buy">Adquirir</button>
                </div>
              </div>
            </div>
          {/each}
        </div>

      <!-- ABA: EFEITOS DE PERFIL -->
      {:else if activeShopTab === 'effects'}
        <div class="grid-heading-row">
          <h3 class="grid-title">Efeitos Cinemáticos de Perfil</h3>
          <span class="grid-count">{filterItems(LOQUI_PROFILE_EFFECTS).length} Efeitos</span>
        </div>

        <div class="clean-product-grid">
          {#each filterItems(LOQUI_PROFILE_EFFECTS) as item (item.id)}
            <div
              class="clean-item-card"
              role="button"
              tabindex="0"
              onclick={() => openPurchaseModal(item)}
              onkeydown={(e) => e.key === 'Enter' && openPurchaseModal(item)}
            >
              <div class="card-top">
                <span class="rarity-tag {item.rarity}">{getRarityLabel(item.rarity)}</span>
                {#if item.isSpeedExclusive}
                  <span class="speed-perk-tag">SPEED</span>
                {/if}
              </div>

              <div class="card-visual">
                <CosmeticIcon id={item.iconSvgId} size={50} colorAccent={item.colorAccent} glow={true} />
              </div>

              <div class="card-text">
                <h4 class="item-title">{item.title}</h4>
                <p class="item-desc">{item.description}</p>
              </div>

              <div class="card-footer">
                <div class="price-stack">
                  {#if item.priceBrl}
                    <span class="fiat-val">R$ {item.priceBrl.toFixed(2).replace('.', ',')}</span>
                  {/if}
                  {#if item.priceZip}
                    <span class="zip-val">
                      <ZipGem size={13} /> {item.priceZip.toLocaleString()} Zip
                    </span>
                  {/if}
                </div>

                <div class="card-actions">
                  <button
                    type="button"
                    class="btn-try"
                    onclick={(e) => equipInFittingRoom(item, e)}
                  >
                    Provar
                  </button>
                  <button type="button" class="btn-buy">Adquirir</button>
                </div>
              </div>
            </div>
          {/each}
        </div>

      <!-- ABA: SOUNDPACKS DE VOZ -->
      {:else if activeShopTab === 'soundpacks'}
        <div class="grid-heading-row">
          <h3 class="grid-title">Soundpacks de Voz Loqui Engine</h3>
          <span class="grid-count">{filterItems(LOQUI_SOUNDPACKS).length} Soundpacks</span>
        </div>

        <div class="clean-product-grid">
          {#each filterItems(LOQUI_SOUNDPACKS) as item (item.id)}
            <div
              class="clean-item-card"
              role="button"
              tabindex="0"
              onclick={() => openPurchaseModal(item)}
              onkeydown={(e) => e.key === 'Enter' && openPurchaseModal(item)}
            >
              <div class="card-top">
                <span class="rarity-tag {item.rarity}">{getRarityLabel(item.rarity)}</span>
                <span class="sound-chip">OPUS 384K</span>
              </div>

              <div class="card-visual">
                <CosmeticIcon id={item.iconSvgId} size={50} colorAccent={item.colorAccent} glow={true} />
              </div>

              <div class="card-text">
                <h4 class="item-title">{item.title}</h4>
                <p class="item-desc">{item.description}</p>
              </div>

              <button
                type="button"
                class="audio-preview-row"
                class:playing={isPlayingAudioSample === item.id}
                onclick={(e) => playSoundPreview(item, e)}
              >
                <span>▶ {isPlayingAudioSample === item.id ? 'Reproduzindo...' : 'Ouvir Amostra'}</span>
              </button>

              <div class="card-footer">
                <div class="price-stack">
                  {#if item.priceBrl}
                    <span class="fiat-val">R$ {item.priceBrl.toFixed(2).replace('.', ',')}</span>
                  {/if}
                  {#if item.priceZip}
                    <span class="zip-val">
                      <ZipGem size={13} /> {item.priceZip.toLocaleString()} Zip
                    </span>
                  {/if}
                </div>

                <div class="card-actions">
                  <button type="button" class="btn-buy wide">Adquirir</button>
                </div>
              </div>
            </div>
          {/each}
        </div>

      <!-- ABA: COFRE ZIP (GRÁTIS) -->
      {:else if activeShopTab === 'zip'}
        <div class="zip-vault-banner-clean">
          <div class="vault-info">
            <h3 class="vault-title">Cofre de Recompensas Zip</h3>
            <p class="vault-sub">
              Itens 100% gratuitos conquistados com o seu tempo de jogo e missões completadas.
            </p>
          </div>
          <div class="vault-balance-chip">
            <span class="vault-label">SALDO:</span>
            <div class="vault-amount">
              <ZipGem size={20} glow={true} />
              <span>{(appState.currentUser.zip ?? 0).toLocaleString()} ZIP</span>
            </div>
          </div>
        </div>

        <div class="grid-heading-row">
          <h3 class="grid-title">Recompensas Resgatáveis</h3>
          <span class="grid-count">{filterItems(LOQUI_ZIP_REWARDS).length} Itens</span>
        </div>

        <div class="clean-product-grid">
          {#each filterItems(LOQUI_ZIP_REWARDS) as item (item.id)}
            <div
              class="clean-item-card"
              role="button"
              tabindex="0"
              onclick={() => openPurchaseModal(item)}
              onkeydown={(e) => e.key === 'Enter' && openPurchaseModal(item)}
            >
              <div class="card-top">
                <span class="rarity-tag {item.rarity}">{getRarityLabel(item.rarity)}</span>
                <span class="free-chip">GRÁTIS</span>
              </div>

              <div class="card-visual">
                <CosmeticIcon id={item.iconSvgId} size={50} colorAccent={item.colorAccent} glow={true} />
              </div>

              <div class="card-text">
                <h4 class="item-title">{item.title}</h4>
                <p class="item-desc">{item.description}</p>
              </div>

              <div class="card-footer">
                <div class="price-stack">
                  <span class="zip-val large">
                    <ZipGem size={14} glow={true} /> {item.priceZip?.toLocaleString()} Zip
                  </span>
                </div>

                <div class="card-actions">
                  <button type="button" class="btn-buy wide emerald-glow">Resgatar</button>
                </div>
              </div>
            </div>
          {/each}
        </div>
      {/if}
    </main>
  </div>

  <!-- MODAL DE CHECKOUT & PROVADOR (PADRÃO LOQUI) -->
  {#if previewItem}
    <div class="modal-backdrop" role="presentation" onclick={closePurchaseModal}>
      <!-- svelte-ignore a11y_click_events_have_key_events -->
      <div
        class="checkout-modal-clean"
        role="dialog"
        tabindex="-1"
        aria-modal="true"
        aria-label="Checkout Loqui"
        onclick={(e) => e.stopPropagation()}
      >
        <button type="button" class="modal-close-btn" onclick={closePurchaseModal}>✕</button>

        <div class="modal-two-columns">
          <!-- Coluna 1: Visualização no Avatar -->
          <div class="modal-stage-col" style="--stage-color: {previewItem.colorAccent};">
            <span class="stage-badge">PROVADOR AO VIVO</span>
            <div class="stage-avatar-circle">
              <img src={appState.currentUser.avatarUrl} alt="Avatar" class="stage-avatar" />
              <div class="stage-avatar-ring" style="border-color: {previewItem.colorAccent};"></div>
            </div>
            <span class="stage-user-caption">
              Visualização no perfil de <strong>{appState.currentUser.displayName}</strong>
            </span>

            {#if previewItem.soundSampleId}
              <button
                type="button"
                class="stage-sound-btn"
                class:playing={isPlayingAudioSample === previewItem.id}
                onclick={(e) => playSoundPreview(previewItem!, e)}
              >
                ▶ Testar Som no Headset
              </button>
            {/if}
          </div>

          <!-- Coluna 2: Informações e Opções de Desbloqueio -->
          <div class="modal-details-col">
            <div class="details-meta">
              <span class="rarity-tag {previewItem.rarity}">{getRarityLabel(previewItem.rarity)}</span>
              <span class="category-tag">{previewItem.type.toUpperCase()}</span>
            </div>

            <h3 class="item-heading">{previewItem.title}</h3>
            {#if previewItem.subtitle}
              <span class="item-subhead">{previewItem.subtitle}</span>
            {/if}

            <p class="item-synopsis">{previewItem.description}</p>

            {#if purchaseSuccess}
              <div class="purchase-success-pill">
                <span class="check-icon">✓</span>
                <div>
                  <strong>Adquirido com Sucesso!</strong>
                  <p>O cosmético foi salvo no seu inventário e equipado no perfil.</p>
                </div>
              </div>
            {:else}
              <div class="payment-group">
                <span class="group-title">Escolha a forma de desbloqueio:</span>

                {#if previewItem.priceBrl}
                  <button
                    type="button"
                    class="payment-row-btn"
                    onclick={() => handleBuyWithMoney(previewItem!)}
                  >
                    <span class="pay-icon">💳</span>
                    <div class="pay-info">
                      <span class="pay-title">Comprar com Dinheiro (Pix / Cartão)</span>
                      <span class="pay-sub">Desbloqueio vitalício instantâneo</span>
                    </div>
                    <span class="pay-price">R$ {previewItem.priceBrl.toFixed(2).replace('.', ',')}</span>
                  </button>
                {/if}

                {#if previewItem.priceZip}
                  <button
                    type="button"
                    class="payment-row-btn"
                    onclick={() => handleBuyWithZip(previewItem!)}
                  >
                    <span class="pay-icon"><ZipGem size={20} glow={true} /></span>
                    <div class="pay-info">
                      <span class="pay-title">Resgatar com Saldo Zip</span>
                      <span class="pay-sub">
                        Saldo: {(appState.currentUser.zip ?? 0).toLocaleString()} Zip
                        {#if (appState.currentUser.zip ?? 0) >= previewItem.priceZip}
                          <strong class="text-green">(Suficiente ✓)</strong>
                        {:else}
                          <strong class="text-red">(Insuficiente)</strong>
                        {/if}
                      </span>
                    </div>
                    <span class="pay-price zip">{previewItem.priceZip.toLocaleString()} ZIP</span>
                  </button>
                {/if}
              </div>
            {/if}

            <span class="security-caption">
              🔒 Transação direta Loqui Engine. Todos os itens são compatíveis com Desktop e Web.
            </span>
          </div>
        </div>
      </div>
    </div>
  {/if}
</div>

<style>
  /* ==========================================================================
     LOQUI ARMORY - PADRÃO VISUAL LIMPO, MINIMALISTA E PROFISSIONAL
     ========================================================================== */
  .shop-wrapper {
    display: flex;
    flex-direction: column;
    height: 100%;
    width: 100%;
    background-color: #080023;
    color: #e2e8f0;
    overflow: hidden;
    font-family: inherit;
  }

  /* BARRA SUPERIOR UNIFICADA (PADRÃO LOQUI) */
  .shop-sub-navbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 24px;
    background: #0d0a21;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
    flex-shrink: 0;
    gap: 16px;
  }

  .nav-left-cluster {
    display: flex;
    align-items: center;
    gap: 18px;
  }

  .shop-title-badge {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .shop-name {
    font-size: 0.95rem;
    font-weight: 800;
    color: #ededed;
    letter-spacing: -0.01em;
  }

  .clean-tab-list {
    display: flex;
    align-items: center;
    gap: 4px;
  }

  .clean-tab-btn {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 6px 12px;
    border-radius: 8px;
    font-size: 0.8rem;
    font-weight: 600;
    color: #babcd8;
    background: transparent;
    border: 1px solid transparent;
    cursor: pointer;
    transition: all 0.2s;
    white-space: nowrap;
  }

  .clean-tab-btn:hover {
    color: #fff;
    background: rgba(255, 255, 255, 0.04);
  }

  .clean-tab-btn.active {
    color: #8E6FFF;
    background: rgba(172, 145, 255, 0.1);
    border-color: rgba(172, 145, 255, 0.25);
  }

  .clean-tab-btn.zip-tab.active {
    color: #ac91ff;
    border-color: rgba(142, 111, 255, 0.3);
  }

  .tab-badge {
    font-size: 0.65rem;
    font-weight: 700;
    background: rgba(255, 255, 255, 0.06);
    color: #cbd5e1;
    padding: 1px 6px;
    border-radius: 10px;
  }

  .clean-tab-btn.active .tab-badge {
    background: rgba(172, 145, 255, 0.2);
    color: #ddff6f;
  }

  .nav-right-cluster {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .search-box-clean {
    display: flex;
    align-items: center;
    background: #130d33;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 8px;
    padding: 5px 10px;
    gap: 6px;
    color: #9999a7;
    width: 220px;
    transition: border-color 0.2s;
  }

  .search-box-clean:focus-within {
    border-color: #8E6FFF;
    color: #8E6FFF;
  }

  .search-input {
    background: transparent;
    border: none;
    outline: none;
    color: #ededed;
    font-size: 0.78rem;
    width: 100%;
  }

  .clear-btn {
    background: transparent;
    border: none;
    color: #9999a7;
    cursor: pointer;
    font-size: 0.75rem;
  }

  .zip-chip-clean {
    display: flex;
    align-items: center;
    gap: 6px;
    background: #130d33;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 8px;
    padding: 4px 8px;
  }

  .zip-val {
    font-size: 0.8rem;
    font-weight: 800;
    color: #ac91ff;
  }

  .zip-earn-link {
    font-size: 0.68rem;
    font-weight: 700;
    color: #8E6FFF;
    background: rgba(172, 145, 255, 0.15);
    border: none;
    border-radius: 4px;
    padding: 2px 6px;
    cursor: pointer;
    transition: all 0.2s;
  }

  .zip-earn-link:hover {
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #ededed;
  }

  /* ÁREA DE SCROLL */
  .shop-scroll-area {
    flex: 1;
    overflow-y: auto;
    padding: 20px 24px 60px 24px;
    display: flex;
    flex-direction: column;
    gap: 24px;
  }

  /* HERO SHOWCASE CLEAN */
  .hero-showcase-clean {
    display: grid;
    grid-template-columns: 1.4fr 1fr;
    align-items: center;
    background: linear-gradient(135deg, #18103d 0%, #0d0a21 60%, #080023 100%);
    border: 1px solid rgba(172, 145, 255, 0.25);
    border-radius: 14px;
    padding: 24px 28px;
    gap: 20px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
  }

  .hero-info-side {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .hero-meta-row {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .season-pill {
    font-size: 0.65rem;
    font-weight: 800;
    letter-spacing: 0.06em;
    color: #06b6d4;
    background: rgba(6, 182, 212, 0.12);
    border: 1px solid rgba(6, 182, 212, 0.3);
    padding: 2px 8px;
    border-radius: 4px;
  }

  .countdown-tag {
    font-size: 0.72rem;
    font-weight: 600;
    color: #babcd8;
  }

  .hero-title {
    font-size: 1.55rem;
    font-weight: 900;
    color: #fff;
    margin: 0;
    letter-spacing: -0.02em;
  }

  .hero-desc {
    font-size: 0.8rem;
    color: #babcd8;
    line-height: 1.45;
    margin: 0;
    max-width: 500px;
  }

  .hero-specs-list {
    display: flex;
    gap: 8px;
    margin-top: 2px;
  }

  .hero-spec-tag {
    font-size: 0.7rem;
    font-weight: 600;
    color: #cbd5e1;
    background: rgba(255, 255, 255, 0.04);
    padding: 3px 8px;
    border-radius: 4px;
  }

  .hero-actions-row {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-top: 6px;
    flex-wrap: wrap;
  }

  .hero-primary-cta {
    display: flex;
    align-items: center;
    gap: 8px;
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #ededed;
    border: none;
    border-radius: 8px;
    padding: 8px 14px;
    font-size: 0.82rem;
    font-weight: 800;
    cursor: pointer;
    transition: all 0.2s;
  }

  .hero-primary-cta:hover {
    background: #ac91ff;
    transform: translateY(-1px);
  }

  .hero-price-chip {
    background: rgba(0, 0, 0, 0.2);
    padding: 2px 6px;
    border-radius: 4px;
    font-size: 0.75rem;
  }

  .hero-price-chip small {
    text-decoration: line-through;
    opacity: 0.7;
    margin-left: 4px;
  }

  .hero-ghost-cta {
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.1);
    color: #ededed;
    border-radius: 8px;
    padding: 8px 14px;
    font-size: 0.8rem;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.2s;
  }

  .hero-ghost-cta:hover {
    border-color: #8E6FFF;
    color: #8E6FFF;
  }

  .hero-audio-cta {
    background: transparent;
    border: 1px solid rgba(6, 182, 212, 0.35);
    color: #38bdf8;
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 0.76rem;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.2s;
  }

  .hero-audio-cta:hover,
  .hero-audio-cta.playing {
    background: rgba(6, 182, 212, 0.15);
    border-color: #06b6d4;
  }

  .hero-avatar-side {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 10px;
  }

  .avatar-stage-wrap {
    position: relative;
    width: 100px;
    height: 100px;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .stage-avatar-img {
    width: 82px;
    height: 82px;
    border-radius: 50%;
    object-fit: cover;
    z-index: 2;
    border: 2px solid #8E6FFF;
    box-shadow: 0 0 20px rgba(172, 145, 255, 0.35);
  }

  .spinning-aura {
    position: absolute;
    inset: -4px;
    border-radius: 50%;
    border: 2px dashed rgba(172, 145, 255, 0.7);
    animation: rotateAura 18s linear infinite;
  }

  @keyframes rotateAura {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
  }

  .stage-tag-pill {
    font-size: 0.66rem;
    font-weight: 800;
    color: #8E6FFF;
    background: rgba(13, 10, 33, 0.8);
    border: 1px solid rgba(172, 145, 255, 0.3);
    padding: 3px 10px;
    border-radius: 12px;
  }

  /* DOCK DO PROVADOR AO VIVO (FLUTUANTE & DISCRETO) */
  .fitting-dock-clean {
    position: sticky;
    top: 0;
    z-index: 10;
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #130d33;
    border: 1px solid rgba(172, 145, 255, 0.35);
    border-radius: 10px;
    padding: 10px 16px;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.4);
    gap: 14px;
  }

  .dock-avatar-preview {
    width: 36px;
    height: 36px;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .dock-frame-ring {
    width: 34px;
    height: 34px;
    border-radius: 50%;
    border: 2px solid #8E6FFF;
    overflow: hidden;
  }

  .dock-avatar-thumb {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }

  .dock-meta {
    display: flex;
    flex-direction: column;
    flex: 1;
  }

  .dock-title {
    font-size: 0.68rem;
    font-weight: 800;
    letter-spacing: 0.06em;
    color: #8E6FFF;
  }

  .dock-sub {
    font-size: 0.74rem;
    color: #cbd5e1;
  }

  .dock-actions {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .dock-buy-btn {
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #ededed;
    font-size: 0.74rem;
    font-weight: 800;
    border: none;
    border-radius: 6px;
    padding: 6px 12px;
    cursor: pointer;
  }

  .dock-clear-btn {
    background: transparent;
    border: none;
    color: #babcd8;
    font-size: 0.72rem;
    cursor: pointer;
  }

  .dock-clear-btn:hover {
    color: #ef4444;
  }

  /* GRID DE PRODUTOS */
  .shop-grid-section {
    display: flex;
    flex-direction: column;
    gap: 14px;
  }

  .grid-heading-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-bottom: 6px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.05);
  }

  .grid-title {
    font-size: 1rem;
    font-weight: 800;
    color: #ededed;
    margin: 0;
  }

  .grid-subtitle {
    font-size: 0.75rem;
    color: #babcd8;
    margin: 2px 0 0 0;
  }

  .grid-count {
    font-size: 0.72rem;
    color: #9999a7;
  }

  /* ==========================================================================
     CARDS DE PRESTÍGIO / BUNDLES MÍTICOS - MAIORES, IMPONENTES E ÚNICOS
     ========================================================================== */
  .prestige-bundles-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(285px, 1fr));
    gap: 20px;
  }

  .prestige-bundle-card {
    position: relative;
    background: #0d0a21;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 16px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    min-height: 480px;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.45);
    outline: none;
  }

  .prestige-bundle-card:hover {
    transform: translateY(-6px);
    border-color: var(--theme-accent, #8E6FFF);
    box-shadow: 0 20px 48px rgba(0, 0, 0, 0.6), 0 0 28px var(--theme-accent, #8E6FFF)33;
  }

  .bundle-ambient-aura {
    position: absolute;
    inset: 0;
    background: radial-gradient(circle at 50% 18%, var(--theme-accent, #8E6FFF) 0%, transparent 60%);
    opacity: 0.08;
    pointer-events: none;
    transition: opacity 0.3s ease;
  }

  .prestige-bundle-card:hover .bundle-ambient-aura {
    opacity: 0.22;
  }

  /* PALCO DE ARTE / THEATER STAGE (TOPO) */
  .bundle-art-theater {
    position: relative;
    height: 220px;
    background: linear-gradient(180deg, rgba(255, 255, 255, 0.02) 0%, rgba(0, 0, 0, 0.45) 100%);
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    overflow: hidden;
  }

  .theater-glow-orb {
    position: absolute;
    width: 140px;
    height: 140px;
    border-radius: 50%;
    background: radial-gradient(circle, var(--theme-accent, #8E6FFF) 0%, transparent 70%);
    filter: blur(28px);
    opacity: 0.3;
    transition: all 0.4s ease;
  }

  .prestige-bundle-card:hover .theater-glow-orb {
    transform: scale(1.25);
    opacity: 0.55;
  }

  .theater-grid-mesh {
    position: absolute;
    inset: 0;
    background-image: linear-gradient(rgba(255, 255, 255, 0.02) 1px, transparent 1px),
      linear-gradient(90deg, rgba(255, 255, 255, 0.02) 1px, transparent 1px);
    background-size: 20px 20px;
    pointer-events: none;
  }

  .theater-top-badges {
    position: absolute;
    top: 12px;
    left: 14px;
    right: 14px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    z-index: 3;
  }

  .prestige-rarity-badge {
    font-size: 0.65rem;
    font-weight: 800;
    letter-spacing: 0.08em;
    padding: 3px 8px;
    border-radius: 6px;
    text-transform: uppercase;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.4);
  }

  .prestige-rarity-badge.mythic {
    background: linear-gradient(135deg, rgba(168, 85, 247, 0.25) 0%, rgba(236, 72, 153, 0.25) 100%);
    border: 1px solid #a855f7;
    color: #f3e8ff;
  }

  .prestige-rarity-badge.legendary {
    background: linear-gradient(135deg, rgba(245, 158, 11, 0.25) 0%, rgba(234, 88, 12, 0.25) 100%);
    border: 1px solid #f59e0b;
    color: #fef08a;
  }

  .prestige-rarity-badge.studio-pro {
    background: linear-gradient(135deg, rgba(6, 182, 212, 0.25) 0%, rgba(56, 189, 248, 0.25) 100%);
    border: 1px solid #06b6d4;
    color: #cffafe;
  }

  .prestige-discount-chip {
    font-size: 0.7rem;
    font-weight: 900;
    background: #ef4444;
    color: #fff;
    padding: 2px 7px;
    border-radius: 6px;
    box-shadow: 0 2px 8px rgba(239, 68, 68, 0.4);
  }

  .theater-hero-icon-wrap {
    position: relative;
    z-index: 2;
    transition: transform 0.35s ease;
  }

  .prestige-bundle-card:hover .theater-hero-icon-wrap {
    transform: scale(1.12) translateY(-2px);
  }

  .theater-hover-actions {
    position: absolute;
    bottom: 10px;
    display: flex;
    gap: 8px;
    z-index: 3;
    opacity: 0.85;
    transition: opacity 0.2s ease, transform 0.2s ease;
  }

  .prestige-bundle-card:hover .theater-hover-actions {
    opacity: 1;
    transform: translateY(-2px);
  }

  .theater-action-pill {
    background: rgba(13, 10, 33, 0.85);
    border: 1px solid rgba(255, 255, 255, 0.15);
    color: #ededed;
    font-size: 0.7rem;
    font-weight: 700;
    padding: 4px 10px;
    border-radius: 20px;
    backdrop-filter: blur(6px);
    cursor: pointer;
    transition: all 0.2s;
  }

  .theater-action-pill:hover {
    background: var(--theme-accent, #8E6FFF);
    color: #ededed;
    border-color: var(--theme-accent, #8E6FFF);
  }

  .theater-action-pill.audio {
    color: #38bdf8;
    border-color: rgba(56, 189, 248, 0.3);
  }

  .theater-action-pill.audio:hover,
  .theater-action-pill.audio.playing {
    background: #06b6d4;
    color: #ededed;
  }

  /* CORPO DO CARD */
  .bundle-body {
    padding: 16px 18px 18px 18px;
    display: flex;
    flex-direction: column;
    gap: 12px;
    flex: 1;
    z-index: 2;
  }

  .bundle-titles {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .bundle-name {
    font-size: 1.05rem;
    font-weight: 800;
    color: #fff;
    margin: 0;
    letter-spacing: -0.01em;
  }

  .bundle-tagline {
    font-size: 0.72rem;
    font-weight: 700;
    color: var(--theme-accent, #8E6FFF);
    text-transform: uppercase;
    letter-spacing: 0.04em;
  }

  .bundle-lore {
    font-size: 0.76rem;
    color: #babcd8;
    line-height: 1.45;
    margin: 0;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }

  /* FAIXA DE TOKENS INCLUSOS */
  .bundle-includes-strip {
    display: flex;
    flex-direction: column;
    gap: 6px;
    background: rgba(0, 0, 0, 0.25);
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 8px;
    padding: 8px 10px;
  }

  .includes-label {
    font-size: 0.62rem;
    font-weight: 800;
    letter-spacing: 0.06em;
    color: #9999a7;
  }

  .tokens-row {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }

  .token-pill {
    display: flex;
    align-items: center;
    gap: 4px;
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 4px;
    padding: 2px 6px;
    font-size: 0.68rem;
    color: #cbd5e1;
    white-space: nowrap;
  }

  .token-icon {
    font-size: 0.7rem;
  }

  .token-text {
    font-weight: 600;
  }

  /* PREÇOS E CTA */
  .bundle-pricing-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-top: auto;
    padding-top: 10px;
    border-top: 1px solid rgba(255, 255, 255, 0.06);
    gap: 12px;
  }

  .bundle-prices-col {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .bundle-fiat-row {
    display: flex;
    align-items: baseline;
    gap: 6px;
  }

  .current-fiat {
    font-size: 1.05rem;
    font-weight: 900;
    color: #fff;
  }

  .original-fiat {
    font-size: 0.72rem;
    color: #9999a7;
    text-decoration: line-through;
  }

  .bundle-zip-row {
    display: flex;
    align-items: center;
    gap: 4px;
    font-size: 0.72rem;
    font-weight: 700;
    color: #ac91ff;
  }

  .bundle-unlock-cta {
    display: flex;
    align-items: center;
    gap: 6px;
    background: linear-gradient(135deg, var(--theme-accent, #8E6FFF) 0%, rgba(172, 145, 255, 0.8) 100%);
    color: #ededed;
    border: none;
    border-radius: 8px;
    padding: 8px 14px;
    font-size: 0.78rem;
    font-weight: 800;
    cursor: pointer;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.3);
    transition: all 0.2s;
  }

  .prestige-bundle-card:hover .bundle-unlock-cta {
    background: #ac91ff;
    transform: translateY(-1px);
    box-shadow: 0 6px 18px var(--theme-accent, #8E6FFF)66;
  }

  .arrow-glyph {
    font-size: 0.85rem;
    transition: transform 0.2s;
  }

  .bundle-unlock-cta:hover .arrow-glyph {
    transform: translateX(3px);
  }

  .clean-product-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
    gap: 16px;
  }

  /* CARD DE ITEM PADRONIZADO LOQUI */
  .clean-item-card {
    background: #0d0a21;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 12px;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 10px;
    cursor: pointer;
    transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
    outline: none;
  }

  .clean-item-card:hover {
    border-color: rgba(172, 145, 255, 0.4);
    transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.35);
  }

  .card-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .rarity-tag {
    font-size: 0.62rem;
    font-weight: 800;
    letter-spacing: 0.05em;
    padding: 2px 6px;
    border-radius: 4px;
  }

  .rarity-tag.mythic {
    background: rgba(168, 85, 247, 0.15);
    border: 1px solid rgba(168, 85, 247, 0.35);
    color: #d8b4fe;
  }

  .rarity-tag.legendary {
    background: rgba(245, 158, 11, 0.15);
    border: 1px solid rgba(245, 158, 11, 0.35);
    color: #fde68a;
  }

  .rarity-tag.speed-exclusive {
    background: rgba(172, 145, 255, 0.15);
    border: 1px solid rgba(172, 145, 255, 0.35);
    color: #ddff6f;
  }

  .rarity-tag.studio-pro {
    background: rgba(6, 182, 212, 0.15);
    border: 1px solid rgba(6, 182, 212, 0.35);
    color: #a5f3fc;
  }

  .rarity-tag.rare {
    background: rgba(59, 130, 246, 0.15);
    border: 1px solid rgba(59, 130, 246, 0.35);
    color: #bfdbfe;
  }

  .discount-chip {
    font-size: 0.65rem;
    font-weight: 800;
    background: #ef4444;
    color: #fff;
    padding: 1px 5px;
    border-radius: 4px;
  }

  .speed-perk-tag {
    font-size: 0.62rem;
    font-weight: 800;
    color: #8E6FFF;
    background: rgba(172, 145, 255, 0.1);
    padding: 1px 5px;
    border-radius: 4px;
  }

  .sound-chip {
    font-size: 0.62rem;
    font-weight: 700;
    color: #06b6d4;
    background: rgba(6, 182, 212, 0.1);
    padding: 1px 5px;
    border-radius: 4px;
  }

  .free-chip {
    font-size: 0.62rem;
    font-weight: 800;
    color: #ac91ff;
    background: rgba(142, 111, 255, 0.15);
    padding: 1px 5px;
    border-radius: 4px;
  }

  .card-visual {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 10px 0;
    gap: 6px;
  }

  .items-count-badge {
    font-size: 0.62rem;
    font-weight: 700;
    color: #9999a7;
  }

  .card-text {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .item-title {
    font-size: 0.88rem;
    font-weight: 800;
    color: #ededed;
    margin: 0;
  }

  .item-desc {
    font-size: 0.72rem;
    color: #babcd8;
    line-height: 1.4;
    margin: 2px 0 0 0;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }

  .audio-preview-row {
    background: rgba(6, 182, 212, 0.08);
    border: 1px solid rgba(6, 182, 212, 0.2);
    color: #38bdf8;
    border-radius: 6px;
    padding: 5px 8px;
    font-size: 0.7rem;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.2s;
    text-align: center;
  }

  .audio-preview-row:hover,
  .audio-preview-row.playing {
    background: rgba(6, 182, 212, 0.18);
  }

  .card-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-top: auto;
    padding-top: 8px;
    border-top: 1px solid rgba(255, 255, 255, 0.05);
    gap: 6px;
  }

  .price-stack {
    display: flex;
    flex-direction: column;
  }

  .fiat-val {
    font-size: 0.88rem;
    font-weight: 800;
    color: #fff;
  }

  .zip-val {
    display: flex;
    align-items: center;
    gap: 3px;
    font-size: 0.7rem;
    font-weight: 700;
    color: #ac91ff;
  }

  .zip-val.large {
    font-size: 0.9rem;
  }

  .card-actions {
    display: flex;
    gap: 6px;
  }

  .btn-try {
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.08);
    color: #cbd5e1;
    font-size: 0.72rem;
    font-weight: 700;
    padding: 4px 8px;
    border-radius: 6px;
    cursor: pointer;
    transition: all 0.2s;
  }

  .btn-try:hover {
    color: #8E6FFF;
    border-color: #8E6FFF;
  }

  .btn-buy {
    background: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #ededed;
    font-size: 0.72rem;
    font-weight: 800;
    border: none;
    padding: 5px 10px;
    border-radius: 6px;
    cursor: pointer;
    transition: all 0.2s;
  }

  .btn-buy:hover {
    background: #ac91ff;
  }

  .btn-buy.wide {
    width: 100%;
    padding: 6px 12px;
  }

  .btn-buy.emerald-glow {
    background: linear-gradient(135deg, #8E6FFF 0%, #5e30ff 100%);
    color: #ededed;
  }

  /* COFRE ZIP BANNER */
  .zip-vault-banner-clean {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: linear-gradient(135deg, #091a14 0%, #0d0a21 100%);
    border: 1px solid rgba(142, 111, 255, 0.25);
    border-radius: 12px;
    padding: 16px 20px;
  }

  .vault-title {
    font-size: 1.15rem;
    font-weight: 800;
    color: #ac91ff;
    margin: 0;
  }

  .vault-sub {
    font-size: 0.75rem;
    color: #babcd8;
    margin: 3px 0 0 0;
  }

  .vault-balance-chip {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    gap: 2px;
  }

  .vault-label {
    font-size: 0.62rem;
    font-weight: 800;
    color: #ddff6f;
  }

  .vault-amount {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 1.15rem;
    font-weight: 900;
    color: #fff;
  }

  /* MODAL DE CHECKOUT (PADRÃO LOQUI MODAL) */
  .modal-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.78);
    backdrop-filter: blur(8px);
    z-index: 1000;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 24px;
  }

  .checkout-modal-clean {
    position: relative;
    background: #0d0a21;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 16px;
    width: 100%;
    max-width: 800px;
    overflow: hidden;
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.65);
    outline: none;
  }

  .modal-close-btn {
    position: absolute;
    top: 14px;
    right: 14px;
    width: 28px;
    height: 28px;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.06);
    border: none;
    color: #babcd8;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 10;
    transition: all 0.2s;
  }

  .modal-close-btn:hover {
    background: rgba(255, 255, 255, 0.15);
    color: #fff;
  }

  .modal-two-columns {
    display: grid;
    grid-template-columns: 280px 1fr;
  }

  .modal-stage-col {
    background: #080023;
    border-right: 1px solid rgba(255, 255, 255, 0.06);
    padding: 28px 20px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 14px;
  }

  .stage-badge {
    font-size: 0.65rem;
    font-weight: 800;
    color: #8E6FFF;
    background: rgba(172, 145, 255, 0.1);
    border: 1px solid rgba(172, 145, 255, 0.25);
    padding: 2px 8px;
    border-radius: 4px;
  }

  .stage-avatar-circle {
    position: relative;
    width: 90px;
    height: 90px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .stage-avatar {
    width: 76px;
    height: 76px;
    border-radius: 50%;
    object-fit: cover;
  }

  .stage-avatar-ring {
    position: absolute;
    inset: 0;
    border-radius: 50%;
    border: 2px solid;
    box-shadow: 0 0 16px var(--stage-color, #8E6FFF);
  }

  .stage-user-caption {
    font-size: 0.72rem;
    color: #babcd8;
    text-align: center;
  }

  .stage-sound-btn {
    background: rgba(6, 182, 212, 0.1);
    border: 1px solid rgba(6, 182, 212, 0.3);
    color: #38bdf8;
    padding: 6px 12px;
    border-radius: 6px;
    font-size: 0.72rem;
    font-weight: 700;
    cursor: pointer;
  }

  .modal-details-col {
    padding: 28px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .details-meta {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .category-tag {
    font-size: 0.65rem;
    font-weight: 800;
    color: #9999a7;
  }

  .item-heading {
    font-size: 1.35rem;
    font-weight: 800;
    color: #fff;
    margin: 0;
  }

  .item-subhead {
    font-size: 0.76rem;
    font-weight: 600;
    color: #8E6FFF;
  }

  .item-synopsis {
    font-size: 0.78rem;
    color: #babcd8;
    line-height: 1.45;
    margin: 0;
  }

  .payment-group {
    display: flex;
    flex-direction: column;
    gap: 8px;
    margin-top: 6px;
  }

  .group-title {
    font-size: 0.7rem;
    font-weight: 800;
    color: #cbd5e1;
    text-transform: uppercase;
  }

  .payment-row-btn {
    display: flex;
    align-items: center;
    gap: 12px;
    background: #130d33;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 10px;
    padding: 10px 14px;
    cursor: pointer;
    color: inherit;
    text-align: left;
    transition: all 0.2s;
  }

  .payment-row-btn:hover {
    border-color: #8E6FFF;
    background: #141e2b;
  }

  .pay-icon {
    font-size: 1.3rem;
  }

  .pay-info {
    display: flex;
    flex-direction: column;
    flex: 1;
  }

  .pay-title {
    font-size: 0.82rem;
    font-weight: 700;
    color: #fff;
  }

  .pay-sub {
    font-size: 0.7rem;
    color: #babcd8;
  }

  .pay-price {
    font-size: 0.9rem;
    font-weight: 800;
    color: #ac91ff;
  }

  .pay-price.zip {
    color: #8E6FFF;
  }

  .text-green { color: #ac91ff; }
  .text-red { color: #f87171; }

  .purchase-success-pill {
    display: flex;
    align-items: center;
    gap: 10px;
    background: rgba(172, 145, 255, 0.12);
    border: 1px solid #8E6FFF;
    border-radius: 8px;
    padding: 10px 14px;
  }

  .check-icon {
    font-size: 1.2rem;
    color: #8E6FFF;
    font-weight: 900;
  }

  .security-caption {
    font-size: 0.65rem;
    color: #9999a7;
    margin-top: auto;
    padding-top: 10px;
  }

  @media (max-width: 900px) {
    .hero-showcase-clean {
      grid-template-columns: 1fr;
    }
    .hero-avatar-side {
      display: none;
    }
    .modal-two-columns {
      grid-template-columns: 1fr;
    }
    .modal-stage-col {
      display: none;
    }
  }
</style>
