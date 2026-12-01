import { describe, expect, it } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import FitnessApp from "./FitnessApp";

describe("FitnessApp", () => {
  it("starts with every goal at zero", () => {
    render(<FitnessApp />);
    expect(screen.getByText(/Steps — 0 \/ 8000 steps/)).toBeInTheDocument();
    expect(screen.getByText(/Water — 0 \/ 8 glasses/)).toBeInTheDocument();
    expect(screen.getByText(/Workout — 0 \/ 30 minutes/)).toBeInTheDocument();
  });

  it("lets a goal be changed and applies it to the bar", async () => {
    const user = userEvent.setup();
    render(<FitnessApp />);

    const goal = screen.getByLabelText(/Steps \(steps\)/i);
    // A controlled number input: set the whole value at once rather than
    // retyping digit by digit, which would round-trip through each render.
    fireEvent.change(goal, { target: { value: "10000" } });

    expect(screen.getByText(/Steps — 0 \/ 10000 steps/)).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "+500 steps" }));
    expect(screen.getByText("5%")).toBeInTheDocument(); // 500/10000
  });

  it("quick-adds a glass of water", async () => {
    const user = userEvent.setup();
    render(<FitnessApp />);

    await user.click(screen.getByRole("button", { name: "+1 glass" }));

    expect(screen.getByText(/Water — 1 \/ 8 glasses/)).toBeInTheDocument();
    expect(screen.getByText("13%")).toBeInTheDocument(); // 1/8 rounded
  });

  it("quick-adds steps and updates the percentage", async () => {
    const user = userEvent.setup();
    render(<FitnessApp />);

    await user.click(screen.getByRole("button", { name: "+500 steps" }));
    expect(screen.getByText(/Steps — 500 \/ 8000 steps/)).toBeInTheDocument();
    expect(screen.getByText("6%")).toBeInTheDocument();
  });

  it("logs a custom entry and lists it", async () => {
    const user = userEvent.setup();
    render(<FitnessApp />);

    await user.selectOptions(screen.getByLabelText("Activity"), "workout");
    await user.type(screen.getByLabelText("Amount"), "45");
    await user.click(screen.getByRole("button", { name: /log it/i }));

    expect(screen.getByText(/Workout — 45 \/ 30 minutes/)).toBeInTheDocument();
    expect(screen.getByText("Workout · 45 minutes")).toBeInTheDocument();
    expect(screen.getByText("Today's log (1)")).toBeInTheDocument();
  });

  it("disables the submit button without an amount", () => {
    render(<FitnessApp />);
    expect(screen.getByRole("button", { name: /log it/i })).toBeDisabled();
  });

  it("deletes an entry", async () => {
    const user = userEvent.setup();
    render(<FitnessApp />);

    await user.click(screen.getByRole("button", { name: "+10 min" }));
    expect(screen.getByText("Today's log (1)")).toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: /delete workout entry of 10/i }));
    expect(screen.getByText("Today's log (0)")).toBeInTheDocument();
  });

  it("shows a seven-bar week chart", () => {
    render(<FitnessApp />);
    const chart = screen.getByRole("img", { name: /steps for the last seven days/i });
    expect(chart.children).toHaveLength(7);
  });

  it("keeps entries in localStorage across a remount", async () => {
    const user = userEvent.setup();
    const { unmount } = render(<FitnessApp />);
    await user.click(screen.getByRole("button", { name: "+1 glass" }));
    unmount();

    render(<FitnessApp />);
    expect(screen.getByText(/Water — 1 \/ 8 glasses/)).toBeInTheDocument();
  });
});
