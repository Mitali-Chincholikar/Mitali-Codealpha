import { useCallback, useEffect, useMemo, useState } from "react";
import { useOnline, useStoredState, speak } from "../../shared/hooks";
import { fetchJson } from "../../shared/api";
import { percent } from "../../shared/format";
import { scheduleAfter, type Grade } from "../../shared/srs";
import { SpeakerIcon } from "../../shared/icons";
import {
  CATEGORY_LABELS,
  LANGUAGES,
  categoriesFor,
  languageCodes,
  nextWord,
  parseTranslation,
  resetLanguage,
  statsFor,
  translateUrl,
  type Category,
  type Progress,
} from "./logic";
import {
  applyQuizResults,
  buildQuiz,
  scoreQuiz,
  type QuizQuestion,
  type QuizResult,
  type QuizScore,
} from "./quiz";

export default function LanguageApp() {
  const online = useOnline();
  const [code, setCode] = useStoredState<string>("language.current", "es");
  const [progress, setProgress] = useStoredState<Progress>("language.progress", {});
  const [revealed, setRevealed] = useState(false);
  const [lookup, setLookup] = useState("");
  const [lookupResult, setLookupResult] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [mode, setMode] = useState<"practice" | "quiz">("practice");
  const [category, setCategory] = useState<Category | "all">("all");
  const [questions, setQuestions] = useState<QuizQuestion[]>([]);
  const [questionIndex, setQuestionIndex] = useState(0);
  const [picked, setPicked] = useState<string | null>(null);
  const [results, setResults] = useState<QuizResult[]>([]);
  const [summary, setSummary] = useState<QuizScore | null>(null);

  const language = LANGUAGES[code] ?? LANGUAGES.es;
  const activeCategory = category === "all" ? undefined : category;
  const categories = useMemo(() => categoriesFor(code), [code]);
  const current = useMemo(
    () => nextWord(code, progress, Date.now(), activeCategory),
    [code, progress, activeCategory],
  );
  const question = questions[questionIndex] ?? null;
  const stats = useMemo(() => statsFor(code, progress), [code, progress]);
  const done = percent(stats.seen, stats.total);

  useEffect(() => {
    if (!notice) return;
    const timer = setTimeout(() => setNotice(null), 2400);
    return () => clearTimeout(timer);
  }, [notice]);

  const grade = useCallback(
    (value: Grade) => {
      if (!current) return;
      setProgress((previous) => ({
        ...previous,
        [current.id]: scheduleAfter(previous[current.id] ?? { ease: 2.5, intervalDays: 0, due: 0, reps: 0, lapses: 0 }, value),
      }));
      setRevealed(false);
    },
    [current, setProgress],
  );

  function resetQuiz() {
    setQuestions([]);
    setQuestionIndex(0);
    setPicked(null);
    setResults([]);
    setSummary(null);
  }

  function startQuiz() {
    setQuestions(buildQuiz(code, { category: activeCategory }));
    setQuestionIndex(0);
    setPicked(null);
    setResults([]);
    setSummary(null);
  }

  function answer(option: string) {
    if (!question || picked !== null) return;
    setPicked(option);
    setResults((previous) => [
      ...previous,
      { wordId: question.wordId, correct: option === question.answer },
    ]);
  }

  function nextQuestion() {
    if (questionIndex + 1 < questions.length) {
      setQuestionIndex((value) => value + 1);
      setPicked(null);
      return;
    }
    if (results.length === 0) return;
    // Quizzes count as practice: the same scheduler decides when a word returns.
    setProgress((previous) => applyQuizResults(previous, results));
    setSummary(scoreQuiz(results));
    setQuestions([]);
    setQuestionIndex(0);
    setPicked(null);
  }

  function handleSpeak() {
    if (!current) return;
    const spoken = speak(current.term, current.speechLang);
    if (!spoken) setNotice("This browser has no speech synthesis.");
  }

  async function handleLookup(event: React.FormEvent) {
    event.preventDefault();
    const text = lookup.trim();
    if (!text) return;

    if (!online) {
      setLookupResult("You're offline — lookup needs a connection. The word drills still work.");
      return;
    }

    setLookupResult("Looking up…");
    const result = await fetchJson<unknown>(translateUrl(text, code), { timeoutMs: 8000 });

    if (!result.ok) {
      setLookupResult(`Couldn't reach the translation service (${result.error}).`);
      return;
    }

    const translated = parseTranslation(result.data);
    setLookupResult(
      translated
        ? `${text} → ${translated}`
        : "No translation came back for that word — try a simpler one.",
    );
  }

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Language Learning</h1>
          <p>Task 4 · vocabulary and phrases, quizzes, pronunciation, spaced repetition.</p>
        </div>
      </div>

      <div className="lang-switch" role="group" aria-label="Choose a language">
        {languageCodes().map((item) => (
          <button
            key={item}
            className="lang-pill"
            aria-pressed={item === code}
            onClick={() => {
              setCode(item);
              setRevealed(false);
              setLookupResult(null);
              setCategory("all");
              resetQuiz();
            }}
          >
            {LANGUAGES[item].name} · {LANGUAGES[item].native}
          </button>
        ))}
      </div>

      <div className="btn-row" role="group" aria-label="Choose a mode" style={{ marginBottom: 12 }}>
        <button
          className="lang-pill"
          aria-pressed={mode === "practice"}
          onClick={() => {
            setMode("practice");
            resetQuiz();
          }}
        >
          Practice
        </button>
        <button
          className="lang-pill"
          aria-pressed={mode === "quiz"}
          onClick={() => {
            setMode("quiz");
            resetQuiz();
          }}
        >
          Quiz
        </button>
      </div>

      {categories.length > 1 && (
        <div className="btn-row" role="group" aria-label="Choose a category" style={{ marginBottom: 16 }}>
          <button
            className="lang-pill"
            aria-pressed={category === "all"}
            onClick={() => {
              setCategory("all");
              resetQuiz();
            }}
          >
            Everything
          </button>
          {categories.map((item) => (
            <button
              key={item}
              className="lang-pill"
              aria-pressed={category === item}
              onClick={() => {
                setCategory(item);
                resetQuiz();
              }}
            >
              {CATEGORY_LABELS[item]}
            </button>
          ))}
        </div>
      )}

      <div className="card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <h2 className="card-title" style={{ margin: 0 }}>
            {language.name} progress
          </h2>
          <span className="badge badge-muted">
            {stats.seen}/{stats.total} seen · {stats.learned} learned
          </span>
        </div>
        <div
          className="bar"
          style={{ marginTop: 12 }}
          role="progressbar"
          aria-valuenow={done}
          aria-valuemin={0}
          aria-valuemax={100}
          aria-label={`${language.name} progress`}
        >
          <span style={{ width: `${done}%` }} />
        </div>
      </div>

      {mode === "practice" && (
      <div className="card">
        {current ? (
          <>
            <p className="muted small" style={{ marginBottom: 6 }}>
              {revealed ? "Translation" : "What does this mean?"}
            </p>
            <p className="word">{current.term}</p>
            <p className="phonetic">{current.phonetic}</p>

            <div className="btn-row" style={{ marginBottom: 14 }}>
              <button className="btn" onClick={handleSpeak}>
                <SpeakerIcon /> Pronounce
              </button>
              {!revealed && (
                <button className="btn btn-primary" onClick={() => setRevealed(true)}>
                  Show meaning
                </button>
              )}
            </div>

            {revealed && (
              <>
                <p style={{ fontSize: "1.1rem", marginBottom: 4 }}>
                  <strong>{current.translation}</strong>
                </p>
                <p className="muted small" style={{ marginBottom: 14 }}>
                  {current.example}
                </p>
                <div className="btn-row">
                  <button className="btn" onClick={() => grade(0)}>
                    Again
                  </button>
                  <button className="btn btn-primary" onClick={() => grade(1)}>
                    Got it
                  </button>
                  <button className="btn" onClick={() => grade(2)}>
                    Easy
                  </button>
                </div>
              </>
            )}
          </>
        ) : (
          <div className="empty-state">
            <h2>All caught up in {language.name}</h2>
            <p>Nothing is due right now — come back later or reset to practise again.</p>
            <button
              className="btn"
              onClick={() => {
                setProgress((previous) => resetLanguage(code, previous));
                setNotice("Progress reset for this language");
              }}
            >
              Reset progress
            </button>
          </div>
        )}
      </div>
      )}

      {mode === "quiz" && (
        <div className="card">
          {summary ? (
            <div className="empty-state">
              <h2>
                {summary.percent}% — {summary.correct} of {summary.total}
              </h2>
              <p>
                {summary.percent >= 80
                  ? "Strong recall. Those words are scheduled further out now."
                  : "The ones you missed come back soon, while the answers are still fresh."}
              </p>
              <button className="btn btn-primary" onClick={startQuiz}>
                Another quiz
              </button>
            </div>
          ) : question ? (
            <>
              <p className="muted small" style={{ marginBottom: 6 }}>
                Question {questionIndex + 1} of {questions.length}
              </p>
              <p className="word">{question.term}</p>
              <p className="phonetic">{question.phonetic}</p>

              <div className="quiz-options" role="group" aria-label="Answer choices">
                {question.options.map((option) => {
                  const state =
                    picked === null
                      ? ""
                      : option === question.answer
                        ? "is-correct"
                        : option === picked
                          ? "is-wrong"
                          : "";
                  return (
                    <button
                      key={option}
                      className={`quiz-option ${state}`.trim()}
                      onClick={() => answer(option)}
                      disabled={picked !== null}
                    >
                      {option}
                    </button>
                  );
                })}
              </div>

              {picked !== null && (
                <p className="small" role="status" style={{ marginTop: 12 }}>
                  {picked === question.answer
                    ? "Correct."
                    : `Not quite — it means "${question.answer}".`}
                </p>
              )}

              <div className="btn-row" style={{ marginTop: 12 }}>
                <button className="btn btn-primary" onClick={nextQuestion} disabled={picked === null}>
                  {questionIndex + 1 === questions.length ? "See score" : "Next question"}
                </button>
              </div>
            </>
          ) : (
            <div className="empty-state">
              <h2>{language.name} quiz</h2>
              <p>
                {category === "all" ? "" : `${CATEGORY_LABELS[category]} · `}
                multiple choice, scored, and folded into your review schedule.
              </p>
              <button className="btn btn-primary" onClick={startQuiz}>
                Start quiz
              </button>
            </div>
          )}
        </div>
      )}

      <div className="card">
        <h2 className="card-title">Look up a word</h2>
        <form className="form-row" onSubmit={handleLookup}>
          <div className="field">
            <label htmlFor="lookup">English word</label>
            <input
              id="lookup"
              type="text"
              value={lookup}
              onChange={(event) => setLookup(event.target.value)}
              placeholder="e.g. library"
            />
          </div>
          <button className="btn btn-primary" type="submit" disabled={!lookup.trim()}>
            Translate to {language.name}
          </button>
        </form>
        {lookupResult && (
          <p className="small" role="status" style={{ marginTop: 12, marginBottom: 0 }}>
            {lookupResult}
          </p>
        )}
      </div>

      {stats.due > 0 && (
        <p className="small muted">{stats.due} word(s) due for review.</p>
      )}

      {notice && (
        <div className="toast" role="status">
          {notice}
        </div>
      )}
    </>
  );
}
