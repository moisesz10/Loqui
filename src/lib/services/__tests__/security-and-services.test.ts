import { describe, expect, it, vi } from 'vitest';
import { escapeHtml, sanitizeMediaUrl } from '../../utils/sanitize';
import { RealtimeService } from '../realtime-service';
import { WebRTCVoiceService } from '../webrtc-voice-service';
import { ApiError, apiClient } from '../api-client';

describe('XSS Sanitization (sanitize.ts)', () => {
  it('escapes HTML special characters contextually', () => {
    const out = escapeHtml(`<script>alert("xss")</script>'&/`);
    expect(out).not.toContain('<script>');
    expect(out).toBe('&lt;script&gt;alert(&quot;xss&quot;)&lt;&#x2F;script&gt;&#39;&amp;&#x2F;');
  });

  it('blocks javascript:, vbscript:, data:text/html and data:image/svg+xml URLs', () => {
    expect(sanitizeMediaUrl('javascript:alert(1)')).toBeUndefined();
    expect(sanitizeMediaUrl('vbscript:msgbox(1)')).toBeUndefined();
    expect(sanitizeMediaUrl('data:text/html,<script>alert(1)</script>')).toBeUndefined();
    expect(sanitizeMediaUrl('data:image/svg+xml;base64,PHN2Zz4=')).toBeUndefined();
    expect(sanitizeMediaUrl('file:///etc/passwd')).toBeUndefined();
  });

  it('allows official upload paths, static assets, https and raster base64 images', () => {
    expect(sanitizeMediaUrl('/api/v1/uploads/0123456789abcdef0123456789abcdef.png', 'http://localhost:8090')).toBe(
      'http://localhost:8090/api/v1/uploads/0123456789abcdef0123456789abcdef.png',
    );
    expect(sanitizeMediaUrl('/loqui-logo.svg')).toBe('/loqui-logo.svg');
    expect(sanitizeMediaUrl('https://cdn.loqui.app/avatar.png')).toBe('https://cdn.loqui.app/avatar.png');
    expect(sanitizeMediaUrl('data:image/png;base64,iVBORw0KGgo=')).toBe('data:image/png;base64,iVBORw0KGgo=');
  });
});

describe('RealtimeService deduplication & state', () => {
  it('deduplicates repeated eventIds and starts disconnected', () => {
    const rt = new RealtimeService();
    expect(rt.isConnected).toBe(false);
    expect(rt.connectionState).toBe('disconnected');

    expect(rt.isDuplicateEvent('evt-1')).toBe(false);
    expect(rt.isDuplicateEvent('evt-1')).toBe(true);
    expect(rt.isDuplicateEvent('evt-2')).toBe(false);
    expect(rt.isDuplicateEvent(undefined)).toBe(false);
  });
});

describe('WebRTCVoiceService real connection state', () => {
  it('never reports connected when microphone capture is unavailable or denied', async () => {
    const voice = new WebRTCVoiceService();
    const ok = await voice.joinChannel('ch-voice-1', 'Sala de Voz', 'usr-1', 'Alice');
    expect(ok).toBe(false);
    expect(voice.isConnected).toBe(false);
    expect(voice.connectionState).toBe('failed');
    expect(voice.lastError).toBeTruthy();
  });
});

describe('LoquiApiClient error handling', () => {
  it('throws clear ApiError on network failure instead of silently succeeding', async () => {
    const fetchSpy = vi.spyOn(globalThis, 'fetch').mockRejectedValueOnce(new TypeError('Failed to fetch'));
    try {
      await expect(apiClient.login('alice', 'StrongPass123')).rejects.toBeInstanceOf(ApiError);
    } finally {
      fetchSpy.mockRestore();
    }
  });
});
