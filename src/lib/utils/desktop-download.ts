export type ClientOS = 'windows' | 'linux' | 'macos' | 'mobile' | 'unknown';

export const DESKTOP_RELEASE_VERSION = '0.1.0';
export const DESKTOP_RELEASES_BASE = 'https://github.com/moisesz10/loqui-releases/releases';
export const DESKTOP_RELEASES_LATEST_URL = `${DESKTOP_RELEASES_BASE}/latest`;

export interface DesktopDownloadInfo {
  os: ClientOS;
  label: string;
  subtitle: string;
  downloadUrl: string;
  altLabel: string;
  altUrl: string;
  isDirectDownload: boolean;
}

/**
 * Detecta o sistema operacional do visitante para oferecer o instalador correto
 * (Windows .exe ou Linux .AppImage) na tela de login.
 */
export function detectClientOS(userAgent = '', platform = ''): ClientOS {
  const ua = userAgent.toLowerCase();
  const plat = platform.toLowerCase();

  if (/android|iphone|ipad|ipod|mobile|windows phone/.test(ua)) {
    return 'mobile';
  }
  if (plat.includes('win') || ua.includes('windows')) {
    return 'windows';
  }
  if (plat.includes('linux') || ua.includes('linux') || ua.includes('x11')) {
    return 'linux';
  }
  if (plat.includes('mac') || ua.includes('mac os') || ua.includes('macintosh')) {
    return 'macos';
  }
  return 'unknown';
}

export function getDesktopDownloadInfo(os: ClientOS): DesktopDownloadInfo {
  const tagBase = `${DESKTOP_RELEASES_BASE}/download/v${DESKTOP_RELEASE_VERSION}`;

  switch (os) {
    case 'windows':
      return {
        os,
        label: 'Baixar para Windows',
        subtitle: `Instalador .exe · v${DESKTOP_RELEASE_VERSION}`,
        downloadUrl: `${tagBase}/Loqui_${DESKTOP_RELEASE_VERSION}_x64-setup.exe`,
        altLabel: 'Outras versões (.msi / Linux)',
        altUrl: DESKTOP_RELEASES_LATEST_URL,
        isDirectDownload: true,
      };
    case 'linux':
      return {
        os,
        label: 'Baixar para Linux',
        subtitle: `AppImage · v${DESKTOP_RELEASE_VERSION}`,
        downloadUrl: `${tagBase}/Loqui_${DESKTOP_RELEASE_VERSION}_amd64.AppImage`,
        altLabel: 'Pacote .deb ou Windows',
        altUrl: DESKTOP_RELEASES_LATEST_URL,
        isDirectDownload: true,
      };
    case 'macos':
    case 'unknown':
    default:
      return {
        os,
        label: 'Baixar Loqui para PC',
        subtitle: `Windows e Linux · v${DESKTOP_RELEASE_VERSION}`,
        downloadUrl: DESKTOP_RELEASES_LATEST_URL,
        altLabel: 'Ver notas da versão',
        altUrl: DESKTOP_RELEASES_LATEST_URL,
        isDirectDownload: false,
      };
  }
}
