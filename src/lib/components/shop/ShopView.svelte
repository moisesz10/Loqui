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
  let isFittingRoomDockOpen = $state(true);

  // Provador interativo
  function equipInFittingRoom(item: ShopItem) {
    if (item.type === 'avatar-frame') {
      fittedFrame = item;
    } else if (item.type === 'profile-effect') {
      fittedEffect = item;
    } else if (item.type === 'bundle') {
      // Bundles equipam ambos
      fittedFrame = LOQUI_AVATAR_FRAMES.find((f) => f.colorAccent === item.colorAccent) || LOQUI_AVATAR_FRAMES[0];
      fittedEffect = LOQUI_PROFILE_EFFECTS.find((e) => e.colorAccent === item.colorAccent) || LOQUI_PROFILE_EFFECTS[0];
    }
    if (item.soundSampleId) {
      playSoundPreview(item);
    } else {
      soundService.playMessage();
    }
  }

  function clearFittingRoom() {
    fittedFrame = null;
    fittedEffect = null;
    soundService.playLeaveVoice();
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
      soundService.playAchievement();
    } else {
      alert(
        `Saldo insuficiente: você possui ${currentZip} Zip e este item custa ${cost.toLocaleString()} Zip.\nGanhe mais Zip cumprindo Quests diárias!`
      );
    }
  }

  function handleBuyWithMoney(item: ShopItem) {
    purchaseSuccess = true;
    soundService.playAchievement();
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
        return 'STUDIO PRO';
      case 'rare':
      default:
        return 'RARO';
    }
  }
</script>

