import { describe, expect, it } from "vitest";
import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import FlashcardsApp from "./FlashcardsApp";
import { SAMPLE_CARDS } from "./logic";

describe("FlashcardsApp", () => {
  it("shows the deck summary on load", () => {
    render(<FlashcardsApp />);
    expect(screen.getByText("Due now")).toBeInTheDocument();
    // Several stats legitimately show the same number, so read the pair.
    const total = screen.getByText("Total").nextElementSibling as HTMLElement;
    expect(total).toHaveTextContent(String(SAMPLE_CARDS.length));
  });

  it("reveals the answer when asked", async () => {
    const user = userEvent.setup();
    render(<FlashcardsApp />);

    expect(screen.getByText(SAMPLE_CARDS[0][0])).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: /show answer/i }));
    expect(screen.getByText(SAMPLE_CARDS[0][1])).toBeInTheDocument();
  });

  it("moves to the next card after grading", async () => {
    const user = userEvent.setup();
    render(<FlashcardsApp />);

    await user.click(screen.getByRole("button", { name: /show answer/i }));
    await user.click(screen.getByRole("button", { name: /^good/i }));

    // The graded card is scheduled into the future, so the next one shows.
    expect(screen.getByText(SAMPLE_CARDS[1][0])).toBeInTheDocument();
    expect(screen.queryByText(SAMPLE_CARDS[0][0])).not.toBeInTheDocument();
  });

  it("adds a card and reports it", async () => {
    const user = userEvent.setup();
    render(<FlashcardsApp />);

    await user.click(screen.getByRole("button", { name: /manage cards/i }));
    await user.type(screen.getByLabelText("Question"), "What is 2 + 2?");
    await user.type(screen.getByLabelText("Answer"), "4");
    await user.click(screen.getByRole("button", { name: /add card/i }));

    expect(await screen.findByText("Card added")).toBeInTheDocument();
    expect(screen.getByText("What is 2 + 2?")).toBeInTheDocument();
  });

  it("refuses an incomplete card and says why", async () => {
    const user = userEvent.setup();
    render(<FlashcardsApp />);

    await user.click(screen.getByRole("button", { name: /manage cards/i }));
    await user.type(screen.getByLabelText("Question"), "Only a question");
    await user.click(screen.getByRole("button", { name: /add card/i }));

    expect(await screen.findByRole("alert")).toHaveTextContent(/answer side is empty/i);
  });

  it("deletes a card", async () => {
    const user = userEvent.setup();
    render(<FlashcardsApp />);

    await user.click(screen.getByRole("button", { name: /manage cards/i }));
    const list = screen.getByRole("list");
    expect(within(list).getAllByRole("listitem")).toHaveLength(SAMPLE_CARDS.length);

    await user.click(
      screen.getByRole("button", { name: new RegExp(`delete card: ${SAMPLE_CARDS[0][0]}`, "i") }),
    );
    expect(within(screen.getByRole("list")).getAllByRole("listitem")).toHaveLength(
      SAMPLE_CARDS.length - 1,
    );
  });

  it("persists the deck to localStorage", async () => {
    const user = userEvent.setup();
    const { unmount } = render(<FlashcardsApp />);

    await user.click(screen.getByRole("button", { name: /manage cards/i }));
    await user.type(screen.getByLabelText("Question"), "Persisted?");
    await user.type(screen.getByLabelText("Answer"), "Yes");
    await user.click(screen.getByRole("button", { name: /add card/i }));
    unmount();

    render(<FlashcardsApp />);
    await user.click(screen.getByRole("button", { name: /manage cards/i }));
    expect(screen.getByText("Persisted?")).toBeInTheDocument();
  });
});
