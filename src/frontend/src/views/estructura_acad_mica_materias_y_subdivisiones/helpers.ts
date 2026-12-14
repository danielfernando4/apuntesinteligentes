export interface ApiErrorLike extends Error {
  status?: number;
  detail?: unknown;
}

export function statusOf(error: unknown): number | undefined {
  if (error && typeof error === 'object' && 'status' in error) {
    const status = (error as ApiErrorLike).status;
    return typeof status === 'number' ? status : undefined;
  }
  return undefined;
}

export function extractFieldErrors(error: unknown): Record<string, string> {
  const fields: Record<string, string> = {};
  if (!error || typeof error !== 'object') {
    return fields;
  }
  const detail = (error as ApiErrorLike).detail;
  if (Array.isArray(detail)) {
    for (const item of detail) {
      if (item && typeof item === 'object' && 'loc' in item) {
        const loc = (item as { loc?: unknown[] }).loc;
        const msg = (item as { msg?: string }).msg;
        const key = Array.isArray(loc) && loc.length > 0 ? String(loc[loc.length - 1]) : 'general';
        if (msg) {
          fields[key] = msg;
        }
      }
    }
  }
  return fields;
}

export function errorMessage(error: unknown, fallback = 'Ha ocurrido un error. Inténtalo de nuevo.'): string {
  if (!error) {
    return fallback;
  }
  const err = error as ApiErrorLike;
  if (typeof err.message === 'string' && err.message.trim() && !err.message.trim().startsWith('{')) {
    const message = err.message.trim();
    if (message.startsWith('API error:')) {
      return fallback;
    }
    return message;
  }
  if (typeof err.detail === 'string' && err.detail.trim()) {
    return err.detail.trim();
  }
  const fieldErrors = extractFieldErrors(error);
  const firstFieldError = Object.values(fieldErrors)[0];
  if (firstFieldError) {
    return firstFieldError;
  }
  return fallback;
}

export function flattenSubdivisions(
  nodes: import('./api').SubdivisionNode[],
  depth = 0,
): Array<{ node: import('./api').SubdivisionNode; depth: number }> {
  const result: Array<{ node: import('./api').SubdivisionNode; depth: number }> = [];
  for (const node of nodes) {
    result.push({ node, depth });
    result.push(...flattenSubdivisions(node.children || [], depth + 1));
  }
  return result;
}
