import { afterEach, describe, expect, it, vi } from "vitest";
import { fetchJson } from "./api";

function jsonResponse(body: unknown, ok = true, status = 200) {
  return {
    ok,
    status,
    json: async () => body,
  } as unknown as Response;
}

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("fetchJson", () => {
  it("returns parsed data on success", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(jsonResponse({ hello: "world" })));
    const result = await fetchJson<{ hello: string }>("https://example.test");
    expect(result).toEqual({ ok: true, data: { hello: "world" } });
  });

  it("reports a non-2xx response", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(jsonResponse({}, false, 404)));
    const result = await fetchJson("https://example.test");
    expect(result).toEqual({ ok: false, error: "HTTP 404" });
  });

  it("reports invalid JSON instead of throwing", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        status: 200,
        json: async () => {
          throw new SyntaxError("Unexpected token <");
        },
      } as unknown as Response),
    );
    const result = await fetchJson("https://example.test");
    expect(result.ok).toBe(false);
    if (!result.ok) expect(result.error).toContain("Unexpected token");
  });

  it("reports network failures", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new Error("offline")));
    const result = await fetchJson("https://example.test");
    expect(result).toEqual({ ok: false, error: "offline" });
  });

  it("times out instead of hanging", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockImplementation(
        (_url: string, init: RequestInit) =>
          new Promise((_resolve, reject) => {
            init.signal?.addEventListener("abort", () => {
              const error = new Error("aborted");
              error.name = "AbortError";
              reject(error);
            });
          }),
      ),
    );

    const result = await fetchJson("https://example.test", { timeoutMs: 5 });
    expect(result).toEqual({ ok: false, error: "Request timed out" });
  });

  it("forwards an external abort signal", async () => {
    const controller = new AbortController();
    vi.stubGlobal(
      "fetch",
      vi.fn().mockImplementation(
        (_url: string, init: RequestInit) =>
          new Promise((_resolve, reject) => {
            init.signal?.addEventListener("abort", () => {
              const error = new Error("aborted");
              error.name = "AbortError";
              reject(error);
            });
          }),
      ),
    );

    const promise = fetchJson("https://example.test", { signal: controller.signal });
    controller.abort();
    const result = await promise;
    expect(result.ok).toBe(false);
  });

  it("sends an Accept header", async () => {
    const spy = vi.fn().mockResolvedValue(jsonResponse({}));
    vi.stubGlobal("fetch", spy);
    await fetchJson("https://example.test");
    expect(spy).toHaveBeenCalledWith(
      "https://example.test",
      expect.objectContaining({ headers: { Accept: "application/json" } }),
    );
  });
});
