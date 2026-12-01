import { afterEach, describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import QuotesApp from "./QuotesApp";
import { OFFLINE_QUOTES } from "./logic";

function respondWith(body: unknown, ok = true, status = 200) {
  vi.stubGlobal(
    "fetch",
    vi.fn().mockResolvedValue({ ok, status, json: async () => body } as unknown as Response),
  );
}

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("QuotesApp", () => {
  it("starts with a bundled quote, not an empty screen", () => {
    render(<QuotesApp />);
    // Which bundled quote is chosen is random on purpose.
    const shown = OFFLINE_QUOTES.some((quote) => screen.queryByText(quote.text));
    expect(shown).toBe(true);
    expect(screen.getByText("Saved")).toBeInTheDocument();
  });

  it("shows a live quote from the API", async () => {
    respondWith([{ q: "Live quote text", a: "API Author" }]);
    const user = userEvent.setup();
    render(<QuotesApp />);

    await user.click(screen.getByRole("button", { name: /new quote/i }));

    expect(await screen.findByText("Live quote text")).toBeInTheDocument();
    expect(screen.getByText(/API Author/)).toBeInTheDocument();
    expect(screen.getByText("Live")).toBeInTheDocument();
  });

  it("falls back to a saved quote when the API fails", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new Error("offline")));
    const user = userEvent.setup();
    render(<QuotesApp />);

    await user.click(screen.getByRole("button", { name: /new quote/i }));

    expect(await screen.findByRole("status")).toHaveTextContent(/saved one/i);
    expect(screen.getByText("Saved")).toBeInTheDocument();
  });

  it("falls back when the API returns junk", async () => {
    respondWith({ unexpected: true });
    const user = userEvent.setup();
    render(<QuotesApp />);

    await user.click(screen.getByRole("button", { name: /new quote/i }));
    expect(await screen.findByRole("status")).toHaveTextContent(/unexpected/i);
  });

  it("saves and removes a favourite", async () => {
    const user = userEvent.setup();
    render(<QuotesApp />);

    expect(screen.getByText("Favourites (0)")).toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: /^save$/i }));
    expect(screen.getByText("Favourites (1)")).toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: /remove favourite/i }));
    expect(screen.getByText("Favourites (0)")).toBeInTheDocument();
  });

  it("copies the quote to the clipboard", async () => {
    const user = userEvent.setup();
    // userEvent installs its own clipboard stub, so spy on whatever is there
    // rather than assuming it is already a mock.
    const writeText = vi.spyOn(navigator.clipboard, "writeText");
    render(<QuotesApp />);

    await user.click(screen.getByRole("button", { name: /copy/i }));

    expect(writeText).toHaveBeenCalledTimes(1);
    expect(writeText.mock.calls[0][0]).toContain("—");
    expect(await screen.findByRole("status")).toHaveTextContent(/copied/i);
  });
});
