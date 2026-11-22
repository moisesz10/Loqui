<script lang="ts">
  import { achievementService } from '../../services/achievement-service.svelte';
  import ZipGem from '../common/ZipGem.svelte';

  let toast = $derived(achievementService.activeToast);
</script>

{#if toast}
  <div
    class="achievement-toast-hud"
    role="status"
    aria-live="polite"
  >
    <!-- Cantoneiras Cibernéticas Gamer -->
    <div class="cyber-bracket top-left"></div>
    <div class="cyber-bracket top-right"></div>
    <div class="cyber-bracket bottom-left"></div>
    <div class="cyber-bracket bottom-right"></div>

    <div class="toast-glow-radar"></div>

    <div class="toast-left-icon">
      <div class="icon-hexagon">
        <span class="icon-emoji">{toast.achievement.icon}</span>
      </div>
      <div class="tier-pill tier-{toast.achievement.tier}">
        {toast.achievement.tier.toUpperCase()}
      </div>
    </div>

    <div class="toast-body">
      <div class="toast-kicker">
        <span class="pulse-beacon"></span>
        <span class="kicker-text">CONQUISTA DESBLOQUEADA</span>
      </div>
      <h4 class="achievement-title">{toast.achievement.title}</h4>
      <p class="achievement-desc">{toast.achievement.description}</p>
    </div>

    <div class="toast-reward">
      <div class="reward-chip">
        <ZipGem size={14} glow={true} />
        <span class="reward-val">+{toast.achievement.rewardZip}</span>
        <span class="reward-label">Zip</span>
      </div>
    </div>

    <button
      type="button"
      class="toast-close-btn"
      onclick={(e) => {
        e.stopPropagation();
        achievementService.dismissToast();
      }}
      aria-label="Fechar notificação"
    >
      ✕
    </button>
  </div>
{/if}

<style>
  .achievement-toast-hud {
    position: fixed;
    top: 24px;
    right: 28px;
    z-index: 99999;
    min-width: 380px;
    max-width: 460px;
    background: linear-gradient(135deg, rgba(7, 8, 11, 0.96), rgba(15, 18, 24, 0.98));
    border: 1px solid rgba(142, 111, 255, 0.45);
    box-shadow:
      0 0 35px rgba(142, 111, 255, 0.25),
      0 12px 30px rgba(0, 0, 0, 0.8);
    backdrop-filter: blur(16px);
    border-radius: 12px;
    padding: 14px 18px;
    display: flex;
    align-items: center;
    gap: 14px;
    cursor: pointer;
    user-select: none;
    animation: toastSlideIn 0.45s cubic-bezier(0.16, 1, 0.3, 1) forwards;
    overflow: hidden;
  }

  @keyframes toastSlideIn {
    0% {
      opacity: 0;
      transform: translateY(-24px) scale(0.95);
    }
    100% {
      opacity: 1;
      transform: translateY(0) scale(1);
    }
  }

  /* Cantoneiras HUD */
  .cyber-bracket {
    position: absolute;
    width: 8px;
    height: 8px;
    border-color: #8E6FFF;
    pointer-events: none;
  }

  .top-left {
    top: 4px;
    left: 4px;
    border-top: 2px solid #8E6FFF;
    border-left: 2px solid #8E6FFF;
  }

  .top-right {
    top: 4px;
    right: 4px;
    border-top: 2px solid #8E6FFF;
    border-right: 2px solid #8E6FFF;
  }

  .bottom-left {
    bottom: 4px;
    left: 4px;
    border-bottom: 2px solid #8E6FFF;
    border-left: 2px solid #8E6FFF;
  }

  .bottom-right {
    bottom: 4px;
    right: 4px;
    border-bottom: 2px solid #8E6FFF;
    border-right: 2px solid #8E6FFF;
  }

  .toast-glow-radar {
    position: absolute;
    left: 0;
    top: 0;
    width: 60px;
    height: 100%;
    background: radial-gradient(circle at left, rgba(142, 111, 255, 0.25), transparent 70%);
    pointer-events: none;
  }

  .toast-left-icon {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;
    flex-shrink: 0;
  }

  .icon-hexagon {
    width: 44px;
    height: 44px;
    background: rgba(142, 111, 255, 0.1);
    border: 1px solid rgba(142, 111, 255, 0.4);
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 0 16px rgba(142, 111, 255, 0.3);
  }

  .icon-emoji {
    font-size: 24px;
    filter: drop-shadow(0 0 6px rgba(142, 111, 255, 0.5));
  }

  .tier-pill {
    font-family: 'JetBrains Mono', monospace;
    font-size: 8px;
    font-weight: 800;
    padding: 1px 6px;
    border-radius: 4px;
    letter-spacing: 0.06em;
  }

  .tier-bronze {
    background: rgba(217, 119, 6, 0.2);
    color: #fbbf24;
    border: 1px solid rgba(217, 119, 6, 0.4);
  }

  .tier-silver {
    background: rgba(148, 163, 184, 0.2);
    color: #e2e8f0;
    border: 1px solid rgba(148, 163, 184, 0.4);
  }

  .tier-gold {
    background: rgba(234, 179, 8, 0.25);
    color: #fef08a;
    border: 1px solid rgba(234, 179, 8, 0.5);
  }

  .tier-emerald {
    background: rgba(142, 111, 255, 0.25);
    color: #8E6FFF;
    border: 1px solid #8E6FFF;
    box-shadow: 0 0 10px rgba(142, 111, 255, 0.4);
  }

  .toast-body {
    flex: 1;
    min-width: 0;
  }

  .toast-kicker {
    display: flex;
    align-items: center;
    gap: 6px;
    margin-bottom: 2px;
  }

  .pulse-beacon {
    width: 6px;
    height: 6px;
    background-color: #8E6FFF;
    border-radius: 50%;
    box-shadow: 0 0 8px #8E6FFF;
    animation: beaconPulse 1.5s infinite;
  }

  @keyframes beaconPulse {
    0%, 100% { opacity: 0.5; transform: scale(0.9); }
    50% { opacity: 1; transform: scale(1.2); }
  }

  .kicker-text {
    font-family: 'JetBrains Mono', monospace;
    font-size: 10px;
    font-weight: 700;
    color: #8E6FFF;
    letter-spacing: 0.08em;
  }

  .achievement-title {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 15px;
    font-weight: 800;
    color: #ffffff;
    margin: 0;
    line-height: 1.25;
  }

  .achievement-desc {
    font-size: 11px;
    color: #babcd8;
    margin: 3px 0 0 0;
    line-height: 1.35;
  }

  .toast-reward {
    flex-shrink: 0;
  }

  .reward-chip {
    display: flex;
    align-items: center;
    gap: 4px;
    background: rgba(142, 111, 255, 0.12);
    border: 1px solid rgba(142, 111, 255, 0.35);
    padding: 5px 9px;
    border-radius: 8px;
    box-shadow: 0 0 12px rgba(142, 111, 255, 0.2);
  }

  .reward-val {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    font-weight: 800;
    color: #8E6FFF;
  }

  .reward-label {
    font-size: 10px;
    color: #cbd5e1;
  }

  .toast-close-btn {
    background: transparent;
    border: none;
    color: #9999a7;
    cursor: pointer;
    padding: 4px;
    font-size: 12px;
    border-radius: 4px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.15s;
  }

  .toast-close-btn:hover {
    color: #ffffff;
    background: rgba(255, 255, 255, 0.1);
  }
</style>
