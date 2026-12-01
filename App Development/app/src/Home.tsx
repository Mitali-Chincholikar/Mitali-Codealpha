import {
  ActivityIcon,
  CardsIcon,
  LanguageIcon,
  QuoteIcon,
} from "./shared/icons";

interface AppEntry {
  route: string;
  title: string;
  task: string;
  blurb: string;
  icon: React.ReactNode;
}

const APPS: AppEntry[] = [
  {
    route: "/flashcards",
    title: "Flashcard Quiz",
    task: "Task 1",
    blurb: "Write your own cards, then study them with spaced repetition instead of re-reading the same deck.",
    icon: <CardsIcon />,
  },
  {
    route: "/quotes",
    title: "Random Quote",
    task: "Task 2",
    blurb: "Pulls a quote from a free API, keeps favourites, and still works when the network doesn't.",
    icon: <QuoteIcon />,
  },
  {
    route: "/fitness",
    title: "Fitness Tracker",
    task: "Task 3",
    blurb: "Log steps, water and workouts, watch the week fill up, and keep a daily streak going.",
    icon: <ActivityIcon />,
  },
  {
    route: "/language",
    title: "Language Learning",
    task: "Task 4",
    blurb: "Vocabulary drills in Spanish, Hindi and French, with pronunciation and progress tracking.",
    icon: <LanguageIcon />,
  },
];

export default function Home({ navigate }: { navigate: (route: string) => void }) {
  return (
    <>
      <div className="page-head">
        <div>
          <h1>Four small apps</h1>
          <p>
            CodeAlpha App Development internship — each task is a separate,
            self-contained feature that shares one design system.
          </p>
        </div>
      </div>

      <div className="home-grid">
        {APPS.map((app) => (
          <a
            key={app.route}
            className="app-card"
            href={`#${app.route}`}
            onClick={(event) => {
              event.preventDefault();
              navigate(app.route);
            }}
          >
            <span className="app-icon" aria-hidden="true">
              {app.icon}
            </span>
            <span className="badge badge-muted">{app.task}</span>
            <h2>{app.title}</h2>
            <p>{app.blurb}</p>
            <span className="btn btn-ghost">Open →</span>
          </a>
        ))}
      </div>

      <div className="card" style={{ marginTop: 20 }}>
        <h2 className="card-title">How this is put together</h2>
        <p className="small muted" style={{ marginBottom: 0 }}>
          One React + TypeScript app with four feature folders, a shared design
          system and a shared storage layer. Everything is stored in your
          browser, so nothing is uploaded and it keeps working offline.
        </p>
      </div>
    </>
  );
}
