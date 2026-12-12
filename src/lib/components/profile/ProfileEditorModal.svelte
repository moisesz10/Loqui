<script lang="ts">
  import { untrack } from 'svelte';
  import { appState } from '../../services/app-state.svelte';
  import { apiClient } from '../../services/api-client';
  import type { UserStatus } from '../../domain/models/user';

  let editDisplayName = $state(appState.currentUser.displayName || '');
  let editCustomStatus = $state(appState.currentUser.customStatus || '');
  let editBio = $state(appState.currentUser.bio || '');
  let editBannerColor = $state(appState.currentUser.bannerColor || '#150d38');
  let editAvatarUrl = $state(appState.currentUser.avatarUrl || '/loqui-logo.svg');
  let localPreviewUrl = $state<string | null>(null);
  let editStatus = $state<UserStatus>(appState.currentUser.status || 'online');
  let fileInputEl = $state<HTMLInputElement | null>(null);
  let isUploadingAvatar = $state(false);
  let uploadError = $state('');
  let wasModalOpen = false;

  const presetColors = [
    '#150d38',
    '#24125f',
    '#3b1d8f',
    '#1e1b4b',
    '#111827',
    '#1f1235',
  ];

  const statusOptions: Array<{ id: UserStatus; label: string; dotClass: string }> = [
    { id: 'online', label: 'Online', dotClass: 'online' },
    { id: 'idle', label: 'Ausente', dotClass: 'idle' },
    { id: 'dnd', label: 'Ocupado', dotClass: 'dnd' },
    { id: 'offline', label: 'Invisível', dotClass: 'offline' },
  ];

  $effect(() => {
    const isOpen = appState.isProfileEditorOpen;
    if (isOpen && !wasModalOpen) {
      untrack(() => {
        editDisplayName = appState.currentUser.displayName || '';
        editCustomStatus = appState.currentUser.customStatus || '';
        editBio = appState.currentUser.bio || '';
        editBannerColor = appState.currentUser.bannerColor || '#150d38';
        editAvatarUrl = appState.currentUser.avatarUrl || '/loqui-logo.svg';
        if (localPreviewUrl) {
          URL.revokeObjectURL(localPreviewUrl);
          localPreviewUrl = null;
        }
        uploadError = '';
        editStatus = appState.currentUser.status || 'online';
      });
    }
    wasModalOpen = isOpen;
  });

  function triggerPhotoPicker() {
    fileInputEl?.click();
  }

  /** Converte qualquer imagem suportada pelo navegador (WhatsApp, JPEG, PNG, WEBP, AVIF, etc.) para avatar.jpg <= 512x512 sem EXIF. */
  async function normalizeAvatarImage(file: File): Promise<File> {
    if (typeof document === 'undefined') return file;
    const objectUrl = URL.createObjectURL(file);
    try {
      const img = await new Promise<HTMLImageElement>((resolve, reject) => {
        const el = new Image();
        el.onload = () => resolve(el);
        el.onerror = () => reject(new Error('Formato de imagem não suportado pelo navegador.'));
        el.src = objectUrl;
      });
      const maxDim = 512;
      const scale = Math.min(1, maxDim / Math.max(img.naturalWidth || 1, img.naturalHeight || 1));
      const width = Math.max(1, Math.round((img.naturalWidth || maxDim) * scale));
      const height = Math.max(1, Math.round((img.naturalHeight || maxDim) * scale));

      const canvas = document.createElement('canvas');
      canvas.width = width;
      canvas.height = height;
      const ctx = canvas.getContext('2d');
      if (!ctx) return file;
      ctx.drawImage(img, 0, 0, width, height);

      const blob = await new Promise<Blob | null>((resolve) => canvas.toBlob(resolve, 'image/jpeg', 0.9));
      if (!blob) return file;
      return new File([blob], 'avatar.jpg', { type: 'image/jpeg' });
    } finally {
      URL.revokeObjectURL(objectUrl);
    }
  }

  async function handleAvatarFileChange(e: Event) {
    const input = e.target as HTMLInputElement;
    const file = input.files?.[0];
    if (!file) return;

    isUploadingAvatar = true;
    uploadError = '';
    try {
      const normalized = await normalizeAvatarImage(file);
      if (localPreviewUrl) URL.revokeObjectURL(localPreviewUrl);
      localPreviewUrl = URL.createObjectURL(normalized);
      const uploadedUrl = await apiClient.uploadImage(normalized);
      editAvatarUrl = uploadedUrl;
    } catch (err) {
      uploadError = err instanceof Error ? err.message : 'Falha ao enviar imagem. Use PNG, JPG, WEBP ou GIF até 5MB.';
    } finally {
      isUploadingAvatar = false;
      if (fileInputEl) fileInputEl.value = '';
    }
  }

  function handleRemovePhoto() {
    editAvatarUrl = '/loqui-logo.svg';
    if (localPreviewUrl) {
      URL.revokeObjectURL(localPreviewUrl);
      localPreviewUrl = null;
    }
    if (fileInputEl) {
      fileInputEl.value = '';
    }
  }

  async function handleSave(e: Event) {
    e.preventDefault();
    if (isUploadingAvatar) return;
    uploadError = '';
    const updates = {
      displayName: editDisplayName.trim() || appState.currentUser.displayName,
      customStatus: editCustomStatus.trim(),
      bio: editBio.trim(),
      bannerColor: editBannerColor,
      avatarUrl: editAvatarUrl,
    };
    try {
      if (apiClient.getToken()) {
        await apiClient.updateProfile({ ...updates, status: editStatus });
      }
      appState.updateProfile(updates);
      appState.setUserStatus(editStatus);
      appState.closeProfileEditor();
    } catch (err) {
      uploadError = err instanceof Error ? err.message : 'Não foi possível salvar seu perfil no servidor.';
    }
  }
