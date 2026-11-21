export type InputMode = 'voice-activity' | 'push-to-talk';

export interface AudioSettings {
  readonly inputDeviceId: string;
  readonly outputDeviceId: string;
  readonly inputVolume: number; // 0 to 100
  readonly outputVolume: number; // 0 to 100
  readonly inputMode: InputMode;
  readonly pushToTalkKey: string;
  readonly inputSensitivity?: number; // 0 to 100 threshold
  readonly noiseSuppressionEnabled: boolean;
  readonly echoCancellationEnabled: boolean;
  readonly automaticGainControl: boolean;
  readonly qualityOfService: boolean;
}

export const DEFAULT_AUDIO_SETTINGS: AudioSettings = {
  inputDeviceId: 'default',
  outputDeviceId: 'default',
  inputVolume: 100,
  outputVolume: 100,
  inputMode: 'push-to-talk',
  pushToTalkKey: 'CapsLock',
  inputSensitivity: 25,
  noiseSuppressionEnabled: true,
  echoCancellationEnabled: true,
  automaticGainControl: true,
  qualityOfService: true,
};
