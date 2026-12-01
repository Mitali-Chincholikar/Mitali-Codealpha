import { afterEach, describe, expect, it, vi } from "vitest";
import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import LanguageApp from "./LanguageApp";
import { LANGUAGES } from "./logic";

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("LanguageApp", () => {
  it("opens on Spanish with the first word", () => {
    render(<LanguageApp />);
    expect(screen.getByText("hola")).toBeInTheDocument();
    expect(screen.getByText("0/12 seen · 0 learned")).toBeInTheDocument();
  });

  it("reveals the meaning", async () => {
    const user = userEvent.setup();
    render(<LanguageApp />);

    await user.click(screen.getByRole("button", { name: /show meaning/i }));
    expect(screen.getByText("hello")).toBeInTheDocument();
    expect(screen.getByText(/¡Hola! ¿Cómo estás\?/)).toBeInTheDocument();
  });

  it("moves to the next word after grading", async () => {
    const user = userEvent.setup();
    render(<LanguageApp />);

    await user.click(screen.getByRole("button", { name: /show meaning/i }));
    await user.click(screen.getByRole("button", { name: /^got it$/i }));

    expect(screen.getByText("gracias")).toBeInTheDocument();
    // "seen" count went up on screen, but the bar is the real signal.
    expect(screen.getByRole("progressbar", { name: /spanish progress/i })).toHaveAttribute(
      "aria-valuenow",
      "8",
    );
  });

  it("offers both categories and narrows practice to phrases", async () => {
    const user = userEvent.setup();
    render(<LanguageApp />);

    await user.click(screen.getByRole("button", { name: /^phrases$/i }));

    const shown = document.querySelector(".word")?.textContent ?? "";
    const phrases = LANGUAGES.es.words
      .filter((item) => item.category === "phrases")
      .map((item) => item.term);

    expect(phrases).toContain(shown);
    expect(screen.queryByText("hola")).not.toBeInTheDocument();
  });

  it("runs a quiz, marks it, and shows a score", async () => {
    const user = userEvent.setup();
    render(<LanguageApp />);

    await user.click(screen.getByRole("button", { name: /^quiz$/i }));
    await user.click(screen.getByRole("button", { name: /start quiz/i }));

    for (let index = 0; index < 6; index += 1) {
      const term = document.querySelector(".word")?.textContent ?? "";
      const word = LANGUAGES.es.words.find((item) => item.term === term);
      expect(word).toBeDefined();

      const choices = within(screen.getByRole("group", { name: /answer choices/i }));
      await user.click(choices.getByRole("button", { name: word!.translation }));
      expect(screen.getByText(/^correct\.$/i)).toBeInTheDocument();

      await user.click(
        screen.getByRole("button", { name: index === 5 ? /see score/i : /next question/i }),
      );
    }

    expect(screen.getByText(/100% — 6 of 6/)).toBeInTheDocument();
    // Six correct answers advance the shared schedule, so progress moves.
    expect(screen.getByRole("progressbar", { name: /spanish progress/i })).not.toHaveAttribute(
      "aria-valuenow",
      "0",
    );
  });

  it("reports a wrong answer and keeps the quiz going", async () => {
    const user = userEvent.setup();
    render(<LanguageApp />);

    await user.click(screen.getByRole("button", { name: /^quiz$/i }));
    await user.click(screen.getByRole("button", { name: /start quiz/i }));

    const term = document.querySelector(".word")?.textContent ?? "";
    const word = LANGUAGES.es.words.find((item) => item.term === term);
    const wrong = wordsWithTranslation()
      .filter((item) => item.translation !== word!.translation)
      .map((item) => item.translation)
      .find((translation) =>
        within(screen.getByRole("group", { name: /answer choices/i }))
          .queryAllByRole("button")
          .some((button) => button.textContent === translation),
      );

    const choices = within(screen.getByRole("group", { name: /answer choices/i }));
    await user.click(choices.getByRole("button", { name: wrong! }));

    expect(screen.getByText(/not quite — it means/i)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /next question/i })).toBeEnabled();
  });

  it("switches language", async () => {
    const user = userEvent.setup();
    render(<LanguageApp />);

    await user.click(screen.getByRole("button", { name: /french/i }));
    expect(screen.getByText("bonjour")).toBeInTheDocument();
  });

  it("speaks the word when the browser supports it", async () => {
    const speak = vi.fn();
    Object.defineProperty(window, "speechSynthesis", {
      configurable: true,
      value: { speak, cancel: vi.fn() },
    });

    const user = userEvent.setup();
    render(<LanguageApp />);
    await user.click(screen.getByRole("button", { name: /pronounce/i }));

    expect(speak).toHaveBeenCalled();
  });

  it("translates a word through the API", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        status: 200,
        json: async () => ({ responseData: { translatedText: "biblioteca" } }),
      } as unknown as Response),
    );

    const user = userEvent.setup();
    render(<LanguageApp />);

    await user.type(screen.getByLabelText(/english word/i), "library");
    await user.click(screen.getByRole("button", { name: /translate to spanish/i }));

    expect(await screen.findByText(/library → biblioteca/)).toBeInTheDocument();
  });

  it("reports a failed lookup instead of crashing", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new Error("offline")));

    const user = userEvent.setup();
    render(<LanguageApp />);

    await user.type(screen.getByLabelText(/english word/i), "library");
    await user.click(screen.getByRole("button", { name: /translate to spanish/i }));

    expect(await screen.findByText(/couldn't reach the translation service/i)).toBeInTheDocument();
  });
});

/** Every translation the Spanish deck can offer as a distractor. */
function wordsWithTranslation() {
  return LANGUAGES.es.words;
}
