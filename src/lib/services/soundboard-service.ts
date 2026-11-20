export interface SoundboardItem {
  id: string;
  icon: string;
  label: string;
  speech?: string;
  description?: string;
}

export const SOUNDBOARD_SOUNDS: SoundboardItem[] = [
  { id: 'droga', icon: '🚬', label: 'droga', speech: 'Droga!', description: 'Trombone triste de derrota' },
  { id: 'brasil', icon: '🇧🇷', label: 'brasil', speech: 'Brasil!', description: 'Fanfarra triunfal verde e amarela' },
  { id: 'comecou', icon: '🤠', label: 'começoouu', speech: 'Começou a partida!', description: 'Airhorn clássico MLG gamer' },
  { id: 'ruim', icon: '🤪', label: 'Ruim do jeito que eu sou', speech: 'Ruim do jeito que eu sou!', description: 'Mola de desenho animado Boing' },
  { id: 'nao_mato', icon: '😎', label: 'nao mato porra nenhuma', speech: 'Não mato ninguém!', description: 'Rajada de tiros rápida' },
  { id: 'tomar_no_cu', icon: '😂', label: 'Tem que tomar no cu', speech: 'Eita nós!', description: 'Buzina de zoação' },
  { id: 'headshot', icon: '🎯', label: 'HEADSHOT', speech: 'Headshot!', description: 'Ding metálico de tiro na cabeça CS2' },
  { id: 'level_up', icon: '⚡', label: 'Level Up', speech: 'Level Up!', description: 'Arpeggio 8-bit retrô' },
  { id: 'victory', icon: '🏆', label: 'Vitória', speech: 'Vitória épica!', description: 'Fanfarra de vitória gamer' },
];

class SoundboardService {
  private ctx: AudioContext | null = null;

  private getAudioContext(): AudioContext {
    if (!this.ctx || this.ctx.state === 'closed') {
      const AudioCtx = window.AudioContext || (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
      this.ctx = new AudioCtx();
    }
    if (this.ctx.state === 'suspended') {
      this.ctx.resume();
    }
    return this.ctx;
  }

  play(soundId: string): void {
    try {
      const ctx = this.getAudioContext();
      const soundItem = SOUNDBOARD_SOUNDS.find((s) => s.id === soundId);

      switch (soundId) {
        case 'comecou':
          this.playAirhorn(ctx);
          break;
        case 'brasil':
          this.playBrasilFanfare(ctx);
          break;
        case 'droga':
          this.playSadTrombone(ctx);
          break;
        case 'ruim':
          this.playCartoonBoing(ctx);
          break;
        case 'nao_mato':
          this.playGunshots(ctx);
          break;
        case 'tomar_no_cu':
          this.playPartyHorn(ctx);
          break;
        case 'headshot':
          this.playHeadshotDing(ctx);
          break;
        case 'level_up':
          this.playLevelUp(ctx);
          break;
        case 'victory':
          this.playVictoryFanfare(ctx);
          break;
        default:
          this.playPop(ctx);
      }

      // Fala a frase correspondente se suportado
      if (soundItem?.speech) {
        this.speak(soundItem.speech);
      }
    } catch (e) {
      console.warn('Erro ao reproduzir soundboard:', e);
    }
  }

  private speak(text: string): void {
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      try {
        window.speechSynthesis.cancel();
        const utter = new SpeechSynthesisUtterance(text);
        utter.lang = 'pt-BR';
        utter.rate = 1.15;
        utter.pitch = 1.1;
        utter.volume = 0.9;
        window.speechSynthesis.speak(utter);
      } catch {
        // Fallback silencioso
      }
    }
  }

