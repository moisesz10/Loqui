import type { HandleClientError } from '@sveltejs/kit';

export const handleError: HandleClientError = ({ error, message }) => {
  const err = error as Error;
  return {
    message: `${err?.message || message}\n${err?.stack || ''}`,
  };
};
