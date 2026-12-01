import { useMemo, useState } from "react";
import { useStoredState } from "../../shared/hooks";
import { toDayKey } from "../../shared/format";
import { TrashIcon } from "../../shared/icons";
import {
  DEFAULT_GOALS,
  LABELS,
  UNITS,
  addEntry,
  currentStreak,
  entriesForDay,
  goalPercent,
  removeEntry,
  totalsForDay,
  weekSeries,
  weekSummary,
  type ActivityType,
  type Entry,
  type Goals,
} from "./logic";

export default function FitnessApp() {
  const [entries, setEntries] = useStoredState<Entry[]>("fitness.entries", []);
  const [goals, setGoals] = useStoredState<Goals>("fitness.goals", DEFAULT_GOALS);
  const [type, setType] = useState<ActivityType>("steps");
  const [value, setValue] = useState("");

  const today = toDayKey();
  const totals = useMemo(() => totalsForDay(entries, today), [entries, today]);
  const points = useMemo(() => weekSeries(entries, new Date()), [entries]);
  const summary = useMemo(() => weekSummary(points), [points]);
  const streak = useMemo(() => currentStreak(entries, new Date()), [entries]);
  const todayLog = useMemo(() => entriesForDay(entries, today), [entries, today]);

  const chartMax = Math.max(goals.steps, ...points.map((point) => point.steps), 1);

  function quickAdd(activity: ActivityType, amount: number) {
    setEntries((previous) => addEntry(previous, activity, amount));
  }

  function handleSubmit(event: React.FormEvent) {
    event.preventDefault();
    const amount = Number(value);
    if (!Number.isFinite(amount) || amount <= 0) return;
    setEntries((previous) => addEntry(previous, type, amount));
    setValue("");
  }

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Fitness Tracker</h1>
          <p>Task 3 · log steps, water and workouts; nothing leaves this browser.</p>
        </div>
        <span className="spacer" />
        <span className={streak > 0 ? "badge badge-success" : "badge badge-muted"}>
          🔥 {streak}-day streak
        </span>
      </div>

      <div className="card">
        <h2 className="card-title">Today</h2>
        {(["steps", "water", "workout"] as ActivityType[]).map((activity) => {
          const percentage = goalPercent(totals[activity], goals[activity]);
          return (
            <div key={activity} style={{ marginBottom: 14 }}>
              <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 6 }}>
                <span className="small">
                  {LABELS[activity]} — {totals[activity]} / {goals[activity]} {UNITS[activity]}
                </span>
                <span className="small muted">{percentage}%</span>
              </div>
              <div
                className="bar"
                role="progressbar"
                aria-valuenow={percentage}
                aria-valuemin={0}
                aria-valuemax={100}
                aria-label={`${LABELS[activity]} goal`}
              >
                <span style={{ width: `${percentage}%` }} />
              </div>
            </div>
          );
        })}

        <div className="btn-row" style={{ marginTop: 4 }}>
          <button className="btn" onClick={() => quickAdd("steps", 500)}>
            +500 steps
          </button>
          <button className="btn" onClick={() => quickAdd("water", 1)}>
            +1 glass
          </button>
          <button className="btn" onClick={() => quickAdd("workout", 10)}>
            +10 min
          </button>
        </div>
      </div>

      <div className="card">
        <h2 className="card-title">Goals</h2>
        <div className="form-row">
          {(["steps", "water", "workout"] as ActivityType[]).map((activity) => (
            <div className="field" key={activity}>
              <label htmlFor={`goal-${activity}`}>
                {LABELS[activity]} ({UNITS[activity]})
              </label>
              <input
                id={`goal-${activity}`}
                type="number"
                min={1}
                inputMode="numeric"
                value={goals[activity]}
                onChange={(event) => {
                  const value = Number(event.target.value);
                  // Keep the last good value while the field is being retyped.
                  if (!Number.isFinite(value) || value < 1) return;
                  setGoals((previous) => ({ ...previous, [activity]: Math.round(value) }));
                }}
              />
            </div>
          ))}
        </div>
        <p className="small muted" style={{ marginBottom: 0 }}>
          Defaults follow common guidance: 8,000 steps, 8 glasses, 30 active minutes.
        </p>
      </div>

      <div className="card">
        <h2 className="card-title">Add an entry</h2>
        <form className="form-row" onSubmit={handleSubmit}>
          <div className="field">
            <label htmlFor="activity">Activity</label>
            <select
              id="activity"
              value={type}
              onChange={(event) => setType(event.target.value as ActivityType)}
            >
              <option value="steps">Steps</option>
              <option value="water">Water (glasses)</option>
              <option value="workout">Workout (minutes)</option>
            </select>
          </div>
          <div className="field">
            <label htmlFor="amount">Amount</label>
            <input
              id="amount"
              type="number"
              min={1}
              inputMode="numeric"
              value={value}
              onChange={(event) => setValue(event.target.value)}
              placeholder="e.g. 1200"
            />
          </div>
          <button className="btn btn-primary" type="submit" disabled={!value}>
            Log it
          </button>
        </form>
      </div>

      <div className="card">
        <h2 className="card-title">This week · steps</h2>
        <div className="chart" role="img" aria-label={`Steps for the last seven days, highest ${chartMax}`}>
          {points.map((point) => (
            <div className="chart-col" key={point.day} title={`${point.day}: ${point.steps} steps`}>
              <div
                className={`chart-bar${point.isToday ? " is-today" : ""}`}
                style={{ height: `${Math.max(3, (point.steps / chartMax) * 100)}%` }}
              />
              <span className="chart-label">{point.label}</span>
            </div>
          ))}
        </div>
        <dl className="stat-row" style={{ marginTop: 16 }}>
          <div className="stat">
            <dt>Week steps</dt>
            <dd>{summary.steps.toLocaleString()}</dd>
          </div>
          <div className="stat">
            <dt>Water</dt>
            <dd>{summary.water}</dd>
          </div>
          <div className="stat">
            <dt>Workout</dt>
            <dd>{summary.workout}m</dd>
          </div>
          <div className="stat">
            <dt>Best day</dt>
            <dd style={{ fontSize: "1rem" }}>
              {summary.bestDay && summary.bestDay.steps > 0
                ? `${summary.bestDay.label} · ${summary.bestDay.steps.toLocaleString()}`
                : "—"}
            </dd>
          </div>
        </dl>
      </div>

      <div className="card">
        <h2 className="card-title">Today's log ({todayLog.length})</h2>
        {todayLog.length === 0 ? (
          <p className="muted" style={{ marginBottom: 0 }}>
            Nothing logged today yet. Use a quick-add button above.
          </p>
        ) : (
          <ul className="log-list">
            {todayLog.map((entry) => (
              <li className="log-row" key={entry.id}>
                <span style={{ flex: 1 }}>
                  {LABELS[entry.type]} · {entry.value} {UNITS[entry.type]}
                </span>
                <time dateTime={new Date(entry.at).toISOString()}>
                  {new Date(entry.at).toLocaleTimeString(undefined, {
                    hour: "2-digit",
                    minute: "2-digit",
                  })}
                </time>
                <button
                  className="btn btn-danger btn-icon"
                  onClick={() => setEntries((previous) => removeEntry(previous, entry.id))}
                  aria-label={`Delete ${LABELS[entry.type]} entry of ${entry.value}`}
                >
                  <TrashIcon />
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>
    </>
  );
}
