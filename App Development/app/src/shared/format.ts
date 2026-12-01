/** Small formatting helpers shared by the four apps. */

export const DAY_MS = 24 * 60 * 60 * 1000;

/** Local date as YYYY-MM-DD, without the UTC shift toISOString would add. */
export function toDayKey(date: Date = new Date()): string {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

export function fromDayKey(key: string): Date {
  const [year, month, day] = key.split("-").map(Number);
  return new Date(year, (month ?? 1) - 1, day ?? 1);
}

export function addDays(date: Date, days: number): Date {
  const copy = new Date(date);
  copy.setDate(copy.getDate() + days);
  return copy;
}

export function isSameDay(a: Date, b: Date): boolean {
  return toDayKey(a) === toDayKey(b);
}

export function shortDate(key: string): string {
  try {
    return fromDayKey(key).toLocaleDateString(undefined, {
      day: "numeric",
      month: "short",
    });
  } catch {
    return key;
  }
}

export function weekdayShort(key: string): string {
  try {
    return fromDayKey(key).toLocaleDateString(undefined, { weekday: "short" });
  } catch {
    return "";
  }
}

export function pluralise(count: number, singular: string, plural = `${singular}s`): string {
  return `${count} ${count === 1 ? singular : plural}`;
}

export function percent(value: number, total: number): number {
  if (total <= 0) return 0;
  return Math.min(100, Math.max(0, Math.round((value / total) * 100)));
}

export function clamp(value: number, min: number, max: number): number {
  return Math.min(max, Math.max(min, value));
}

/** Stable id without pulling in a uuid dependency. */
export function newId(prefix = "id"): string {
  const random = Math.random().toString(36).slice(2, 8);
  return `${prefix}_${Date.now().toString(36)}_${random}`;
}
