import { describe, expect, it } from 'vitest';
import {
  DESKTOP_RELEASE_VERSION,
  DESKTOP_RELEASES_BASE,
  DESKTOP_RELEASES_LATEST_URL,
  detectClientOS,
  getDesktopDownloadInfo,
} from '../desktop-download';

describe('desktop-download', () => {
  it('points unified releases and latest URL to moisesz10/Loqui', () => {
    expect(DESKTOP_RELEASES_BASE).toBe('https://github.com/moisesz10/Loqui/releases');
    expect(DESKTOP_RELEASES_LATEST_URL).toBe('https://github.com/moisesz10/Loqui/releases/latest');
  });

  it('detects Windows, Linux, macOS and mobile user agents accurately', () => {
    expect(detectClientOS('Mozilla/5.0 (Windows NT 10.0; Win64; x64)', 'Win32')).toBe('windows');
    expect(detectClientOS('Mozilla/5.0 (X11; Linux x86_64)', 'Linux x86_64')).toBe('linux');
    expect(detectClientOS('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)', 'MacIntel')).toBe(
      'macos',
    );
    expect(detectClientOS('Mozilla/5.0 (Linux; Android 14; Pixel 8) Mobile', 'Linux armv8l')).toBe(
      'mobile',
    );
    expect(detectClientOS('Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X)', 'iPhone')).toBe(
      'mobile',
    );
  });

  it('returns direct Windows .exe installer URL for Windows users', () => {
    const info = getDesktopDownloadInfo('windows');
    expect(info.label).toBe('Baixar para Windows');
    expect(info.isDirectDownload).toBe(true);
    expect(info.downloadUrl).toContain(`Loqui_${DESKTOP_RELEASE_VERSION}_x64-setup.exe`);
  });

  it('returns direct Linux .deb installer URL for Linux users', () => {
    const info = getDesktopDownloadInfo('linux');
    expect(info.label).toBe('Baixar para Linux');
    expect(info.isDirectDownload).toBe(true);
    expect(info.downloadUrl).toContain(`Loqui_${DESKTOP_RELEASE_VERSION}_amd64.deb`);
  });

  it('falls back to latest GitHub release page for other platforms', () => {
    const info = getDesktopDownloadInfo('macos');
    expect(info.downloadUrl).toBe(DESKTOP_RELEASES_LATEST_URL);
    expect(info.isDirectDownload).toBe(false);
  });
});
