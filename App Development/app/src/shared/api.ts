/**
 * Small fetch wrapper.
 *
 * Every network call in this app goes through here so that timeouts,
 * non-2xx responses, bad JSON and aborted requests all come back as a
 * discriminated result instead of a thrown exception. Callers then fall back
 * to bundled offline data.
 */

export type ApiResult<T> =
  | { ok: true; data: T }
  | { ok: false; error: string };

export interface FetchOptions {
  timeoutMs?: number;
  signal?: AbortSignal;
}

export const DEFAULT_TIMEOUT_MS = 8000;

export async function fetchJson<T>(
  url: string,
  options: FetchOptions = {},
): Promise<ApiResult<T>> {
  const { timeoutMs = DEFAULT_TIMEOUT_MS, signal } = options;

  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  const onAbort = () => controller.abort();
  signal?.addEventListener("abort", onAbort);

  try {
    const response = await fetch(url, {
      signal: controller.signal,
      headers: { Accept: "application/json" },
    });

    if (!response.ok) {
      return { ok: false, error: `HTTP ${response.status}` };
    }

    const data = (await response.json()) as T;
    return { ok: true, data };
  } catch (error) {
    const message =
      error instanceof Error
        ? error.name === "AbortError"
          ? "Request timed out"
          : error.message
        : "Network error";
    return { ok: false, error: message };
  } finally {
    clearTimeout(timer);
    signal?.removeEventListener("abort", onAbort);
  }
}