</script>

<svelte:window onkeydown={(e) => e.key === 'Escape' && appState.closeProfileEditor()} />

{#if appState.isProfileEditorOpen}
  <div class="profile-modal-backdrop" onclick={() => appState.closeProfileEditor()} role="presentation">
    <!-- svelte-ignore a11y_click_events_have_key_events -->
    <div
      class="profile-studio-shell border_component"
      onclick={(e) => e.stopPropagation()}
      role="dialog"
      tabindex="-1"
      aria-modal="true"
      aria-label="Editar Perfil"
    >
      <!-- COLUNA ESQUERDA: PREVIEW LIMPO DO PERFIL -->
      <aside class="profile-preview-pane">
        <span class="preview-eyebrow">PRÉ-VISUALIZAÇÃO</span>

        <div class="preview-card border_component">
          <div class="preview-banner" style="background: {editBannerColor};"></div>

          <div class="preview-body">
            <button
              type="button"
              class="preview-avatar-wrap"
              onclick={triggerPhotoPicker}
              title="Clique para trocar a foto de perfil"
            >
              <img
                src={localPreviewUrl || editAvatarUrl}
                alt={editDisplayName || appState.currentUser.username}
                class="preview-avatar-img"
              />
              <div class="avatar-hover-overlay">
                <span>Foto</span>
              </div>
              <span class="preview-status-dot {editStatus}"></span>
            </button>

            <div class="preview-identity">
              <h3 class="preview-display-name">
                {editDisplayName.trim() || appState.currentUser.displayName}
              </h3>
              <span class="preview-username">@{appState.currentUser.username}</span>
            </div>

            {#if editCustomStatus.trim()}
              <div class="preview-status-pill">
                <span>{editCustomStatus.trim()}</span>
              </div>
            {/if}

            {#if editBio.trim()}
              <div class="preview-bio-box">
                <span class="preview-bio-label">SOBRE MIM</span>
                <p class="preview-bio-text">{editBio.trim()}</p>
              </div>
            {/if}
          </div>
        </div>
      </aside>

      <!-- COLUNA DIREITA: FORMULÁRIO LIMPO (PADRÃO TELA DE LOGIN) -->
      <main class="profile-form-pane">
          <div class="form-pane-header">
            <div>
              <h2 class="pane-title">Editar Perfil</h2>
              <p class="pane-subtitle">
                Personalize sua foto, nome e disponibilidade nas conversas.
              </p>
              {#if isUploadingAvatar}
                <p style="margin:6px 0 0;font-size:0.8rem;color:#ac91ff;">Enviando foto para o servidor...</p>
              {:else if uploadError}
                <p role="alert" style="margin:6px 0 0;font-size:0.8rem;color:#fecaca;">{uploadError}</p>
              {/if}
            </div>
          <button
            type="button"
            class="close-btn"
            onclick={() => appState.closeProfileEditor()}
            aria-label="Fechar"
          >
            ✕
          </button>
        </div>

        <form class="clean-profile-form" onsubmit={handleSave} autocomplete="off">
          <!-- Upload de Foto de Perfil -->
          <div class="field-group">
            <span class="field-label">FOTO DE PERFIL</span>
            <div class="photo-upload-bar">
              <img src={localPreviewUrl || editAvatarUrl} alt="Foto atual" class="photo-mini-thumb" />
              <input
                bind:this={fileInputEl}
                type="file"
                accept="image/*"
                class="hidden-file-input"
                onchange={handleAvatarFileChange}
              />
              <button type="button" class="btn-upload-photo" onclick={triggerPhotoPicker}>
                Escolher Foto
              </button>
              {#if editAvatarUrl !== '/loqui-logo.svg'}
                <button type="button" class="btn-remove-photo" onclick={handleRemovePhoto}>
                  Remover
                </button>
              {/if}
            </div>
          </div>

          <div class="form-grid-row">
            <div class="field-group">
              <label class="field-label" for="prof-display-name">NOME DE EXIBIÇÃO</label>
              <div class="input-box">
                <input
                  id="prof-display-name"
                  type="text"
                  class="clean-input"
                  bind:value={editDisplayName}
                  maxlength="32"
                />
              </div>
            </div>

            <div class="field-group">
              <label class="field-label" for="prof-custom-status">STATUS</label>
              <div class="input-box">
                <input
                  id="prof-custom-status"
                  type="text"
                  class="clean-input"
                  bind:value={editCustomStatus}
                  maxlength="60"
                />
              </div>
            </div>
          </div>

          <!-- Presença -->
          <div class="field-group">
            <span class="field-label">DISPONIBILIDADE</span>
            <div class="status-pills-grid">
              {#each statusOptions as opt (opt.id)}
                <button
                  type="button"
                  class="status-choice-btn"
                  class:active={editStatus === opt.id}
                  onclick={() => (editStatus = opt.id)}
                >
                  <span class="choice-dot {opt.dotClass}"></span>
                  <span>{opt.label}</span>
                </button>
              {/each}
            </div>
          </div>

          <!-- Cor do Banner -->
          <div class="field-group">
            <span class="field-label">COR DO CARTÃO</span>
            <div class="swatches-bar">
              {#each presetColors as color (color)}
                <button
                  type="button"
                  class="swatch-dot"
                  style="background: {color};"
                  class:active={editBannerColor.toLowerCase() === color.toLowerCase()}
                  onclick={() => (editBannerColor = color)}
                  aria-label="Selecionar cor {color}"
                ></button>
              {/each}
              <input
                type="color"
                class="custom-color-input"
                bind:value={editBannerColor}
                title="Escolher outra cor"
              />
            </div>
          </div>

          <!-- Sobre Mim -->
          <div class="field-group">
            <label class="field-label" for="prof-bio">SOBRE MIM</label>
            <div class="input-box textarea-box">
              <textarea
                id="prof-bio"
                class="clean-textarea"
                rows="2"
                maxlength="190"
                bind:value={editBio}
              ></textarea>
            </div>
          </div>

          <div class="form-footer-actions">
            <button
              type="button"
              class="btn-ghost"
              onclick={() => appState.closeProfileEditor()}
            >
              Cancelar
            </button>
            <button type="submit" class="btn-primary-orchid">
              Salvar Alterações
            </button>
          </div>
        </form>
      </main>
    </div>
  </div>
{/if}

<style>
  .profile-modal-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(5, 0, 18, 0.78);
    backdrop-filter: blur(10px);
    z-index: 1500;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 24px;
  }

  .border_component {
    position: relative;
  }

  .border_component::before {
    content: '';
    position: absolute;
    inset: 0;
    border-radius: inherit;
    padding: 1px;
    background: linear-gradient(
      180deg,
      rgba(172, 145, 255, 0.32) 0%,
      rgba(172, 145, 255, 0.08) 100%
    );
    -webkit-mask:
      linear-gradient(#fff 0 0) content-box,
      linear-gradient(#fff 0 0);
    mask:
      linear-gradient(#fff 0 0) content-box,
      linear-gradient(#fff 0 0);
    -webkit-mask-composite: xor;
    mask-composite: exclude;
    pointer-events: none;
  }

  .profile-studio-shell {
    width: 100%;
    max-width: 840px;
    display: grid;
    grid-template-columns: 300px 1fr;
    background: rgba(13, 10, 33, 0.96);
    border-radius: 20px;
    box-shadow:
      0 32px 80px rgba(0, 0, 0, 0.78),
      0 0 60px rgba(94, 48, 255, 0.14);
    overflow: hidden;
  }

  /* COLUNA ESQUERDA: PREVIEW */
  .profile-preview-pane {
    padding: 32px 26px;
    background: linear-gradient(
      165deg,
      rgba(94, 48, 255, 0.14) 0%,
      rgba(8, 0, 35, 0.85) 100%
    );
    border-right: 1px solid rgba(172, 145, 255, 0.14);
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .preview-eyebrow {
    font-family: 'Inconsolata', monospace;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: #babcd8;
  }

  .preview-card {
    background: #080023;
    border-radius: 16px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    box-shadow: 0 14px 34px rgba(0, 0, 0, 0.45);
  }

  .preview-banner {
    height: 76px;
    width: 100%;
    transition: background 0.2s ease;
  }

  .preview-body {
    padding: 0 18px 20px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .preview-avatar-wrap {
    position: relative;
    width: 72px;
    height: 72px;
    margin-top: -36px;
    border-radius: 50%;
    background: #080023;
    padding: 4px;
    border: none;
    cursor: pointer;
    overflow: visible;
  }

  .preview-avatar-img {
    width: 100%;
    height: 100%;
    border-radius: 50%;
    object-fit: cover;
    display: block;
  }

  .avatar-hover-overlay {
    position: absolute;
    inset: 4px;
    border-radius: 50%;
    background: rgba(8, 0, 35, 0.72);
    color: #ededed;
    font-size: 0.72rem;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
    opacity: 0;
    transition: opacity 0.15s ease;
  }

  .preview-avatar-wrap:hover .avatar-hover-overlay {
    opacity: 1;
  }

  .preview-status-dot {
    position: absolute;
    bottom: 3px;
    right: 3px;
    width: 15px;
    height: 15px;
    border-radius: 50%;
    border: 3px solid #080023;
  }

  .preview-status-dot.online,
  .choice-dot.online {
    background: #ddff6f;
  }

  .preview-status-dot.idle,
  .choice-dot.idle {
    background: #f59e0b;
  }

  .preview-status-dot.dnd,
  .choice-dot.dnd {
    background: #ef4444;
  }

  .preview-status-dot.offline,
  .choice-dot.offline {
    background: #71717a;
  }

  .preview-identity {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .preview-display-name {
    font-size: 1.15rem;
    font-weight: 700;
    color: #ededed;
    margin: 0;
    letter-spacing: -0.02em;
  }

  .preview-username {
    font-family: 'Inconsolata', monospace;
    font-size: 0.82rem;
    color: #9999a7;
  }

  .preview-status-pill {
    background: rgba(172, 145, 255, 0.08);
    border: 1px solid rgba(172, 145, 255, 0.18);
    border-radius: 8px;
    padding: 7px 10px;
    font-size: 0.78rem;
    color: #babcd8;
    line-height: 1.35;
  }

  .preview-bio-box {
    border-top: 1px solid rgba(172, 145, 255, 0.12);
    padding-top: 12px;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .preview-bio-label {
    font-family: 'Inconsolata', monospace;
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: #9999a7;
  }

  .preview-bio-text {
    font-size: 0.8rem;
    color: #ededed;
    line-height: 1.45;
    margin: 0;
    word-break: break-word;
  }

  /* COLUNA DIREITA: FORMULÁRIO */
  .profile-form-pane {
    padding: 30px 36px;
    background: #0d0a21;
    display: flex;
    flex-direction: column;
    gap: 20px;
  }

  .form-pane-header {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 16px;
  }

  .pane-title {
    font-size: 1.45rem;
    font-weight: 600;
    color: #ededed;
    letter-spacing: -0.025em;
    margin: 0 0 4px;
  }

  .pane-subtitle {
    font-size: 0.86rem;
    color: #9999a7;
    margin: 0;
  }

  .close-btn {
    width: 32px;
    height: 32px;
    border-radius: 8px;
    border: 1px solid rgba(172, 145, 255, 0.18);
    background: rgba(237, 237, 237, 0.04);
    color: #babcd8;
    font-size: 0.9rem;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.15s ease;
  }

  .close-btn:hover {
    background: rgba(172, 145, 255, 0.14);
    color: #ededed;
  }

  .clean-profile-form {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  /* Upload de Foto */
  .photo-upload-bar {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .photo-mini-thumb {
    width: 44px;
    height: 44px;
    border-radius: 50%;
    object-fit: cover;
    border: 1.5px solid rgba(172, 145, 255, 0.35);
    background: #080023;
  }

  .hidden-file-input {
    display: none;
  }

  .btn-upload-photo {
    height: 38px;
    padding: 0 16px;
    border-radius: 999px;
    background: rgba(142, 111, 255, 0.14);
    border: 1px solid rgba(172, 145, 255, 0.35);
    color: #ededed;
    font-size: 0.82rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .btn-upload-photo:hover {
    background: rgba(142, 111, 255, 0.25);
    border-color: #ac91ff;
  }

  .btn-remove-photo {
    height: 38px;
    padding: 0 14px;
    border-radius: 999px;
    background: transparent;
    border: 1px solid rgba(239, 68, 68, 0.3);
    color: #f87171;
    font-size: 0.8rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .btn-remove-photo:hover {
    background: rgba(239, 68, 68, 0.14);
  }

  .form-grid-row {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 14px;
  }

  .field-group {
    display: flex;
    flex-direction: column;
    gap: 7px;
  }

  .field-label {
    font-family: 'Inconsolata', monospace;
    font-size: 0.74rem;
    font-weight: 700;
    color: #babcd8;
    letter-spacing: 0.06em;
  }

  .input-box {
    display: flex;
    align-items: center;
    background: rgba(237, 237, 237, 0.06);
    border: 1px solid rgba(172, 145, 255, 0.18);
    border-radius: 10px;
    padding: 0 14px;
    height: 44px;
    transition: all 0.16s ease;
  }

  .input-box:focus-within {
    border-color: #ac91ff;
    background: rgba(172, 145, 255, 0.08);
    box-shadow: 0 0 0 3px rgba(142, 111, 255, 0.18);
  }

  .clean-input {
    width: 100%;
    background: transparent;
    border: none;
    outline: none;
    color: #ededed;
    font-size: 0.9rem;
    font-family: inherit;
  }

  .textarea-box {
    height: auto;
    padding: 10px 14px;
  }

  .clean-textarea {
    width: 100%;
    background: transparent;
    border: none;
    outline: none;
    color: #ededed;
    font-size: 0.88rem;
    font-family: inherit;
    line-height: 1.45;
    resize: none;
  }

  /* Disponibilidade */
  .status-pills-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 8px;
  }

  .status-choice-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 7px;
    height: 38px;
    border-radius: 9px;
    background: rgba(237, 237, 237, 0.05);
    border: 1px solid rgba(172, 145, 255, 0.16);
    color: #babcd8;
    font-size: 0.8rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .status-choice-btn:hover {
    color: #ededed;
    border-color: rgba(172, 145, 255, 0.35);
  }

  .status-choice-btn.active {
    background: rgba(142, 111, 255, 0.16);
    border-color: #ac91ff;
    color: #ededed;
  }

  .choice-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
  }

  /* Cores do Banner */
  .swatches-bar {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .swatch-dot {
    width: 30px;
    height: 30px;
    border-radius: 50%;
    border: 2px solid rgba(172, 145, 255, 0.25);
    cursor: pointer;
    transition: transform 0.15s ease, border-color 0.15s ease;
  }

  .swatch-dot:hover {
    transform: scale(1.08);
  }

  .swatch-dot.active {
    border-color: #ddff6f;
    box-shadow: 0 0 0 2px rgba(221, 255, 111, 0.25);
  }

  .custom-color-input {
    width: 32px;
    height: 32px;
    border: 1px solid rgba(172, 145, 255, 0.3);
    border-radius: 8px;
    background: transparent;
    cursor: pointer;
    padding: 0;
  }

  /* Rodapé de Ações */
  .form-footer-actions {
    display: flex;
    align-items: center;
    justify-content: flex-end;
    gap: 12px;
    margin-top: 4px;
    padding-top: 14px;
    border-top: 1px solid rgba(172, 145, 255, 0.12);
  }

  .btn-ghost {
    height: 42px;
    padding: 0 18px;
    border-radius: 999px;
    background: transparent;
    border: 1px solid rgba(172, 145, 255, 0.22);
    color: #babcd8;
    font-size: 0.86rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .btn-ghost:hover {
    background: rgba(172, 145, 255, 0.1);
    color: #ededed;
  }

  .btn-primary-orchid {
    height: 42px;
    padding: 0 24px;
    border-radius: 999px;
    border: 1px solid rgba(172, 145, 255, 0.45);
    background-image: linear-gradient(180deg, #7655dd 0%, #582cdf 100%);
    color: #ededed;
    font-size: 0.88rem;
    font-weight: 600;
    cursor: pointer;
    box-shadow: 0 8px 24px rgba(94, 48, 255, 0.35);
    transition: all 0.18s ease;
  }

  .btn-primary-orchid:hover {
    transform: translateY(-1px);
    box-shadow: 0 12px 28px rgba(142, 111, 255, 0.5);
    filter: brightness(1.06);
  }

  @media (max-width: 760px) {
    .profile-studio-shell {
      grid-template-columns: 1fr;
    }
    .profile-preview-pane {
      display: none;
    }
    .form-grid-row {
      grid-template-columns: 1fr;
    }
  }
</style>