<div class="shop-container" role="main" aria-label="Loqui Armory & Marketplace">
  <!-- CABEÇALHO SUPERIOR UNIFICADO LOQUI ARMORY -->
  <header class="armory-header">
    <div class="armory-brand-cluster">
      <div class="brand-logo-wrap">
        <LoquiLogo size={28} glow={true} />
        <span class="live-dot"></span>
      </div>
      <div class="brand-text">
        <div class="title-with-tag">
          <h1 class="brand-title">Loqui Armory</h1>
          <span class="season-badge">SEASON 1 • OPERATIVO ZERO</span>
        </div>
        <p class="brand-sub">Mercado Oficial de Cosméticos Reativos, Áudio Hi-Fi e Vouchers Speed</p>
      </div>
    </div>

    <!-- PAINEL DIREITO: SPEED PERK + CARTEIRA ZIP -->
    <div class="armory-header-right">
      <button type="button" class="speed-perk-chip" onclick={() => appState.setHomeTab('speed')}>
        <div class="perk-icon">⚡</div>
        <div class="perk-info">
          <span class="perk-title">LOQUI SPEED PERK</span>
          <span class="perk-val">-35% em todo o Armory</span>
        </div>
      </button>

      <div class="zip-wallet-pill">
        <div class="zip-amount-display">
          <ZipGem size={20} glow={true} />
          <span class="zip-number">{(appState.currentUser.zip ?? 0).toLocaleString()}</span>
          <span class="zip-currency">ZIP</span>
        </div>
        <button
          class="zip-earn-btn"
          onclick={() => appState.setHomeTab('quests')}
          title="Cumprir Quests e Conquistas para ganhar Zip gratuitamente"
        >
          + Ganhar
        </button>
      </div>
    </div>
  </header>

  <!-- BARRA DE CATEGORIAS E BUSCA -->
  <div class="armory-nav-bar">
    <nav class="category-tabs" aria-label="Navegação do Armory">
      <button
        class="cat-tab-btn"
        class:active={activeShopTab === 'featured'}
        onclick={() => (activeShopTab = 'featured')}
      >
        <span class="tab-icon">🔥</span>
        <span>Destaques & Bundles</span>
        <span class="tab-count">{LOQUI_FEATURED_BUNDLES.length}</span>
      </button>

      <button
        class="cat-tab-btn"
        class:active={activeShopTab === 'frames'}
        onclick={() => (activeShopTab = 'frames')}
      >
        <span class="tab-icon">👑</span>
        <span>Auras & Molduras</span>
        <span class="tab-count">{LOQUI_AVATAR_FRAMES.length}</span>
      </button>

      <button
        class="cat-tab-btn"
        class:active={activeShopTab === 'effects'}
        onclick={() => (activeShopTab = 'effects')}
      >
        <span class="tab-icon">⚡</span>
        <span>Efeitos de Perfil</span>
        <span class="tab-count">{LOQUI_PROFILE_EFFECTS.length}</span>
      </button>

      <button
        class="cat-tab-btn"
        class:active={activeShopTab === 'soundpacks'}
        onclick={() => (activeShopTab = 'soundpacks')}
      >
        <span class="tab-icon">🎧</span>
        <span>Soundpacks de Voz</span>
        <span class="tab-count">{LOQUI_SOUNDPACKS.length}</span>
      </button>

      <button
        class="cat-tab-btn zip-special-tab"
        class:active={activeShopTab === 'zip'}
        onclick={() => (activeShopTab = 'zip')}
      >
        <ZipGem size={15} glow={true} />
        <span>Cofre Zip (Grátis)</span>
        <span class="tab-count">{LOQUI_ZIP_REWARDS.length}</span>
      </button>
    </nav>

    <!-- BARRA DE PESQUISA ESTILIZADA -->
    <div class="armory-search-container">
      <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <circle cx="11" cy="11" r="8" />
        <line x1="21" y1="21" x2="16.65" y2="16.65" />
      </svg>
      <input
        type="text"
        placeholder="Buscar cosméticos ou soundpacks..."
        bind:value={searchQuery}
        class="armory-search-input"
      />
      {#if searchQuery}
        <button class="clear-search-btn" onclick={() => (searchQuery = '')} aria-label="Limpar busca">✕</button>
      {/if}
    </div>
  </div>

  <!-- CONTEÚDO PRINCIPAL COM SCROLL -->
  <div class="armory-viewport">
    <!-- HERO SHOWCASE: COLEÇÃO DA TEMPORADA (CYBER GENESIS) -->
    {#if activeShopTab === 'featured' && !searchQuery}
      <section class="season-hero-stage">
        <div class="hero-backdrop-glow"></div>
        <div class="hero-grid-pattern"></div>

        <div class="hero-info-column">
          <div class="hero-meta-row">
            <span class="meta-tag-cyan">OPERATIVO ZERO</span>
            <span class="meta-timer">⏳ Encerra em 4d 18h</span>
          </div>

          <h2 class="hero-headline">Coleção Mítica Cyber Genesis</h2>
          <p class="hero-narrative">
            A coleção mais avançada do ecossistema Loqui. Equipe a Aura Neon Emerald reativa a
            decibéis de voz, os relâmpagos de perfil High-Voltage, o Soundpack Neo-Tokyo e a insígnia
            holográfica exclusiva.
          </p>

          <div class="hero-bundle-specs">
            <div class="spec-item">
              <span class="spec-dot green"></span>
              <span>Aura Reativa de Voz</span>
            </div>
            <div class="spec-item">
              <span class="spec-dot cyan"></span>
              <span>Efeito Perfil 4K</span>
            </div>
            <div class="spec-item">
              <span class="spec-dot purple"></span>
              <span>Soundpack Sintetizado</span>
            </div>
            <div class="spec-item">
              <span class="spec-dot gold"></span>
              <span>Insígnia Fundador</span>
            </div>
          </div>

          <div class="hero-cta-group">
            <button
              class="hero-buy-btn"
              onclick={() => openPurchaseModal(LOQUI_FEATURED_BUNDLES[0])}
            >
              <span>Desbloquear Coleção</span>
              <span class="hero-price-tag">R$ 34,90 <small>R$ 54,90</small></span>
            </button>

            <button
              class="hero-fit-btn"
              onclick={() => equipInFittingRoom(LOQUI_FEATURED_BUNDLES[0])}
            >
              <span class="btn-icon">⚡</span>
              <span>Provar no Meu Avatar</span>
            </button>

            <button
              class="hero-audio-sample-btn"
              class:playing={isPlayingAudioSample === LOQUI_FEATURED_BUNDLES[0].id}
              onclick={(e) => playSoundPreview(LOQUI_FEATURED_BUNDLES[0], e)}
            >
              <span>▶ Ouvir Áudio Cyber</span>
            </button>
          </div>
        </div>

        <!-- STAGE VISUAL DO HERO COM AVATAR FLUTUANTE HOLOGRÁFICO -->
        <div class="hero-visual-stage">
          <div class="hologram-pedestal"></div>
          <div class="hologram-avatar-wrap">
            <div class="reactive-aura-ring"></div>
            <img
              src={appState.currentUser.avatarUrl}
              alt="Avatar em Destaque"
              class="hologram-avatar-img"
            />
            <div class="hologram-scanline"></div>
          </div>
          <div class="floating-badge-preview">
            <CosmeticIcon id="speed-bolt" size={32} colorAccent="#10b981" glow={true} animated={true} />
            <span>MÍTICO • 4 ITENS</span>
          </div>
        </div>
      </section>
    {/if}

    <!-- DOCK DO PROVADOR AO VIVO (FITTING ROOM DOCK) -->
    {#if fittedFrame || fittedEffect}
      <aside class="fitting-room-dock" aria-label="Provador ao Vivo">
        <div class="dock-header">
          <div class="dock-title-row">
            <span class="dock-live-pulse"></span>
            <span class="dock-title">PROVADOR AO VIVO</span>
          </div>
          <button class="dock-clear-btn" onclick={clearFittingRoom} title="Remover itens em teste">
            ✕ Limpar Teste
          </button>
        </div>

        <div class="dock-body">
          <div class="dock-avatar-preview">
            {#if fittedEffect}
              <div class="dock-effect-aura" style="--effect-color: {fittedEffect.colorAccent};"></div>
            {/if}
            <div class="dock-frame-container" style="border-color: {fittedFrame?.colorAccent || '#10b981'};">
              <img src={appState.currentUser.avatarUrl} alt="Provador Avatar" class="dock-avatar" />
            </div>
          </div>

          <div class="dock-info">
            <span class="dock-user-label">{appState.currentUser.displayName}</span>
            <div class="dock-equipped-tags">
              {#if fittedFrame}
                <span class="dock-tag" style="color: {fittedFrame.colorAccent}; border-color: {fittedFrame.colorAccent}44;">
                  Moldura: {fittedFrame.title}
                </span>
              {/if}
              {#if fittedEffect}
                <span class="dock-tag" style="color: {fittedEffect.colorAccent}; border-color: {fittedEffect.colorAccent}44;">
                  Efeito: {fittedEffect.title}
                </span>
              {/if}
            </div>
          </div>

          <div class="dock-actions">
            {#if fittedFrame}
              <button
                class="dock-buy-primary"
                onclick={() => openPurchaseModal(fittedFrame!)}
              >
                Comprar Seleção
              </button>
            {:else if fittedEffect}
              <button
                class="dock-buy-primary"
                onclick={() => openPurchaseModal(fittedEffect!)}
              >
                Comprar Seleção
              </button>
            {/if}
          </div>
        </div>
      </aside>
    {/if}

    <!-- ==================== CATÁLOGO PRINCIPAL ==================== -->
    <main class="catalog-content-area">
      <!-- ABA: DESTAQUES & BUNDLES -->
      {#if activeShopTab === 'featured'}
        <section class="catalog-section">
          <div class="section-heading">
            <div>
              <h3 class="section-title">Coleções & Pacotes Míticos</h3>
              <p class="section-desc">Conjuntos completos com desconto e itens cosméticos coordenados</p>
            </div>
            <span class="section-counter">{filterItems(LOQUI_FEATURED_BUNDLES).length} Coleções</span>
          </div>

          <div class="bundles-cards-grid">
            {#each filterItems(LOQUI_FEATURED_BUNDLES) as item (item.id)}
              <div
                class="armory-card bundle-card-variant"
                style="--card-accent: {item.colorAccent};"
                role="button"
                tabindex="0"
                onclick={() => openPurchaseModal(item)}
                onkeydown={(e) => e.key === 'Enter' && openPurchaseModal(item)}
              >
                <div class="card-glow-bg"></div>
                <div class="card-header-bar">
                  <span class="rarity-pill {item.rarity}">{getRarityLabel(item.rarity)}</span>
                  {#if item.discountPercent}
                    <span class="discount-badge">-{item.discountPercent}%</span>
                  {/if}
                </div>

                <div class="card-visual-center">
                  <CosmeticIcon id={item.iconSvgId} size={64} colorAccent={item.colorAccent} glow={true} animated={true} />
                  {#if item.bundleItemsCount}
                    <div class="bundle-count-pill">{item.bundleItemsCount} ITENS INCLUSOS</div>
                  {/if}
                </div>

                <div class="card-info-block">
                  <h4 class="card-item-title">{item.title}</h4>
                  {#if item.subtitle}
                    <span class="card-item-subtitle">{item.subtitle}</span>
                  {/if}
                  <p class="card-item-desc">{item.description}</p>
                </div>

                {#if item.soundSampleId}
                  <button
                    type="button"
                    class="card-sound-preview-btn"
                    class:playing={isPlayingAudioSample === item.id}
                    onclick={(e) => playSoundPreview(item, e)}
                  >
                    <span>▶ Ouvir Amostra Sonora</span>
                  </button>
                {/if}

                <div class="card-footer-pricing">
                  <div class="pricing-columns">
                    {#if item.priceBrl}
                      <div class="money-price-row">
                        <span class="price-val">R$ {item.priceBrl.toFixed(2).replace('.', ',')}</span>
                      </div>
                    {/if}
                    {#if item.priceZip}
                      <div class="zip-price-row">
                        <ZipGem size={14} glow={true} />
                        <span class="zip-val">{item.priceZip.toLocaleString()} Zip</span>
                      </div>
                    {/if}
                  </div>

                  <div class="card-btn-duo">
                    <button
                      type="button"
                      class="card-try-btn"
                      onclick={(e) => {
                        e.stopPropagation();
                        equipInFittingRoom(item);
                      }}
                      title="Provar no Avatar"
                    >
                      Provar
                    </button>
                    <button type="button" class="card-get-btn">Adquirir</button>
                  </div>
                </div>
              </div>
            {/each}
          </div>
        </section>

      <!-- ABA: AURAS & MOLDURAS DE AVATAR -->
      {:else if activeShopTab === 'frames'}
        <section class="catalog-section">
          <div class="section-heading">
            <div>
              <h3 class="section-title">Auras & Molduras de Avatar</h3>
              <p class="section-desc">Efeitos animados de alta resolução e auras sincronizadas com voz</p>
            </div>
            <span class="section-counter">{filterItems(LOQUI_AVATAR_FRAMES).length} Molduras</span>
          </div>

          <div class="standard-cards-grid">
            {#each filterItems(LOQUI_AVATAR_FRAMES) as item (item.id)}
              <div
                class="armory-card standard-card-variant"
                style="--card-accent: {item.colorAccent};"
                role="button"
                tabindex="0"
                onclick={() => openPurchaseModal(item)}
                onkeydown={(e) => e.key === 'Enter' && openPurchaseModal(item)}
              >
                <div class="card-header-bar">
                  <span class="rarity-pill {item.rarity}">{getRarityLabel(item.rarity)}</span>
                  {#if item.isSpeedExclusive}
                    <span class="speed-perk-badge">SPEED</span>
                  {/if}
                </div>

                <div class="card-visual-center">
                  <CosmeticIcon id={item.iconSvgId} size={54} colorAccent={item.colorAccent} glow={true} />
                </div>

                <div class="card-info-block">
                  <h4 class="card-item-title">{item.title}</h4>
                  {#if item.subtitle}
                    <span class="card-item-subtitle">{item.subtitle}</span>
                  {/if}
                  <p class="card-item-desc">{item.description}</p>
                </div>

                <div class="card-footer-pricing">
                  <div class="pricing-columns">
                    {#if item.priceBrl}
                      <span class="price-val">R$ {item.priceBrl.toFixed(2).replace('.', ',')}</span>
                    {/if}
                    {#if item.priceZip}
                      <div class="zip-price-row">
                        <ZipGem size={13} />
                        <span class="zip-val">{item.priceZip.toLocaleString()} Zip</span>
                      </div>
                    {/if}
                  </div>

                  <div class="card-btn-duo">
                    <button
                      type="button"
                      class="card-try-btn"
                      onclick={(e) => {
                        e.stopPropagation();
                        equipInFittingRoom(item);
                      }}
                    >
                      Provar
                    </button>
                    <button type="button" class="card-get-btn">Adquirir</button>
                  </div>
                </div>
              </div>
            {/each}
          </div>
        </section>

      <!-- ABA: EFEITOS DE PERFIL -->
      {:else if activeShopTab === 'effects'}
        <section class="catalog-section">
          <div class="section-heading">
            <div>
              <h3 class="section-title">Efeitos Cinemáticos de Perfil</h3>
              <p class="section-desc">Partículas volumétricas, equalizadores dinâmicos e cascatas de dados</p>
            </div>
            <span class="section-counter">{filterItems(LOQUI_PROFILE_EFFECTS).length} Efeitos</span>
          </div>

          <div class="standard-cards-grid">
            {#each filterItems(LOQUI_PROFILE_EFFECTS) as item (item.id)}
              <div
                class="armory-card standard-card-variant"
                style="--card-accent: {item.colorAccent};"
                role="button"
                tabindex="0"
                onclick={() => openPurchaseModal(item)}
                onkeydown={(e) => e.key === 'Enter' && openPurchaseModal(item)}
              >
                <div class="card-header-bar">
                  <span class="rarity-pill {item.rarity}">{getRarityLabel(item.rarity)}</span>
                  {#if item.isSpeedExclusive}
                    <span class="speed-perk-badge">SPEED</span>
                  {/if}
                </div>

                <div class="card-visual-center">
                  <CosmeticIcon id={item.iconSvgId} size={54} colorAccent={item.colorAccent} glow={true} />
                </div>

                <div class="card-info-block">
                  <h4 class="card-item-title">{item.title}</h4>
                  {#if item.subtitle}
                    <span class="card-item-subtitle">{item.subtitle}</span>
                  {/if}
                  <p class="card-item-desc">{item.description}</p>
                </div>

                <div class="card-footer-pricing">
                  <div class="pricing-columns">
                    {#if item.priceBrl}
                      <span class="price-val">R$ {item.priceBrl.toFixed(2).replace('.', ',')}</span>
                    {/if}
                    {#if item.priceZip}
                      <div class="zip-price-row">
                        <ZipGem size={13} />
                        <span class="zip-val">{item.priceZip.toLocaleString()} Zip</span>
                      </div>
                    {/if}
                  </div>

                  <div class="card-btn-duo">
                    <button
                      type="button"
                      class="card-try-btn"
                      onclick={(e) => {
                        e.stopPropagation();
                        equipInFittingRoom(item);
                      }}
                    >
                      Provar
                    </button>
                    <button type="button" class="card-get-btn">Adquirir</button>
                  </div>
                </div>
              </div>
            {/each}
          </div>
        </section>

      <!-- ABA: SOUNDPACKS DE VOZ SINTETIZADOS -->
      {:else if activeShopTab === 'soundpacks'}
        <section class="catalog-section">
          <div class="section-heading">
            <div>
              <h3 class="section-title">Soundpacks de Voz Loqui Engine</h3>
              <p class="section-desc">Efeitos sonoros sintetizados em tempo real (0ms latência) para salas de voz</p>
            </div>
            <span class="section-counter">{filterItems(LOQUI_SOUNDPACKS).length} Soundpacks</span>
          </div>

          <div class="standard-cards-grid">
            {#each filterItems(LOQUI_SOUNDPACKS) as item (item.id)}
              <div
                class="armory-card soundpack-card-variant"
                style="--card-accent: {item.colorAccent};"
                role="button"
                tabindex="0"
                onclick={() => openPurchaseModal(item)}
                onkeydown={(e) => e.key === 'Enter' && openPurchaseModal(item)}
              >
                <div class="card-header-bar">
                  <span class="rarity-pill {item.rarity}">{getRarityLabel(item.rarity)}</span>
                  <span class="sound-tag">OPUS 384K</span>
                </div>

                <div class="card-visual-center">
                  <CosmeticIcon id={item.iconSvgId} size={54} colorAccent={item.colorAccent} glow={true} />
                </div>

                <div class="card-info-block">
                  <h4 class="card-item-title">{item.title}</h4>
                  {#if item.subtitle}
                    <span class="card-item-subtitle">{item.subtitle}</span>
                  {/if}
                  <p class="card-item-desc">{item.description}</p>
                </div>

                <button
                  type="button"
                  class="card-sound-preview-btn active-state"
                  class:playing={isPlayingAudioSample === item.id}
                  onclick={(e) => playSoundPreview(item, e)}
                >
                  <span class="play-icon">▶</span>
                  <span>{isPlayingAudioSample === item.id ? 'Reproduzindo...' : 'Ouvir Amostra'}</span>
                </button>

                <div class="card-footer-pricing">
                  <div class="pricing-columns">
                    {#if item.priceBrl}
                      <span class="price-val">R$ {item.priceBrl.toFixed(2).replace('.', ',')}</span>
                    {/if}
                    {#if item.priceZip}
                      <div class="zip-price-row">
                        <ZipGem size={13} />
                        <span class="zip-val">{item.priceZip.toLocaleString()} Zip</span>
                      </div>
                    {/if}
                  </div>

                  <div class="card-btn-duo">
                    <button type="button" class="card-get-btn wide">Adquirir Soundpack</button>
                  </div>
                </div>
              </div>
            {/each}
          </div>
        </section>

      <!-- ABA: COFRE DE RECOMPENSAS ZIP (100% GRÁTIS COM QUESTS) -->
      {:else if activeShopTab === 'zip'}
        <section class="zip-vault-hero">
          <div class="vault-info">
            <div class="vault-title-row">
              <ZipGem size={30} glow={true} />
              <h3 class="vault-title">Cofre de Recompensas Zip</h3>
            </div>
            <p class="vault-desc">
              Itens 100% gratuitos conquistados com o seu tempo de jogo, vitórias e quests no Loqui.
              Sem necessidade de gastar dinheiro real!
            </p>
          </div>

          <div class="vault-balance-box">
            <span class="vault-balance-label">SEU SALDO ATUAL:</span>
            <div class="vault-balance-num">
              <ZipGem size={26} glow={true} />
              <span>{(appState.currentUser.zip ?? 0).toLocaleString()}</span>
            </div>
            <button
              class="vault-earn-more-btn"
              onclick={() => appState.setHomeTab('quests')}
            >
              + Ganhar mais Zip em Quests
            </button>
          </div>
        </section>

        <section class="catalog-section">
          <div class="section-heading">
            <div>
              <h3 class="section-title">Recompensas Resgatáveis</h3>
              <p class="section-desc">Passe Speed, cosméticos de prestígio e distintivos de honra</p>
            </div>
            <span class="section-counter">{filterItems(LOQUI_ZIP_REWARDS).length} Itens</span>
          </div>

          <div class="standard-cards-grid">
            {#each filterItems(LOQUI_ZIP_REWARDS) as item (item.id)}
              <div
                class="armory-card zip-item-card-variant"
                style="--card-accent: {item.colorAccent};"
                role="button"
                tabindex="0"
                onclick={() => openPurchaseModal(item)}
                onkeydown={(e) => e.key === 'Enter' && openPurchaseModal(item)}
              >
                <div class="card-header-bar">
                  <span class="rarity-pill {item.rarity}">{getRarityLabel(item.rarity)}</span>
                  <span class="zip-free-badge">100% GRÁTIS</span>
                </div>

                <div class="card-visual-center">
                  <CosmeticIcon id={item.iconSvgId} size={54} colorAccent={item.colorAccent} glow={true} />
                </div>

                <div class="card-info-block">
                  <h4 class="card-item-title">{item.title}</h4>
                  {#if item.subtitle}
                    <span class="card-item-subtitle">{item.subtitle}</span>
                  {/if}
                  <p class="card-item-desc">{item.description}</p>
                </div>

                <div class="card-footer-pricing">
                  <div class="pricing-columns">
                    <div class="zip-price-row large">
                      <ZipGem size={16} glow={true} />
                      <span class="zip-val bold">{item.priceZip?.toLocaleString()} Zip</span>
                    </div>
                  </div>

                  <div class="card-btn-duo">
                    <button
                      type="button"
                      class="card-get-btn wide zip-glow"
                      onclick={(e) => {
                        e.stopPropagation();
                        openPurchaseModal(item);
                      }}
                    >
                      Resgatar
                    </button>
                  </div>
                </div>
              </div>
            {/each}
          </div>
        </section>
      {/if}
    </main>
  </div>

  <!-- MODAL DE CHECKOUT & PROVADOR EXPANDIDO (PURCHASE MODAL) -->
  {#if previewItem}
    <div class="checkout-backdrop" role="presentation" onclick={closePurchaseModal}>
      <!-- svelte-ignore a11y_click_events_have_key_events -->
      <div
        class="checkout-modal"
        role="dialog"
        tabindex="-1"
        aria-modal="true"
        aria-label="Checkout Loqui Armory"
        onclick={(e) => e.stopPropagation()}
      >
        <button class="checkout-close-btn" onclick={closePurchaseModal} aria-label="Fechar">✕</button>

        <div class="checkout-layout">
          <!-- LADO ESQUERDO: PROVADOR VISUAL DO ITEM NO AVATAR -->
          <div class="checkout-stage-side" style="--stage-accent: {previewItem.colorAccent};">
            <span class="stage-tag-badge">PROVADOR AO VIVO</span>

            <div class="stage-avatar-display">
              <div class="stage-glow-ambient"></div>
              <div class="stage-avatar-box">
                <img src={appState.currentUser.avatarUrl} alt="Seu Avatar" class="stage-avatar-img" />
                <div class="stage-frame-overlay" style="border-color: {previewItem.colorAccent};"></div>
              </div>
            </div>

            <span class="stage-preview-caption">
              Visualização ao vivo no perfil de <strong>{appState.currentUser.displayName}</strong>
            </span>

            {#if previewItem.soundSampleId}
              <button
                type="button"
                class="stage-audio-test-btn"
                class:playing={isPlayingAudioSample === previewItem.id}
                onclick={(e) => playSoundPreview(previewItem!, e)}
              >
                <span>▶ Testar Som no Headset</span>
              </button>
            {/if}
          </div>

          <!-- LADO DIREITO: INFORMAÇÕES E OPÇÕES DE PAGAMENTO -->
          <div class="checkout-details-side">
            <div class="checkout-meta-header">
              <span class="rarity-pill {previewItem.rarity}">{getRarityLabel(previewItem.rarity)}</span>
              <span class="category-indicator">{previewItem.type.toUpperCase()}</span>
            </div>

            <h2 class="checkout-title">{previewItem.title}</h2>
            {#if previewItem.subtitle}
              <span class="checkout-sub">{previewItem.subtitle}</span>
            {/if}

            <p class="checkout-description">{previewItem.description}</p>

            {#if purchaseSuccess}
              <div class="checkout-success-banner">
                <span class="success-check-icon">✓</span>
                <div>
                  <h4 class="success-title">Item Adquirido com Sucesso!</h4>
                  <p class="success-desc">
                    O cosmético foi salvo no seu perfil e vinculado ao seu inventário Loqui.
                  </p>
                </div>
              </div>
            {:else}
              <!-- OPÇÕES DE PAGAMENTO -->
              <div class="payment-options-block">
                <span class="payment-section-title">Escolha a forma de desbloqueio:</span>

                {#if previewItem.priceBrl}
                  <button
                    type="button"
                    class="payment-option-card fiat-option"
                    onclick={() => handleBuyWithMoney(previewItem!)}
                  >
                    <div class="option-icon-wrap">💳</div>
                    <div class="option-content">
                      <div class="option-main-row">
                        <span class="option-name">Comprar com Dinheiro (Pix / Cartão)</span>
                        <span class="option-price">R$ {previewItem.priceBrl.toFixed(2).replace('.', ',')}</span>
                      </div>
                      <span class="option-sub">Desbloqueio instantâneo e vitalício no seu perfil</span>
                    </div>
                  </button>
                {/if}

                {#if previewItem.priceZip}
                  <button
                    type="button"
                    class="payment-option-card zip-option"
                    onclick={() => handleBuyWithZip(previewItem!)}
                  >
                    <div class="option-icon-wrap">
                      <ZipGem size={22} glow={true} />
                    </div>
                    <div class="option-content">
                      <div class="option-main-row">
                        <span class="option-name">Resgatar com Saldo Zip</span>
                        <span class="option-price zip-highlight">
                          {previewItem.priceZip.toLocaleString()} ZIP
                        </span>
                      </div>
                      <span class="option-sub">
                        Seu saldo: {(appState.currentUser.zip ?? 0).toLocaleString()} Zip
                        {#if (appState.currentUser.zip ?? 0) >= previewItem.priceZip}
                          <strong class="sufficient-balance">(Saldo suficiente ✓)</strong>
                        {:else}
                          <strong class="insufficient-balance">(Saldo insuficiente)</strong>
                        {/if}
                      </span>
                    </div>
                  </button>
                {/if}
              </div>
            {/if}

            <div class="checkout-footer-notes">
              <span>🔒 Transação segura Loqui Engine. Todos os cosméticos são compatíveis com o Loqui Desktop & Web.</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  {/if}
</div>

<style>
  /* ==========================================================================
     LOQUI ARMORY & MARKETPLACE - IDENTIDADE VISUAL PROPRIETÁRIA
     Cores Base: Obsidian (#080b10), Void Surface (#0d131a), Neon Emerald (#10b981)
     ========================================================================== */
  .shop-container {
    display: flex;
    flex-direction: column;
    height: 100%;
    width: 100%;
    background-color: #080b10;
    color: #e2e8f0;
    overflow: hidden;
    position: relative;
    font-family: inherit;
  }

  /* CABEÇALHO UNIFICADO */
  .armory-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 18px 28px;
    background: linear-gradient(180deg, #0d131c 0%, #090e15 100%);
    border-bottom: 1px solid rgba(255, 255, 255, 0.07);
    flex-shrink: 0;
    gap: 20px;
  }

  .armory-brand-cluster {
    display: flex;
    align-items: center;
    gap: 16px;
  }

  .brand-logo-wrap {
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    width: 44px;
    height: 44px;
    border-radius: 12px;
    background: rgba(16, 185, 129, 0.08);
    border: 1px solid rgba(16, 185, 129, 0.25);
  }

  .live-dot {
    position: absolute;
    bottom: 2px;
    right: 2px;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #10b981;
    box-shadow: 0 0 8px #10b981;
  }

  .title-with-tag {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .brand-title {
    font-size: 1.35rem;
    font-weight: 800;
    color: #fff;
    letter-spacing: -0.02em;
    margin: 0;
  }

  .season-badge {
    font-size: 0.65rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #06b6d4;
    background: rgba(6, 182, 212, 0.12);
    border: 1px solid rgba(6, 182, 212, 0.3);
    padding: 3px 8px;
    border-radius: 6px;
  }

  .brand-sub {
    font-size: 0.8rem;
    color: #94a3b8;
    margin: 3px 0 0 0;
  }

  .armory-header-right {
    display: flex;
    align-items: center;
    gap: 14px;
  }

  .speed-perk-chip {
    display: flex;
    align-items: center;
    gap: 10px;
    background: linear-gradient(135deg, rgba(16, 185, 129, 0.12) 0%, rgba(6, 182, 212, 0.06) 100%);
    border: 1px solid rgba(16, 185, 129, 0.3);
    padding: 8px 14px;
    border-radius: 10px;
    cursor: pointer;
    transition: all 0.2s ease;
  }

  .speed-perk-chip:hover {
    border-color: #10b981;
    transform: translateY(-1px);
    box-shadow: 0 4px 14px rgba(16, 185, 129, 0.2);
  }

  .perk-icon {
    font-size: 1.1rem;
    color: #10b981;
  }

  .perk-info {
    display: flex;
    flex-direction: column;
  }

  .perk-title {
    font-size: 0.65rem;
    font-weight: 800;
    letter-spacing: 0.06em;
    color: #10b981;
  }

  .perk-val {
    font-size: 0.78rem;
    font-weight: 600;
    color: #f1f5f9;
  }

  .zip-wallet-pill {
    display: flex;
    align-items: center;
    background: #111827;
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 10px;
    padding: 4px 6px 4px 12px;
    gap: 10px;
  }

  .zip-amount-display {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .zip-number {
    font-size: 0.95rem;
    font-weight: 800;
    color: #34d399;
  }

  .zip-currency {
    font-size: 0.7rem;
    font-weight: 700;
    color: #64748b;
  }

  .zip-earn-btn {
    font-size: 0.72rem;
    font-weight: 700;
    color: #10b981;
    background: rgba(16, 185, 129, 0.15);
    border: 1px solid rgba(16, 185, 129, 0.3);
    padding: 5px 10px;
    border-radius: 6px;
    cursor: pointer;
    transition: all 0.2s ease;
  }

  .zip-earn-btn:hover {
    background: #10b981;
    color: #042f22;
  }

  /* BARRA DE NAVEGAÇÃO E ABAS */
  .armory-nav-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 28px;
    background: #0a0f16;
    border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    gap: 16px;
  }

  .category-tabs {
    display: flex;
    align-items: center;
    gap: 8px;
    overflow-x: auto;
  }

  .cat-tab-btn {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 8px 14px;
    border-radius: 8px;
    font-size: 0.82rem;
    font-weight: 600;
    color: #94a3b8;
    background: transparent;
    border: 1px solid transparent;
    cursor: pointer;
    transition: all 0.2s ease;
    white-space: nowrap;
  }

  .cat-tab-btn:hover {
    color: #fff;
    background: rgba(255, 255, 255, 0.04);
  }

  .cat-tab-btn.active {
    color: #10b981;
    background: rgba(16, 185, 129, 0.1);
    border-color: rgba(16, 185, 129, 0.25);
  }

  .cat-tab-btn.zip-special-tab.active {
    color: #34d399;
    border-color: rgba(52, 211, 153, 0.35);
  }

  .tab-count {
    font-size: 0.68rem;
    font-weight: 700;
    background: rgba(255, 255, 255, 0.08);
    color: #cbd5e1;
    padding: 2px 6px;
    border-radius: 10px;
  }

  .cat-tab-btn.active .tab-count {
    background: rgba(16, 185, 129, 0.25);
    color: #6ee7b7;
  }

  .armory-search-container {
    display: flex;
    align-items: center;
    background: #111822;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 8px;
    padding: 6px 12px;
    gap: 8px;
    width: 260px;
    color: #64748b;
    transition: border-color 0.2s;
  }

  .armory-search-container:focus-within {
    border-color: #10b981;
    color: #10b981;
  }

  .armory-search-input {
    background: transparent;
    border: none;
    outline: none;
    color: #f1f5f9;
    font-size: 0.8rem;
    width: 100%;
  }

  .clear-search-btn {
    background: transparent;
    border: none;
    color: #64748b;
    cursor: pointer;
    font-size: 0.8rem;
  }

  /* VIEWPORT PRINCIPAL COM SCROLL */
  .armory-viewport {
    flex: 1;
    overflow-y: auto;
    padding: 20px 24px 50px 24px;
    display: flex;
    flex-direction: column;
    gap: 24px;
  }

  /* HERO STAGE CINEMATOGRÁFICO */
  .season-hero-stage {
    position: relative;
    display: grid;
    grid-template-columns: 1.5fr 1fr;
    align-items: center;
    background: linear-gradient(135deg, #091a18 0%, #081119 50%, #0a0e17 100%);
    border: 1px solid rgba(16, 185, 129, 0.35);
    border-radius: 16px;
    padding: 28px 34px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.1);
  }

  .hero-backdrop-glow {
    position: absolute;
    top: -80px;
    right: 15%;
    width: 320px;
    height: 320px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(16, 185, 129, 0.25) 0%, transparent 70%);
    filter: blur(40px);
    pointer-events: none;
  }

  .hero-grid-pattern {
    position: absolute;
    inset: 0;
    background-image: linear-gradient(rgba(16, 185, 129, 0.03) 1px, transparent 1px),
      linear-gradient(90deg, rgba(16, 185, 129, 0.03) 1px, transparent 1px);
    background-size: 28px 28px;
    pointer-events: none;
  }

  .hero-info-column {
    position: relative;
    z-index: 2;
    display: flex;
    flex-direction: column;
    gap: 10px;
    justify-content: center;
  }

  .hero-meta-row {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .meta-tag-cyan {
    font-size: 0.7rem;
    font-weight: 800;
    letter-spacing: 0.08em;
    color: #06b6d4;
    background: rgba(6, 182, 212, 0.15);
    border: 1px solid rgba(6, 182, 212, 0.35);
    padding: 3px 9px;
    border-radius: 6px;
  }

  .meta-timer {
    font-size: 0.75rem;
    font-weight: 600;
    color: #94a3b8;
  }

  .hero-headline {
    font-size: 1.65rem;
    font-weight: 900;
    line-height: 1.2;
    color: #fff;
    margin: 0;
    letter-spacing: -0.02em;
    background: linear-gradient(135deg, #ffffff 0%, #a7f3d0 100%);
    background-clip: text;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }

  .hero-narrative {
    font-size: 0.82rem;
    color: #94a3b8;
    line-height: 1.5;
    margin: 0;
    max-width: 520px;
  }

  .hero-bundle-specs {
    display: flex;
    flex-wrap: wrap;
    gap: 14px;
    margin-top: 4px;
  }

  .spec-item {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 0.75rem;
    font-weight: 600;
    color: #cbd5e1;
    background: rgba(0, 0, 0, 0.35);
    padding: 4px 10px;
    border-radius: 6px;
    border: 1px solid rgba(255, 255, 255, 0.06);
  }

  .spec-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
  }

  .spec-dot.green { background: #10b981; box-shadow: 0 0 6px #10b981; }
  .spec-dot.cyan { background: #06b6d4; box-shadow: 0 0 6px #06b6d4; }
  .spec-dot.purple { background: #a855f7; box-shadow: 0 0 6px #a855f7; }
  .spec-dot.gold { background: #f59e0b; box-shadow: 0 0 6px #f59e0b; }

  .hero-cta-group {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-top: 10px;
    flex-wrap: wrap;
  }

  .hero-buy-btn {
    display: flex;
    align-items: center;
    gap: 12px;
    background: linear-gradient(135deg, #10b981 0%, #059669 100%);
    color: #042f22;
    border: none;
    border-radius: 10px;
    padding: 10px 18px;
    font-size: 0.88rem;
    font-weight: 800;
    cursor: pointer;
    box-shadow: 0 4px 16px rgba(16, 185, 129, 0.35);
    transition: all 0.2s ease;
  }

  .hero-buy-btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 22px rgba(16, 185, 129, 0.5);
  }

  .hero-price-tag {
    background: rgba(0, 0, 0, 0.2);
    padding: 3px 8px;
    border-radius: 6px;
    font-size: 0.8rem;
  }

  .hero-price-tag small {
    text-decoration: line-through;
    opacity: 0.7;
    margin-left: 4px;
    font-size: 0.7rem;
  }

  .hero-fit-btn {
    display: flex;
    align-items: center;
    gap: 6px;
    background: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.15);
    color: #f1f5f9;
    border-radius: 10px;
    padding: 10px 16px;
    font-size: 0.85rem;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.2s ease;
  }

  .hero-fit-btn:hover {
    background: rgba(255, 255, 255, 0.14);
    border-color: #10b981;
    color: #10b981;
  }

  .hero-audio-sample-btn {
    background: transparent;
    border: 1px solid rgba(6, 182, 212, 0.4);
    color: #38bdf8;
    border-radius: 10px;
    padding: 10px 14px;
    font-size: 0.8rem;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.2s;
  }

  .hero-audio-sample-btn:hover,
  .hero-audio-sample-btn.playing {
    background: rgba(6, 182, 212, 0.15);
    border-color: #06b6d4;
  }

  /* VISUAL DO HERO COM AVATAR */
  .hero-visual-stage {
    position: relative;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    z-index: 2;
  }

  .hologram-avatar-wrap {
    position: relative;
    width: 140px;
    height: 140px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .hologram-avatar-img {
    width: 115px;
    height: 115px;
    border-radius: 50%;
    object-fit: cover;
    z-index: 2;
    border: 3px solid #10b981;
    box-shadow: 0 0 35px rgba(16, 185, 129, 0.5);
  }

  .reactive-aura-ring {
    position: absolute;
    inset: -6px;
    border-radius: 50%;
    border: 2px dashed #10b981;
    animation: rotateAura 18s linear infinite;
  }

  @keyframes rotateAura {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
  }

  .floating-badge-preview {
    margin-top: 18px;
    display: flex;
    align-items: center;
    gap: 8px;
    background: rgba(13, 19, 28, 0.85);
    border: 1px solid rgba(16, 185, 129, 0.4);
    padding: 6px 14px;
    border-radius: 20px;
    font-size: 0.72rem;
    font-weight: 800;
    color: #10b981;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.4);
  }

  /* DOCK DO PROVADOR AO VIVO */
  .fitting-room-dock {
    display: flex;
    flex-direction: column;
    background: linear-gradient(135deg, #0e1520 0%, #0a0f16 100%);
    border: 1px solid rgba(16, 185, 129, 0.4);
    border-radius: 14px;
    padding: 16px 20px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
    gap: 12px;
  }

  .dock-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .dock-title-row {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .dock-live-pulse {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #10b981;
    box-shadow: 0 0 10px #10b981;
    animation: pulseLive 1.5s infinite;
  }

  @keyframes pulseLive {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.4; transform: scale(0.85); }
  }

  .dock-title {
    font-size: 0.72rem;
    font-weight: 800;
    letter-spacing: 0.08em;
    color: #10b981;
  }

  .dock-clear-btn {
    background: transparent;
    border: none;
    color: #94a3b8;
    font-size: 0.75rem;
    cursor: pointer;
  }

  .dock-clear-btn:hover {
    color: #ef4444;
  }

  .dock-body {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    flex-wrap: wrap;
  }

  .dock-avatar-preview {
    position: relative;
    width: 54px;
    height: 54px;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .dock-frame-container {
    width: 50px;
    height: 50px;
    border-radius: 50%;
    border: 2px solid #10b981;
    padding: 2px;
    box-shadow: 0 0 14px rgba(16, 185, 129, 0.4);
  }

  .dock-avatar {
    width: 100%;
    height: 100%;
    border-radius: 50%;
    object-fit: cover;
  }

  .dock-info {
    display: flex;
    flex-direction: column;
    gap: 4px;
    flex: 1;
  }

  .dock-user-label {
    font-size: 0.9rem;
    font-weight: 700;
    color: #fff;
  }

  .dock-equipped-tags {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
  }

  .dock-tag {
    font-size: 0.7rem;
    font-weight: 600;
    background: rgba(0, 0, 0, 0.4);
    border: 1px solid;
    padding: 2px 8px;
    border-radius: 6px;
  }

  .dock-buy-primary {
    background: #10b981;
    color: #042f22;
    font-weight: 800;
    font-size: 0.8rem;
    border: none;
    border-radius: 8px;
    padding: 8px 16px;
    cursor: pointer;
    transition: all 0.2s;
  }

  .dock-buy-primary:hover {
    background: #34d399;
  }

  /* SEÇÕES DO CATÁLOGO */
  .catalog-section {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .section-heading {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
    padding-bottom: 10px;
  }

  .section-title {
    font-size: 1.15rem;
    font-weight: 800;
    color: #f8fafc;
    margin: 0;
  }

  .section-desc {
    font-size: 0.78rem;
    color: #94a3b8;
    margin: 3px 0 0 0;
  }

  .section-counter {
    font-size: 0.75rem;
    font-weight: 700;
    color: #64748b;
  }

  /* GRIDS DE CARDS */
  .bundles-cards-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(310px, 1fr));
    gap: 20px;
  }

  .standard-cards-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
    gap: 18px;
  }

  /* CARD ARMORY PADRONIZADO */
  .armory-card {
    position: relative;
    background: #0d131c;
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 14px;
    padding: 18px;
    display: flex;
    flex-direction: column;
    gap: 12px;
    cursor: pointer;
    transition: all 0.25s cubic-bezier(0.16, 1, 0.3, 1);
    outline: none;
    overflow: hidden;
  }

  .armory-card:hover {
    border-color: var(--card-accent, #10b981);
    transform: translateY(-3px);
    box-shadow: 0 10px 24px rgba(0, 0, 0, 0.4), 0 0 16px rgba(16, 185, 129, 0.15);
  }

  .card-glow-bg {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 80px;
    background: radial-gradient(ellipse at top, var(--card-accent, #10b981) 0%, transparent 70%);
    opacity: 0.12;
    pointer-events: none;
  }

  .card-header-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    z-index: 2;
  }

  /* RARIDADES */
  .rarity-pill {
    font-size: 0.65rem;
    font-weight: 800;
    letter-spacing: 0.06em;
    padding: 3px 8px;
    border-radius: 5px;
  }

  .rarity-pill.mythic {
    background: linear-gradient(135deg, rgba(168, 85, 247, 0.2) 0%, rgba(236, 72, 153, 0.2) 100%);
    border: 1px solid #a855f7;
    color: #e9d5ff;
  }

  .rarity-pill.legendary {
    background: rgba(245, 158, 11, 0.18);
    border: 1px solid #f59e0b;
    color: #fde68a;
  }

  .rarity-pill.speed-exclusive {
    background: rgba(16, 185, 129, 0.18);
    border: 1px solid #10b981;
    color: #6ee7b7;
  }

  .rarity-pill.studio-pro {
    background: rgba(6, 182, 212, 0.18);
    border: 1px solid #06b6d4;
    color: #a5f3fc;
  }

  .rarity-pill.rare {
    background: rgba(59, 130, 246, 0.15);
    border: 1px solid #3b82f6;
    color: #bfdbfe;
  }

  .discount-badge {
    font-size: 0.68rem;
    font-weight: 800;
    background: #ef4444;
    color: #fff;
    padding: 2px 6px;
    border-radius: 4px;
  }

  .speed-perk-badge {
    font-size: 0.65rem;
    font-weight: 800;
    color: #10b981;
    background: rgba(16, 185, 129, 0.12);
    border: 1px solid rgba(16, 185, 129, 0.3);
    padding: 2px 6px;
    border-radius: 4px;
  }

  .sound-tag {
    font-size: 0.65rem;
    font-weight: 700;
    color: #06b6d4;
    background: rgba(6, 182, 212, 0.12);
    padding: 2px 6px;
    border-radius: 4px;
  }

  .zip-free-badge {
    font-size: 0.65rem;
    font-weight: 800;
    color: #34d399;
    background: rgba(52, 211, 153, 0.15);
    border: 1px solid rgba(52, 211, 153, 0.3);
    padding: 2px 6px;
    border-radius: 4px;
  }

  .card-visual-center {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 14px 0 10px 0;
    gap: 8px;
    z-index: 2;
  }

  .bundle-count-pill {
    font-size: 0.65rem;
    font-weight: 800;
    color: #94a3b8;
    background: rgba(0, 0, 0, 0.4);
    border: 1px solid rgba(255, 255, 255, 0.08);
    padding: 2px 8px;
    border-radius: 12px;
  }

  .card-info-block {
    display: flex;
    flex-direction: column;
    gap: 3px;
    z-index: 2;
  }

  .card-item-title {
    font-size: 0.95rem;
    font-weight: 800;
    color: #fff;
    margin: 0;
    letter-spacing: -0.01em;
  }

  .card-item-subtitle {
    font-size: 0.72rem;
    font-weight: 600;
    color: var(--card-accent, #10b981);
  }

  .card-item-desc {
    font-size: 0.76rem;
    color: #94a3b8;
    line-height: 1.45;
    margin: 4px 0 0 0;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }

  .card-sound-preview-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    background: rgba(6, 182, 212, 0.08);
    border: 1px solid rgba(6, 182, 212, 0.25);
    color: #38bdf8;
    border-radius: 8px;
    padding: 6px 10px;
    font-size: 0.74rem;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.2s;
    z-index: 2;
  }

  .card-sound-preview-btn:hover,
  .card-sound-preview-btn.playing {
    background: rgba(6, 182, 212, 0.18);
    border-color: #06b6d4;
  }

  .card-footer-pricing {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-top: auto;
    padding-top: 10px;
    border-top: 1px solid rgba(255, 255, 255, 0.05);
    gap: 8px;
    z-index: 2;
  }

  .pricing-columns {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .price-val {
    font-size: 0.95rem;
    font-weight: 800;
    color: #fff;
  }

  .zip-price-row {
    display: flex;
    align-items: center;
    gap: 4px;
  }

  .zip-val {
    font-size: 0.72rem;
    font-weight: 700;
    color: #34d399;
  }

  .zip-val.bold {
    font-size: 0.95rem;
    font-weight: 800;
  }

  .card-btn-duo {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .card-try-btn {
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.1);
    color: #cbd5e1;
    font-size: 0.72rem;
    font-weight: 700;
    padding: 5px 9px;
    border-radius: 6px;
    cursor: pointer;
    transition: all 0.2s;
  }

  .card-try-btn:hover {
    background: rgba(255, 255, 255, 0.12);
    color: #10b981;
    border-color: #10b981;
  }

  .card-get-btn {
    background: #10b981;
    color: #042f22;
    border: none;
    font-size: 0.74rem;
    font-weight: 800;
    padding: 6px 12px;
    border-radius: 6px;
    cursor: pointer;
    transition: all 0.2s;
  }

  .card-get-btn:hover {
    background: #34d399;
  }

  .card-get-btn.wide {
    width: 100%;
    text-align: center;
    padding: 8px;
  }

  .card-get-btn.zip-glow {
    background: linear-gradient(135deg, #10b981 0%, #047857 100%);
    color: #fff;
    box-shadow: 0 4px 12px rgba(16, 185, 129, 0.25);
  }

  /* COFRE ZIP HERO */
  .zip-vault-hero {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: linear-gradient(135deg, #092019 0%, #0a141b 100%);
    border: 1px solid rgba(52, 211, 153, 0.35);
    border-radius: 14px;
    padding: 24px 28px;
    gap: 20px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3);
  }

  .vault-title-row {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .vault-title {
    font-size: 1.35rem;
    font-weight: 900;
    color: #34d399;
    margin: 0;
  }

  .vault-desc {
    font-size: 0.82rem;
    color: #94a3b8;
    margin: 6px 0 0 0;
    max-width: 520px;
    line-height: 1.5;
  }

  .vault-balance-box {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    gap: 6px;
  }

  .vault-balance-label {
    font-size: 0.65rem;
    font-weight: 800;
    color: #6ee7b7;
    letter-spacing: 0.06em;
  }

  .vault-balance-num {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 1.8rem;
    font-weight: 900;
    color: #fff;
  }

  .vault-earn-more-btn {
    font-size: 0.74rem;
    font-weight: 700;
    background: rgba(16, 185, 129, 0.2);
    border: 1px solid rgba(16, 185, 129, 0.4);
    color: #6ee7b7;
    padding: 6px 12px;
    border-radius: 6px;
    cursor: pointer;
    transition: all 0.2s;
  }

  .vault-earn-more-btn:hover {
    background: #10b981;
    color: #042f22;
  }

  /* MODAL DE CHECKOUT & PROVADOR */
  .checkout-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.82);
    backdrop-filter: blur(8px);
    z-index: 1000;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px;
  }

  .checkout-modal {
    position: relative;
    background: #0d131c;
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 18px;
    width: 100%;
    max-width: 860px;
    overflow: hidden;
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.6), 0 0 30px rgba(16, 185, 129, 0.15);
    outline: none;
  }

  .checkout-close-btn {
    position: absolute;
    top: 16px;
    right: 18px;
    width: 32px;
    height: 32px;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.08);
    border: none;
    color: #cbd5e1;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 10;
    transition: all 0.2s;
  }

  .checkout-close-btn:hover {
    background: rgba(255, 255, 255, 0.2);
    color: #fff;
  }

  .checkout-layout {
    display: grid;
    grid-template-columns: 320px 1fr;
  }

  .checkout-stage-side {
    background: linear-gradient(180deg, #09121c 0%, #060b11 100%);
    border-right: 1px solid rgba(255, 255, 255, 0.08);
    padding: 32px 24px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 16px;
    position: relative;
  }

  .stage-tag-badge {
    font-size: 0.65rem;
    font-weight: 800;
    letter-spacing: 0.08em;
    color: #10b981;
    background: rgba(16, 185, 129, 0.12);
    border: 1px solid rgba(16, 185, 129, 0.3);
    padding: 3px 8px;
    border-radius: 6px;
  }

  .stage-avatar-display {
    position: relative;
    width: 130px;
    height: 130px;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .stage-glow-ambient {
    position: absolute;
    inset: -10px;
    border-radius: 50%;
    background: radial-gradient(circle, var(--stage-accent, #10b981) 0%, transparent 70%);
    opacity: 0.3;
    filter: blur(12px);
  }

  .stage-avatar-box {
    position: relative;
    width: 110px;
    height: 110px;
    border-radius: 50%;
    padding: 3px;
  }

  .stage-avatar-img {
    width: 100%;
    height: 100%;
    border-radius: 50%;
    object-fit: cover;
  }

  .stage-frame-overlay {
    position: absolute;
    inset: 0;
    border-radius: 50%;
    border: 3px solid;
    box-shadow: 0 0 20px var(--stage-accent, #10b981);
  }

  .stage-preview-caption {
    font-size: 0.74rem;
    color: #94a3b8;
    text-align: center;
    max-width: 220px;
  }

  .stage-audio-test-btn {
    background: rgba(6, 182, 212, 0.12);
    border: 1px solid rgba(6, 182, 212, 0.35);
    color: #38bdf8;
    padding: 8px 14px;
    border-radius: 8px;
    font-size: 0.75rem;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.2s;
  }

  .stage-audio-test-btn:hover,
  .stage-audio-test-btn.playing {
    background: #06b6d4;
    color: #042f22;
  }

  .checkout-details-side {
    padding: 32px 30px;
    display: flex;
    flex-direction: column;
    gap: 14px;
    overflow-y: auto;
  }

  .checkout-meta-header {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .category-indicator {
    font-size: 0.68rem;
    font-weight: 800;
    color: #64748b;
    letter-spacing: 0.06em;
  }

  .checkout-title {
    font-size: 1.45rem;
    font-weight: 900;
    color: #fff;
    margin: 0;
    letter-spacing: -0.01em;
  }

  .checkout-sub {
    font-size: 0.8rem;
    font-weight: 600;
    color: #10b981;
  }

  .checkout-description {
    font-size: 0.84rem;
    color: #94a3b8;
    line-height: 1.5;
    margin: 0;
  }

  .payment-options-block {
    display: flex;
    flex-direction: column;
    gap: 10px;
    margin-top: 6px;
  }

  .payment-section-title {
    font-size: 0.72rem;
    font-weight: 800;
    color: #cbd5e1;
    letter-spacing: 0.05em;
    text-transform: uppercase;
  }

  .payment-option-card {
    display: flex;
    align-items: center;
    gap: 14px;
    background: #111822;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 12px;
    padding: 14px 16px;
    cursor: pointer;
    transition: all 0.2s ease;
    text-align: left;
    color: inherit;
  }

  .payment-option-card:hover {
    border-color: #10b981;
    background: #141e2b;
    transform: translateY(-1px);
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.3);
  }

  .option-icon-wrap {
    font-size: 1.4rem;
    display: flex;
    align-items: center;
    justify-content: center;
    width: 38px;
    height: 38px;
    border-radius: 8px;
    background: rgba(255, 255, 255, 0.05);
    flex-shrink: 0;
  }

  .option-content {
    display: flex;
    flex-direction: column;
    gap: 2px;
    flex: 1;
  }

  .option-main-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .option-name {
    font-size: 0.86rem;
    font-weight: 700;
    color: #fff;
  }

  .option-price {
    font-size: 0.95rem;
    font-weight: 800;
    color: #34d399;
  }

  .option-price.zip-highlight {
    color: #10b981;
  }

  .option-sub {
    font-size: 0.72rem;
    color: #94a3b8;
  }

  .sufficient-balance {
    color: #34d399;
    margin-left: 4px;
  }

  .insufficient-balance {
    color: #f87171;
    margin-left: 4px;
  }

  .checkout-success-banner {
    display: flex;
    align-items: center;
    gap: 12px;
    background: rgba(16, 185, 129, 0.15);
    border: 1px solid #10b981;
    border-radius: 10px;
    padding: 14px;
  }

  .success-check-icon {
    font-size: 1.4rem;
    color: #10b981;
    font-weight: 900;
  }

  .success-title {
    font-size: 0.9rem;
    font-weight: 800;
    color: #6ee7b7;
    margin: 0;
  }

  .success-desc {
    font-size: 0.76rem;
    color: #cbd5e1;
    margin: 2px 0 0 0;
  }

  .checkout-footer-notes {
    font-size: 0.68rem;
    color: #64748b;
    margin-top: auto;
    padding-top: 12px;
    border-top: 1px solid rgba(255, 255, 255, 0.05);
  }

  /* RESPONSIVIDADE */
  @media (max-width: 900px) {
    .season-hero-stage {
      grid-template-columns: 1fr;
      padding: 24px;
    }
    .hero-visual-stage {
      display: none;
    }
    .checkout-layout {
      grid-template-columns: 1fr;
    }
    .checkout-stage-side {
      display: none;
    }
  }
</style>
