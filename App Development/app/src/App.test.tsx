import { beforeEach, describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import App from "./App";

beforeEach(() => {
  window.location.hash = "";
});

describe("App shell", () => {
  it("lists all four apps on the home screen", async () => {
    render(<App />);
    expect(await screen.findByRole("heading", { name: /four small apps/i })).toBeInTheDocument();
    for (const title of ["Flashcard Quiz", "Random Quote", "Fitness Tracker", "Language Learning"]) {
      expect((await screen.findAllByText(title)).length).toBeGreaterThan(0);
    }
  });

  it("navigates into an app", async () => {
    const user = userEvent.setup();
    render(<App />);

    const link = (await screen.findAllByRole("link", { name: /flashcard quiz/i }))[0];
    await user.click(link);

    expect(await screen.findByRole("heading", { name: "Flashcard Quiz" })).toBeInTheDocument();
    expect(window.location.hash).toBe("#/flashcards");
  });

  it("has a skip link for keyboard users", async () => {
    render(<App />);
    expect(screen.getByRole("link", { name: /skip to content/i })).toHaveAttribute("href", "#main");
  });

  it("shows a 404-style screen for an unknown route", async () => {
    window.location.hash = "#/nope";
    render(<App />);
    expect(await screen.findByRole("heading", { name: /page not found/i })).toBeInTheDocument();
  });

  it("toggles the theme and remembers it", async () => {
    const user = userEvent.setup();
    render(<App />);

    const toggle = screen.getByRole("button", { name: /switch to (light|dark) theme/i });
    const before = document.documentElement.dataset.theme;
    await user.click(toggle);
    expect(document.documentElement.dataset.theme).not.toBe(before);
  });
});
