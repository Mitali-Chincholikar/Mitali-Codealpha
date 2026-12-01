/**
 * Versioned localStorage helpers.
 *
 * Every value is stored as `{ v, data }`. If the version changes - or the
 * stored JSON is corrupt, from an older build, or written by something else -
 * the caller gets its fallback back instead of an exception. Private browsing
 * and full quotas are handled by falling back to memory, so the app keeps
 * working for the session even when nothing can be written.
 */

export const STORAGE_VERSION = 1;
const PREFIX = "codealpha.appdev";

export interface StorageAdapter {
  getItem(key: string): string | null;
  setItem(key: string, value: string): void;
  removeItem(key: string): void;
}

interface Envelope<T> {
  v: number;
  data: T;
}

export function keyFor(name: string): string {
  return `${PREFIX}.${name}`;
}

function memoryAdapter(): StorageAdapter {
  const map = new Map<string, string>();
  return {
    getItem: (k) => (map.has(k) ? (map.get(k) as string) : null),
    setItem: (k, v) => void map.set(k, v),
    removeItem: (k) => void map.delete(k),
  };
}

let fallback: StorageAdapter | null = null;

/** localStorage if it actually works, otherwise a per-session memory store. */
export function defaultAdapter(): StorageAdapter {
  try {
    if (typeof localStorage === "undefined") throw new Error("no localStorage");
    const probe = `${PREFIX}.__probe__`;
    localStorage.setItem(probe, "1");
    localStorage.removeItem(probe);
    return localStorage;
  } catch {
    if (!fallback) fallback = memoryAdapter();
    return fallback;
  }
}

export function loadJSON<T>(
  name: string,
  fallbackValue: T,
  adapter: StorageAdapter = defaultAdapter(),
): T {
  try {
    const raw = adapter.getItem(keyFor(name));
    if (!raw) return fallbackValue;

    const parsed = JSON.parse(raw) as Envelope<T> | T;
    if (parsed && typeof parsed === "object" && "v" in (parsed as Envelope<T>)) {
      const envelope = parsed as Envelope<T>;
      if (envelope.v !== STORAGE_VERSION) return fallbackValue;
      return envelope.data;
    }
    // Unversioned data from an earlier prototype: ignore it rather than guess.
    return fallbackValue;
  } catch {
    return fallbackValue;
  }
}

export function saveJSON<T>(
  name: string,
  data: T,
  adapter: StorageAdapter = defaultAdapter(),
): boolean {
  try {
    const envelope: Envelope<T> = { v: STORAGE_VERSION, data };
    adapter.setItem(keyFor(name), JSON.stringify(envelope));
    return true;
  } catch {
    // Quota exceeded or storage disabled mid-session.
    return false;
  }
}

export function removeKey(
  name: string,
  adapter: StorageAdapter = defaultAdapter(),
): void {
  try {
    adapter.removeItem(keyFor(name));
  } catch {
    /* nothing we can do, and nothing worth crashing over */
  }
}
