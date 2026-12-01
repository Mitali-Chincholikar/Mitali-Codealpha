import { describe, expect, it } from "vitest";
import {
  STORAGE_VERSION,
  defaultAdapter,
  keyFor,
  loadJSON,
  removeKey,
  saveJSON,
  type StorageAdapter,
} from "./storage";

function memoryAdapter(): StorageAdapter & { dump: Map<string, string> } {
  const dump = new Map<string, string>();
  return {
    dump,
    getItem: (key) => (dump.has(key) ? (dump.get(key) as string) : null),
    setItem: (key, value) => void dump.set(key, value),
    removeItem: (key) => void dump.delete(key),
  };
}

describe("saveJSON / loadJSON", () => {
  it("round-trips a value", () => {
    const adapter = memoryAdapter();
    saveJSON("deck", [{ id: "1" }], adapter);
    expect(loadJSON("deck", [], adapter)).toEqual([{ id: "1" }]);
  });

  it("stores a version envelope", () => {
    const adapter = memoryAdapter();
    saveJSON("theme", "dark", adapter);
    const raw = adapter.dump.get(keyFor("theme"));
    expect(JSON.parse(raw as string)).toEqual({ v: STORAGE_VERSION, data: "dark" });
  });

  it("returns the fallback for a missing key", () => {
    expect(loadJSON("nope", "fallback", memoryAdapter())).toBe("fallback");
  });

  it("returns the fallback for corrupt JSON", () => {
    const adapter = memoryAdapter();
    adapter.setItem(keyFor("broken"), "{not json");
    expect(loadJSON("broken", 42, adapter)).toBe(42);
  });

  it("ignores data written by a different version", () => {
    const adapter = memoryAdapter();
    adapter.setItem(keyFor("old"), JSON.stringify({ v: STORAGE_VERSION + 1, data: "x" }));
    expect(loadJSON("old", "default", adapter)).toBe("default");
  });

  it("ignores unversioned legacy data", () => {
    const adapter = memoryAdapter();
    adapter.setItem(keyFor("legacy"), JSON.stringify({ some: "old shape" }));
    expect(loadJSON("legacy", null, adapter)).toBeNull();
  });

  it("reports a failed write instead of throwing", () => {
    const broken: StorageAdapter = {
      getItem: () => null,
      setItem: () => {
        throw new Error("QuotaExceededError");
      },
      removeItem: () => undefined,
    };
    expect(saveJSON("x", 1, broken)).toBe(false);
  });
});

describe("removeKey", () => {
  it("deletes the key", () => {
    const adapter = memoryAdapter();
    saveJSON("temp", 1, adapter);
    removeKey("temp", adapter);
    expect(adapter.getItem(keyFor("temp"))).toBeNull();
  });

  it("does not throw when removal fails", () => {
    const broken: StorageAdapter = {
      getItem: () => null,
      setItem: () => undefined,
      removeItem: () => {
        throw new Error("nope");
      },
    };
    expect(() => removeKey("x", broken)).not.toThrow();
  });
});

describe("defaultAdapter", () => {
  it("works with jsdom's localStorage", () => {
    const adapter = defaultAdapter();
    adapter.setItem("probe", "1");
    expect(adapter.getItem("probe")).toBe("1");
    adapter.removeItem("probe");
    expect(adapter.getItem("probe")).toBeNull();
  });
});
