import { useEffect, useMemo, useRef, useState } from "react";
import { useStoredState } from "../../shared/hooks";
import { humaniseInterval, type Grade } from "../../shared/srs";
import { PlusIcon, TrashIcon } from "../../shared/icons";
import {
  addCard,
  deleteCard,
  dueCards,
  gradeCard,
  seedCards,
  stats,
  updateCard,
  validateCard,
  type Flashcard,
} from "./logic";

type Mode = "study" | "manage";

export default function FlashcardsApp() {
  const [cards, setCards] = useStoredState<Flashcard[]>("flashcards", seedCards());
  const [mode, setMode] = useState<Mode>("study");
  const [flipped, setFlipped] = useState(false);
  const [front, setFront] = useState("");
  const [back, setBack] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [toast, setToast] = useState<string | null>(null);

  const now = Date.now();
  const queue = useMemo(() => dueCards(cards, now), [cards, now]);
  const summary = useMemo(() => stats(cards, now), [cards, now]);
  const current = queue[0] ?? null;

  const frontInput = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (!toast) return;
    const timer = setTimeout(() => setToast(null), 2200);
    return () => clearTimeout(timer);
  }, [toast]);

  function handleAdd(event: React.FormEvent) {
    event.preventDefault();
    const problem = validateCard(front, back);
    if (problem) {
      setError(problem);
      return;
    }
    setCards((previous) => addCard(previous, front, back));
    setFront("");
    setBack("");
    setError(null);
    setToast("Card added");
    frontInput.current?.focus();
  }

  function handleGrade(grade: Grade) {
    if (!current) return;
    setCards((previous) => gradeCard(previous, current.id, grade));
    setFlipped(false);
  }

  function handleDelete(id: string) {
    setCards((previous) => deleteCard(previous, id));
    setToast("Card deleted");
  }

  function handleSaveEdit(id: string) {
    const card = cards.find((item) => item.id === id);
    if (!card) return;
    const problem = validateCard(card.front, card.back);
    if (problem) {
      setError(problem);
      return;
    }
    setError(null);
    setEditingId(null);
    setToast("Card updated");
  }

  // Keyboard: space flips, 1-3 grade. Ignored while typing in a field.
  useEffect(() => {
    function onKey(event: KeyboardEvent) {
      const target = event.target as HTMLElement | null;
      if (target && ["INPUT", "TEXTAREA", "SELECT"].includes(target.tagName)) return;
      if (mode !== "study" || !current) return;

      if (event.code === "Space") {
        event.preventDefault();
        setFlipped((value) => !value);
      } else if (flipped && ["1", "2", "3"].includes(event.key)) {
        handleGrade((Number(event.key) - 1) as Grade);
      }
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [mode, current, flipped]);

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Flashcard Quiz</h1>
          <p>Task 1 · study with spaced repetition, not re-reading.</p>
        </div>
      </div>

      <div className="btn-row" style={{ marginBottom: 16 }}>
        <button
          className={mode === "study" ? "btn btn-primary" : "btn"}
          onClick={() => setMode("study")}
          aria-pressed={mode === "study"}
        >
          Study
        </button>
        <button
          className={mode === "manage" ? "btn btn-primary" : "btn"}
          onClick={() => setMode("manage")}
          aria-pressed={mode === "manage"}
        >
          Manage cards ({summary.total})
        </button>
      </div>

      <div className="card">
        <h2 className="card-title">Your deck</h2>
        <div className="stat-row">
          <div className="stat">
            <dt>Due now</dt>
            <dd>{summary.due}</dd>
          </div>
          <div className="stat">
            <dt>Learning</dt>
            <dd>{summary.learning}</dd>
          </div>
          <div className="stat">
            <dt>Known</dt>
            <dd>{summary.known}</dd>
          </div>
          <div className="stat">
            <dt>Total</dt>
            <dd>{summary.total}</dd>
          </div>
        </div>
      </div>

      {mode === "study" && (
        <div className="card">
          {current ? (
            <>
              <h2 className="card-title">Card {summary.due > 0 ? `· ${summary.due} due` : ""}</h2>
              <div className="flashcard-stage">
                <div
                  className={`flashcard${flipped ? " is-flipped" : ""}`}
                  onClick={() => setFlipped((value) => !value)}
                  role="button"
                  tabIndex={0}
                  aria-label={flipped ? "Show the question" : "Show the answer"}
                  onKeyDown={(event) => {
                    if (event.key === "Enter") setFlipped((value) => !value);
                  }}
                >
                  <div className="flashcard-face">
                    <span className="muted small">Question</span>
                    <span className="flashcard-question">{current.front}</span>
                    <span className="muted small">Click or press space to reveal</span>
                  </div>
                  <div className="flashcard-face is-back">
                    <span className="muted small">Answer</span>
                    <span className="flashcard-answer">{current.back}</span>
                  </div>
                </div>
              </div>

              {flipped ? (
                <div className="btn-row">
                  <button className="btn" onClick={() => handleGrade(0)}>
                    Again · 10 min
                  </button>
                  <button className="btn btn-primary" onClick={() => handleGrade(1)}>
                    Good · {humaniseInterval({ ...current.schedule, intervalDays: 1 })}
                  </button>
                  <button className="btn" onClick={() => handleGrade(2)}>
                    Easy · longer
                  </button>
                </div>
              ) : (
                <button className="btn btn-primary" onClick={() => setFlipped(true)}>
                  Show answer
                </button>
              )}

              <p className="small muted" style={{ marginTop: 12, marginBottom: 0 }}>
                Shortcuts: space to flip, 1 / 2 / 3 to grade.
              </p>
            </>
          ) : (
            <div className="empty-state">
              <h2>Nothing due right now</h2>
              <p>
                {summary.total === 0
                  ? "Your deck is empty — add a card below."
                  : "Come back later, or add a new card to keep going."}
              </p>
            </div>
          )}
        </div>
      )}

      {mode === "manage" && (
        <>
          <div className="card">
            <h2 className="card-title">Add a card</h2>
            <form onSubmit={handleAdd}>
              <div className="form-row">
                <div className="field">
                  <label htmlFor="front">Question</label>
                  <input
                    id="front"
                    ref={frontInput}
                    type="text"
                    value={front}
                    onChange={(event) => setFront(event.target.value)}
                    placeholder="What does HTTP stand for?"
                  />
                </div>
                <div className="field">
                  <label htmlFor="back">Answer</label>
                  <input
                    id="back"
                    type="text"
                    value={back}
                    onChange={(event) => setBack(event.target.value)}
                    placeholder="HyperText Transfer Protocol"
                  />
                </div>
                <button className="btn btn-primary" type="submit">
                  <PlusIcon /> Add card
                </button>
              </div>
              {error && (
                <p role="alert" className="small" style={{ color: "var(--danger)", marginTop: 10 }}>
                  {error}
                </p>
              )}
            </form>
          </div>

          <div className="card">
            <h2 className="card-title">All cards ({cards.length})</h2>
            {cards.length === 0 ? (
              <p className="muted">No cards yet — add your first one above.</p>
            ) : (
              <ul className="log-list">
                {cards.map((card) => (
                  <li className="log-row" key={card.id}>
                    {editingId === card.id ? (
                      <>
                        <input
                          type="text"
                          aria-label="Question"
                          value={card.front}
                          onChange={(event) =>
                            setCards((previous) =>
                              updateCard(previous, card.id, { front: event.target.value }),
                            )
                          }
                        />
                        <input
                          type="text"
                          aria-label="Answer"
                          value={card.back}
                          onChange={(event) =>
                            setCards((previous) =>
                              updateCard(previous, card.id, { back: event.target.value }),
                            )
                          }
                        />
                        <button className="btn btn-primary" onClick={() => handleSaveEdit(card.id)}>
                          Save
                        </button>
                      </>
                    ) : (
                      <>
                        <span style={{ flex: 1 }}>
                          <strong>{card.front}</strong>
                          <br />
                          <span className="muted small">{card.back}</span>
                        </span>
                        <button className="btn btn-ghost" onClick={() => setEditingId(card.id)}>
                          Edit
                        </button>
                        <button
                          className="btn btn-danger btn-icon"
                          onClick={() => handleDelete(card.id)}
                          aria-label={`Delete card: ${card.front}`}
                        >
                          <TrashIcon />
                        </button>
                      </>
                    )}
                  </li>
                ))}
              </ul>
            )}
          </div>
        </>
      )}

      {toast && (
        <div className="toast" role="status">
          {toast}
        </div>
      )}
    </>
  );
}
