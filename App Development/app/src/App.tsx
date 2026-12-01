import { Suspense, lazy } from "react";
import { useHashRoute, useOnline, useTheme } from "./shared/hooks";
import { MoonIcon, SunIcon } from "./shared/icons";
import Home from "./Home";

// Split per app: opening the flashcards doesn't download the fitness chart.
const FlashcardsApp = lazy(() => import("./features/flashcards/FlashcardsApp"));
const QuotesApp = lazy(() => import("./features/quotes/QuotesApp"));
const FitnessApp = lazy(() => import("./features/fitness/FitnessApp"));
const LanguageApp = lazy(() => import("./features/language/LanguageApp"));

export default function App() {
  const [route, navigate] = useHashRoute();
  const [theme, toggleTheme] = useTheme();
  const online = useOnline();

  return (
    <div className="shell">
      <a className="skip-link" href="#main">
        Skip to content
      </a>

      <header className="topbar">
        <div className="topbar-inner">
          <a className="brand" href="#/" onClick={() => navigate("/")}>
            <span className="brand-mark" aria-hidden="true">
              CA
            </span>
            CodeAlpha Apps
          </a>
          <span className="spacer" />
          <button
            type="button"
            className="btn btn-ghost btn-icon"
            onClick={toggleTheme}
            aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} theme`}
            title="Toggle theme"
          >
            {theme === "dark" ? <SunIcon /> : <MoonIcon />}
          </button>
        </div>
      </header>

      {!online && (
        <p className="offline-banner" role="status">
          You're offline — saved data still works, live extras are paused.
        </p>
      )}

      <main className="main" id="main">
        <Suspense fallback={<p className="muted">Loading…</p>}>
          {route === "/" && <Home navigate={navigate} />}
          {route === "/flashcards" && <FlashcardsApp />}
          {route === "/quotes" && <QuotesApp />}
          {route === "/fitness" && <FitnessApp />}
          {route === "/language" && <LanguageApp />}
          {!["/", "/flashcards", "/quotes", "/fitness", "/language"].includes(route) && (
            <div className="card empty-state">
              <h1>Page not found</h1>
              <p>That link doesn't match one of the four apps.</p>
              <button className="btn btn-primary" onClick={() => navigate("/")}>
                Back to all apps
              </button>
            </div>
          )}
        </Suspense>
      </main>

      <footer className="footer">
        Built for the CodeAlpha App Development internship · works offline ·
        your data never leaves this browser
      </footer>
    </div>
  );
}
