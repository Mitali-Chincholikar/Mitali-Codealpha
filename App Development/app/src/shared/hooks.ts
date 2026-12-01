import { useCallback, useEffect, useState } from "react";
import { loadJSON, saveJSON } from "./storage";

/** useState that survives a reload, backed by versioned localStorage. */
export function useStoredState<T>(
  name: string,
  initial: T,
): [T, (next: T | ((previous: T) => T)) => void] {
  const [value, setValue] = useState<T>(() => loadJSON<T>(name, initial));

  const update = useCallback(
    (next: T | ((previous: T) => T)) => {
      setValue((previous) => {
        const resolved =
          typeof next === "function" ? (next as (p: T) => T)(previous) : next;
        saveJSON(name, resolved);
        return resolved;
      });
    },
    [name],
  );

  return [value, update];
}

/** Current hash route, e.g. "#/fitness" -> "/fitness". */
export function useHashRoute(): [string, (route: string) => void] {
  const read = () => (typeof window === "undefined" ? "/" : window.location.hash.replace(/^#/, "") || "/");
  const [route, setRoute] = useState<string>(read);

  useEffect(() => {
    const onChange = () => setRoute(read());
    window.addEventListener("hashchange", onChange);
    return () => window.removeEventListener("hashchange", onChange);
  }, []);

  const navigate = useCallback((next: string) => {
    window.location.hash = next.startsWith("/") ? next : `/${next}`;
  }, []);

  return [route, navigate];
}

/** True when the browser reports a connection. */
export function useOnline(): boolean {
  const [online, setOnline] = useState(() =>
    typeof navigator === "undefined" ? true : navigator.onLine,
  );

  useEffect(() => {
    const up = () => setOnline(true);
    const down = () => setOnline(false);
    window.addEventListener("online", up);
    window.addEventListener("offline", down);
    return () => {
      window.removeEventListener("online", up);
      window.removeEventListener("offline", down);
    };
  }, []);

  return online;
}

export type Theme = "light" | "dark";

/** Colour scheme: explicit choice, otherwise whatever the OS prefers. */
export function useTheme(): [Theme, () => void] {
  const [theme, setTheme] = useStoredState<Theme | null>("theme", null);

  const resolved: Theme =
    theme ??
    (typeof window !== "undefined" &&
    window.matchMedia?.("(prefers-color-scheme: light)").matches
      ? "light"
      : "dark");

  useEffect(() => {
    document.documentElement.dataset.theme = resolved;
  }, [resolved]);

  const toggle = useCallback(() => {
    setTheme(resolved === "dark" ? "light" : "dark");
  }, [resolved, setTheme]);

  return [resolved, toggle];
}

/** Speak text out loud, when the browser supports it. Returns false if not. */
export function speak(text: string, lang = "en-US"): boolean {
  if (typeof window === "undefined" || !("speechSynthesis" in window)) return false;
  try {
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = lang;
    utterance.rate = 0.9;
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(utterance);
    return true;
  } catch {
    return false;
  }
}
