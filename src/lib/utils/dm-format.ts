/**
 * Funções puras de formatação e agrupamento temporal para o módulo de Mensagens Diretas.
 */

const GROUPING_WINDOW_MS = 5 * 60 * 1000;
const BYTES_PER_KB = 1024;
const BYTES_PER_MB = 1024 * 1024;

export interface GroupableMessage {
  senderId: string;
  createdAt: string;
  deleted: boolean;
  replyTo?: unknown | null;
}

function isSameCalendarDay(firstDate: Date, secondDate: Date): boolean {
  return (
    firstDate.getFullYear() === secondDate.getFullYear() &&
    firstDate.getMonth() === secondDate.getMonth() &&
    firstDate.getDate() === secondDate.getDate()
  );
}

export function formatMessageTime(isoTimestamp: string): string {
  const parsedDate = new Date(isoTimestamp);
  if (Number.isNaN(parsedDate.getTime())) return '';
  return new Intl.DateTimeFormat('pt-BR', { hour: '2-digit', minute: '2-digit' }).format(parsedDate);
}

export function formatConversationDayLabel(isoTimestamp: string, referenceNow = new Date()): string {
  const parsedDate = new Date(isoTimestamp);
  if (Number.isNaN(parsedDate.getTime())) return '';

  if (isSameCalendarDay(parsedDate, referenceNow)) return 'Hoje';

  const yesterday = new Date(referenceNow);
  yesterday.setDate(referenceNow.getDate() - 1);
  if (isSameCalendarDay(parsedDate, yesterday)) return 'Ontem';

  return new Intl.DateTimeFormat('pt-BR', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
  }).format(parsedDate);
}

export function isDifferentCalendarDay(messages: GroupableMessage[], index: number): boolean {
  if (index === 0) return true;
  const previousDate = new Date(messages[index - 1].createdAt);
  const currentDate = new Date(messages[index].createdAt);
  return !isSameCalendarDay(previousDate, currentDate);
}

export function shouldGroupWithPreviousMessage(messages: GroupableMessage[], index: number): boolean {
  if (index === 0 || isDifferentCalendarDay(messages, index)) return false;

  const previous = messages[index - 1];
  const current = messages[index];
  if (previous.senderId !== current.senderId || previous.deleted || current.replyTo) {
    return false;
  }

  const elapsedMs = new Date(current.createdAt).getTime() - new Date(previous.createdAt).getTime();
  return elapsedMs >= 0 && elapsedMs < GROUPING_WINDOW_MS;
}

export function formatFileSize(byteCount: number): string {
  if (byteCount < BYTES_PER_KB) return `${byteCount} B`;
  if (byteCount < BYTES_PER_MB) return `${(byteCount / BYTES_PER_KB).toFixed(1)} KB`;
  return `${(byteCount / BYTES_PER_MB).toFixed(1)} MB`;
}
