export function handleError({
  error,
  message,
}: {
  error: unknown;
  message: string;
}) {
  const err = error instanceof Error ? error : null;
  return {
    message: err?.message || message || 'Ocorreu um erro inesperado.',
  };
}
