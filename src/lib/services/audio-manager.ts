import { appState } from './app-state.svelte';

export class AudioManager {
  private audioContext: AudioContext | null = null;
  private analyser: AnalyserNode | null = null;
  private microphoneStream: MediaStream | null = null;
  private animationFrameId: number | null = null;
  private isPushToTalkPressed = false;

  async initializeAudio(): Promise<boolean> {
    try {
      this.microphoneStream = await navigator.mediaDevices.getUserMedia({
        audio: {
          echoCancellation: appState.audioSettings.echoCancellationEnabled,
          noiseSuppression: appState.audioSettings.noiseSuppressionEnabled,
          autoGainControl: true,
        },
        video: false,
      });

      this.audioContext = new AudioContext();
      const source = this.audioContext.createMediaStreamSource(this.microphoneStream);
      this.analyser = this.audioContext.createAnalyser();
      this.analyser.fftSize = 256;
      source.connect(this.analyser);

      this.monitorAudioLevel();
      this.registerKeyListeners();
      return true;
    } catch {
      // Graceful fallback for environments without mic permissions or when running mock
      this.registerKeyListeners();
      return false;
    }
  }

  private monitorAudioLevel(): void {
    if (!this.analyser) return;

    const bufferLength = this.analyser.frequencyBinCount;
    const dataArray = new Uint8Array(bufferLength);

    const checkLevel = () => {
      if (!this.analyser) return;

      this.analyser.getByteFrequencyData(dataArray);
      let sum = 0;
      for (let i = 0; i < bufferLength; i++) {
        sum += dataArray[i];
      }
      const averageVolume = sum / bufferLength;

      if (appState.audioSettings.inputMode === 'voice-activity') {
        const threshold = 18; // Sensibilidade de voz
        const isSpeaking = averageVolume > threshold && !appState.currentUser.isMuted;
        appState.setSpeaking(isSpeaking);
      } else {
        // Push-to-talk mode
        const isSpeaking = this.isPushToTalkPressed && !appState.currentUser.isMuted;
        appState.setSpeaking(isSpeaking);
      }

      this.animationFrameId = requestAnimationFrame(checkLevel);
    };

    checkLevel();
  }

  private registerKeyListeners(): void {
    window.addEventListener('keydown', (event) => {
      if (appState.audioSettings.inputMode !== 'push-to-talk') return;
      if (
        event.code === appState.audioSettings.pushToTalkKey ||
        event.key === appState.audioSettings.pushToTalkKey
      ) {
        if (!this.isPushToTalkPressed) {
          this.isPushToTalkPressed = true;
          appState.setSpeaking(true);
        }
      }
    });

    window.addEventListener('keyup', (event) => {
      if (appState.audioSettings.inputMode !== 'push-to-talk') return;
      if (
        event.code === appState.audioSettings.pushToTalkKey ||
        event.key === appState.audioSettings.pushToTalkKey
      ) {
        this.isPushToTalkPressed = false;
        appState.setSpeaking(false);
      }
    });
  }

  cleanup(): void {
    if (this.animationFrameId) {
      cancelAnimationFrame(this.animationFrameId);
    }
    if (this.microphoneStream) {
      this.microphoneStream.getTracks().forEach((track) => track.stop());
    }
    if (this.audioContext) {
      this.audioContext.close();
    }
  }
}

export const audioManager = new AudioManager();
