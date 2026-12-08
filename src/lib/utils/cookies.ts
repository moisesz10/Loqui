/**
 * Leitura segura de cookies no navegador (fonte única para tokens CSRF e helpers de cliente).
 */
export function readCookie(cookieName: string): string | null {
  if (typeof document === 'undefined' || !document.cookie) {
    return null;
  }

  const prefix = `${cookieName}=`;
  for (const segment of document.cookie.split(';')) {
    const trimmed = segment.trim();
    if (trimmed.startsWith(prefix)) {
      return decodeURIComponent(trimmed.slice(prefix.length));
    }
  }
  return null;
}
