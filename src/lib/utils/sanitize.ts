/**
 * Utilitários defensivos contra XSS no frontend:
 * - Escape contextual de HTML
 * - Sanitização estrita de URLs de mídia (bloqueia javascript:, vbscript:, data:text/html, data:image/svg+xml)
 */

const SAFE_RASTER_DATA_URL = /^data:image\/(png|jpeg|jpg|webp|gif);base64,[A-Za-z0-9+/=]+$/;
const SAFE_UPLOAD_PATH = /^\/api\/v1\/uploads\/[a-f0-9]{32}\.(png|jpg|jpeg|webp|gif)$/;
const SAFE_STATIC_ASSET = /^\/[A-Za-z0-9_./-]+\.(svg|png|jpg|jpeg|webp|gif)$/;

const HTML_ESCAPE_MAP: Record<string, string> = {
  '&': '&amp;',
  '<': '&lt;',
  '>': '&gt;',
  '"': '&quot;',
  "'": '&#39;',
  '/': '&#x2F;',
};

export function escapeHtml(input: string): string {
  return String(input).replace(/[&<>"'/]/g, (ch) => HTML_ESCAPE_MAP[ch] ?? ch);
}

export function sanitizeMediaUrl(url?: string | null, apiBase = ''): string | undefined {
  if (!url) return undefined;
  const trimmed = url.trim();
  if (!trimmed) return undefined;

  // Bloqueia explicitamente esquemas perigosos (javascript:, vbscript:, data:text/html, svg)
  const lower = trimmed.toLowerCase();
  if (lower.startsWith('javascript:') || lower.startsWith('vbscript:') || lower.startsWith('file:')) {
    return undefined;
  }
  if (lower.startsWith('data:')) {
    return SAFE_RASTER_DATA_URL.test(trimmed) ? trimmed : undefined;
  }
  if (SAFE_UPLOAD_PATH.test(trimmed)) {
    return apiBase ? `${apiBase}${trimmed}` : trimmed;
  }
  if (SAFE_STATIC_ASSET.test(trimmed) && !trimmed.includes('..')) {
    return trimmed;
  }
  if (lower.startsWith('https://') || lower.startsWith('http://localhost:') || lower.startsWith('http://127.0.0.1:')) {
    return trimmed;
  }
  return undefined;
}
