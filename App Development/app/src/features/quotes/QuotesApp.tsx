import { useCallback, useEffect, useState } from "react";
import { useOnline, useStoredState } from "../../shared/hooks";
import { fetchJson } from "../../shared/api";
import { CopyIcon, ShuffleIcon, StarIcon } from "../../shared/icons";
import {
  API_URL,
  formatForSharing,
  isFavourite,
  offlineQuote,
  parseApiResponse,
  toggleFavourite,
  type Quote,
} from "./logic";

export default function QuotesApp() {
  const online = useOnline();
  const [quote, setQuote] = useStoredState<Quote>("quotes.current", offlineQuote());
  const [favourites, setFavourites] = useStoredState<Quote[]>("quotes.favourites", []);
  const [loading, setLoading] = useState(false);
  const [notice, setNotice] = useState<string | null>(null);

  const showNotice = useCallback((message: string) => {
    setNotice(message);
  }, []);

  useEffect(() => {
    if (!notice) return;
    const timer = setTimeout(() => setNotice(null), 2400);
    return () => clearTimeout(timer);
  }, [notice]);

  const loadQuote = useCallback(async () => {
    setLoading(true);
    try {
      if (!online) {
        setQuote(offlineQuote(Math.random(), quote));
        showNotice("Offline — here's one from the built-in list.");
        return;
      }

      const result = await fetchJson<unknown>(API_URL, { timeoutMs: 7000 });
      if (!result.ok) {
        setQuote(offlineQuote(Math.random(), quote));
        showNotice(`Live quotes unavailable (${result.error}) — using a saved one.`);
        return;
      }

      const parsed = parseApiResponse(result.data);
      if (!parsed) {
        setQuote(offlineQuote(Math.random(), quote));
        showNotice("The quote service returned something unexpected — using a saved one.");
        return;
      }

      setQuote(parsed);
    } finally {
      setLoading(false);
    }
  }, [online, quote, setQuote, showNotice]);

  const saved = isFavourite(favourites, quote);

  async function copyQuote() {
    const text = formatForSharing(quote);
    try {
      await navigator.clipboard.writeText(text);
      showNotice("Copied to clipboard");
    } catch {
      showNotice("Clipboard is blocked by the browser");
    }
  }

  async function shareQuote() {
    const text = formatForSharing(quote);
    if (navigator.share) {
      try {
        await navigator.share({ text, title: "Quote" });
        return;
      } catch {
        /* user cancelled - fall through to nothing */
      }
    } else {
      await copyQuote();
    }
  }

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Random Quote</h1>
          <p>Task 2 · live from zenquotes.io, with a built-in list when it isn't reachable.</p>
        </div>
      </div>

      <div className="card quote-card">
        <span className="quote-mark" aria-hidden="true">
          &ldquo;
        </span>
        <p className="quote-text">{quote.text}</p>
        <p className="quote-author">— {quote.author}</p>
        <p style={{ marginBottom: 0 }}>
          <span className={quote.source === "api" ? "badge badge-success" : "badge badge-muted"}>
            {quote.source === "api" ? "Live" : "Saved"}
          </span>
        </p>
      </div>

      <div className="btn-row" style={{ margin: "16px 0" }}>
        <button className="btn btn-primary" onClick={loadQuote} disabled={loading}>
          <ShuffleIcon /> {loading ? "Fetching…" : "New quote"}
        </button>
        <button className="btn" onClick={() => setFavourites((list) => toggleFavourite(list, quote))}>
          <StarIcon filled={saved} /> {saved ? "Saved" : "Save"}
        </button>
        <button className="btn" onClick={copyQuote}>
          <CopyIcon /> Copy
        </button>
        <button className="btn btn-ghost" onClick={shareQuote}>
          Share
        </button>
      </div>

      <div className="card">
        <h2 className="card-title">Favourites ({favourites.length})</h2>
        {favourites.length === 0 ? (
          <p className="muted" style={{ marginBottom: 0 }}>
            Nothing saved yet. Hit <strong>Save</strong> on a quote you like — it stays in this
            browser.
          </p>
        ) : (
          <ul className="fav-list">
            {favourites.map((item) => (
              <li className="fav-item" key={item.text}>
                <p>
                  “{item.text}” <span className="muted">— {item.author}</span>
                </p>
                <button
                  className="btn btn-danger btn-icon"
                  onClick={() => setFavourites((list) => toggleFavourite(list, item))}
                  aria-label={`Remove favourite: ${item.text.slice(0, 40)}`}
                >
                  ×
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>

      {notice && (
        <div className="toast" role="status">
          {notice}
        </div>
      )}
    </>
  );
}