  // 1. Airhorn MLG Gamer (Começouuu)
  private playAirhorn(ctx: AudioContext): void {
    const bursts = [0, 0.14, 0.28, 0.44];
    bursts.forEach((startTime, idx) => {
      const duration = idx === bursts.length - 1 ? 0.35 : 0.11;
      const osc = ctx.createOscillator();
      const osc2 = ctx.createOscillator();
      const gain = ctx.createGain();

      osc.type = 'sawtooth';
      osc2.type = 'sawtooth';

      const freq = idx === bursts.length - 1 ? 440 : 466.16; // Bb4 para A4 no final
      osc.frequency.setValueAtTime(freq, ctx.currentTime + startTime);
      osc2.frequency.setValueAtTime(freq * 1.01, ctx.currentTime + startTime); // Detune grosso

      gain.gain.setValueAtTime(0, ctx.currentTime + startTime);
      gain.gain.linearRampToValueAtTime(0.35, ctx.currentTime + startTime + 0.02);
      gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + startTime + duration);

      osc.connect(gain);
      osc2.connect(gain);
      gain.connect(ctx.destination);

      osc.start(ctx.currentTime + startTime);
      osc2.start(ctx.currentTime + startTime);
      osc.stop(ctx.currentTime + startTime + duration);
      osc2.stop(ctx.currentTime + startTime + duration);
    });
  }

  // 2. Brasil Fanfarra (C5 -> E5 -> G5 -> C6)
  private playBrasilFanfare(ctx: AudioContext): void {
    const notes = [
      { f: 523.25, t: 0, d: 0.12 },
      { f: 659.25, t: 0.12, d: 0.12 },
      { f: 783.99, t: 0.24, d: 0.15 },
      { f: 1046.5, t: 0.38, d: 0.55 },
    ];

    notes.forEach((n) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(n.f, ctx.currentTime + n.t);

      gain.gain.setValueAtTime(0.3, ctx.currentTime + n.t);
      gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + n.t + n.d);

      osc.connect(gain);
      gain.connect(ctx.destination);

      osc.start(ctx.currentTime + n.t);
      osc.stop(ctx.currentTime + n.t + n.d);
    });
  }

  // 3. Sad Trombone (Droga)
  private playSadTrombone(ctx: AudioContext): void {
    const notes = [
      { f: 293.66, t: 0, d: 0.2 },
      { f: 277.18, t: 0.22, d: 0.2 },
      { f: 261.63, t: 0.44, d: 0.2 },
      { f: 246.94, t: 0.66, d: 0.6, slideTo: 200 },
    ];

    notes.forEach((n) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'sawtooth';
      osc.frequency.setValueAtTime(n.f, ctx.currentTime + n.t);
      if (n.slideTo) {
        osc.frequency.exponentialRampToValueAtTime(n.slideTo, ctx.currentTime + n.t + n.d);
      }

      gain.gain.setValueAtTime(0.25, ctx.currentTime + n.t);
      gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + n.t + n.d);

      osc.connect(gain);
      gain.connect(ctx.destination);

      osc.start(ctx.currentTime + n.t);
      osc.stop(ctx.currentTime + n.t + n.d);
    });
  }

  // 4. Cartoon Boing (Ruim do jeito que eu sou)
  private playCartoonBoing(ctx: AudioContext): void {
    const osc = ctx.createOscillator();
    const mod = ctx.createOscillator();
    const modGain = ctx.createGain();
    const gain = ctx.createGain();

    osc.type = 'sine';
    osc.frequency.setValueAtTime(140, ctx.currentTime);
    osc.frequency.exponentialRampToValueAtTime(750, ctx.currentTime + 0.45);

    mod.type = 'sine';
    mod.frequency.setValueAtTime(18, ctx.currentTime);
    modGain.gain.setValueAtTime(80, ctx.currentTime);

    mod.connect(modGain);
    modGain.connect(osc.frequency);

    gain.gain.setValueAtTime(0.4, ctx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.55);

    osc.connect(gain);
    gain.connect(ctx.destination);

    mod.start(ctx.currentTime);
    osc.start(ctx.currentTime);
    mod.stop(ctx.currentTime + 0.55);
    osc.stop(ctx.currentTime + 0.55);
  }

  // 5. Gunshots (Não mato porra nenhuma)
  private playGunshots(ctx: AudioContext): void {
    [0, 0.09, 0.18, 0.27, 0.36].forEach((startTime) => {
      const bufferSize = ctx.sampleRate * 0.08;
      const buffer = ctx.createBuffer(1, bufferSize, ctx.sampleRate);
      const data = buffer.getChannelData(0);
      for (let i = 0; i < bufferSize; i++) {
        data[i] = Math.random() * 2 - 1;
      }

      const noise = ctx.createBufferSource();
      noise.buffer = buffer;

      const filter = ctx.createBiquadFilter();
      filter.type = 'lowpass';
      filter.frequency.setValueAtTime(1800, ctx.currentTime + startTime);
      filter.frequency.exponentialRampToValueAtTime(200, ctx.currentTime + startTime + 0.07);

      const gain = ctx.createGain();
      gain.gain.setValueAtTime(0.35, ctx.currentTime + startTime);
      gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + startTime + 0.07);

      noise.connect(filter);
      filter.connect(gain);
      gain.connect(ctx.destination);

      noise.start(ctx.currentTime + startTime);
      noise.stop(ctx.currentTime + startTime + 0.07);
    });
  }

  // 6. Party Horn / Buzina (Tem que tomar no cu)
  private playPartyHorn(ctx: AudioContext): void {
    [0, 0.18].forEach((startTime) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'sawtooth';
      osc.frequency.setValueAtTime(220, ctx.currentTime + startTime);
      osc.frequency.linearRampToValueAtTime(160, ctx.currentTime + startTime + 0.14);

      gain.gain.setValueAtTime(0.35, ctx.currentTime + startTime);
      gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + startTime + 0.14);

      osc.connect(gain);
      gain.connect(ctx.destination);

      osc.start(ctx.currentTime + startTime);
      osc.stop(ctx.currentTime + startTime + 0.14);
    });
  }

  // 7. Headshot Metal Dink (CS2)
  private playHeadshotDing(ctx: AudioContext): void {
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'sine';
    osc.frequency.setValueAtTime(2600, ctx.currentTime);

    gain.gain.setValueAtTime(0.4, ctx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.35);

    osc.connect(gain);
    gain.connect(ctx.destination);

    osc.start(ctx.currentTime);
    osc.stop(ctx.currentTime + 0.35);
  }

  // 8. 8-Bit Level Up
  private playLevelUp(ctx: AudioContext): void {
    const freqs = [330, 392, 440, 523, 587, 659];
    freqs.forEach((f, idx) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'square';
      osc.frequency.setValueAtTime(f, ctx.currentTime + idx * 0.06);

      gain.gain.setValueAtTime(0.18, ctx.currentTime + idx * 0.06);
      gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + idx * 0.06 + 0.08);

      osc.connect(gain);
      gain.connect(ctx.destination);

      osc.start(ctx.currentTime + idx * 0.06);
      osc.stop(ctx.currentTime + idx * 0.06 + 0.08);
    });
  }

  // 9. Victory Fanfare
  private playVictoryFanfare(ctx: AudioContext): void {
    const notes = [
      { f: 392, t: 0, d: 0.1 },
      { f: 523.25, t: 0.1, d: 0.1 },
      { f: 659.25, t: 0.2, d: 0.1 },
      { f: 783.99, t: 0.3, d: 0.35 },
    ];
    notes.forEach((n) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(n.f, ctx.currentTime + n.t);

      gain.gain.setValueAtTime(0.3, ctx.currentTime + n.t);
      gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + n.t + n.d);

      osc.connect(gain);
      gain.connect(ctx.destination);

      osc.start(ctx.currentTime + n.t);
      osc.stop(ctx.currentTime + n.t + n.d);
    });
  }

  private playPop(ctx: AudioContext): void {
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'sine';
    osc.frequency.setValueAtTime(400, ctx.currentTime);
    osc.frequency.exponentialRampToValueAtTime(80, ctx.currentTime + 0.1);

    gain.gain.setValueAtTime(0.3, ctx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.01, ctx.currentTime + 0.1);

    osc.connect(gain);
    gain.connect(ctx.destination);

    osc.start(ctx.currentTime);
    osc.stop(ctx.currentTime + 0.1);
  }
}

export const soundboardService = new SoundboardService();
