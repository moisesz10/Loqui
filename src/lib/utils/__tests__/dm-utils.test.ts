import { describe, expect, it } from 'vitest';
import {
  formatConversationDayLabel,
  formatFileSize,
  formatMessageTime,
  isDifferentCalendarDay,
  shouldGroupWithPreviousMessage,
  type GroupableMessage,
} from '../dm-format';

describe('DM formatting & grouping utilities (Clean Code)', () => {
  it('formats file sizes cleanly across B, KB, and MB', () => {
    expect(formatFileSize(512)).toBe('512 B');
    expect(formatFileSize(2048)).toBe('2.0 KB');
    expect(formatFileSize(3 * 1024 * 1024)).toBe('3.0 MB');
  });

  it('returns empty string for invalid timestamps and formats valid time', () => {
    expect(formatMessageTime('not-a-date')).toBe('');
    expect(formatMessageTime('2026-12-07T15:30:00Z')).toMatch(/^\d{2}:\d{2}$/);
  });

  it('labels Hoje, Ontem, and older dates accurately', () => {
    const ref = new Date(2026, 11, 7, 15, 0, 0);
    expect(formatConversationDayLabel(new Date(2026, 11, 7, 10, 0, 0).toISOString(), ref)).toBe('Hoje');
    expect(formatConversationDayLabel(new Date(2026, 11, 6, 22, 0, 0).toISOString(), ref)).toBe('Ontem');
    expect(formatConversationDayLabel(new Date(2026, 11, 1, 12, 0, 0).toISOString(), ref)).toBe('01/12/2026');
  });

  it('groups consecutive messages from the same sender within 5 minutes and splits on reply/deleted/sender change', () => {
    const base = new Date(2026, 11, 7, 12, 0, 0).getTime();
    const msgs: GroupableMessage[] = [
      { senderId: 'u1', createdAt: new Date(base).toISOString(), deleted: false },
      { senderId: 'u1', createdAt: new Date(base + 2 * 60 * 1000).toISOString(), deleted: false },
      { senderId: 'u1', createdAt: new Date(base + 3 * 60 * 1000).toISOString(), deleted: false, replyTo: { id: 'm0' } },
      { senderId: 'u2', createdAt: new Date(base + 4 * 60 * 1000).toISOString(), deleted: false },
      { senderId: 'u2', createdAt: new Date(base + 12 * 60 * 1000).toISOString(), deleted: false },
    ];

    expect(isDifferentCalendarDay(msgs, 0)).toBe(true);
    expect(isDifferentCalendarDay(msgs, 1)).toBe(false);
    expect(shouldGroupWithPreviousMessage(msgs, 0)).toBe(false);
    expect(shouldGroupWithPreviousMessage(msgs, 1)).toBe(true);
    expect(shouldGroupWithPreviousMessage(msgs, 2)).toBe(false);
    expect(shouldGroupWithPreviousMessage(msgs, 3)).toBe(false);
    expect(shouldGroupWithPreviousMessage(msgs, 4)).toBe(false);
  });
});
