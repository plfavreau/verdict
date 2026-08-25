"use client";

import { useEffect, useState } from "react";
import { listRuns, submitRun, type Run } from "./api";

const STATUS_COLOR: Record<Run["status"], string> = {
  pending: "text-zinc-400",
  running: "text-amber-400",
  done: "text-emerald-400",
  failed: "text-red-400",
};

export default function Home() {
  const [instruction, setInstruction] = useState(
    "log in with a valid account and confirm the home screen loads",
  );
  const [flow, setFlow] = useState("login");
  const [runs, setRuns] = useState<Run[]>([]);
  const [error, setError] = useState<string | null>(null);

  // The backend has no push channel, so we poll.
  useEffect(() => {
    const tick = () => listRuns().then(setRuns).catch((e) => setError(String(e)));
    tick();
    const id = setInterval(tick, 1000);
    return () => clearInterval(id);
  }, []);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    try {
      await submitRun(instruction, flow);
    } catch (e) {
      setError(String(e));
    }
  }

  return (
    <main className="mx-auto max-w-3xl p-8">
      <h1 className="text-2xl font-semibold">verdict</h1>
      <p className="mt-1 text-sm text-zinc-400">
        Describe a check in plain English. An agent runs it against the app.
      </p>

      <form onSubmit={onSubmit} className="mt-6 flex flex-col gap-3">
        <textarea
          value={instruction}
          onChange={(e) => setInstruction(e.target.value)}
          rows={2}
          className="rounded border border-zinc-700 bg-zinc-900 p-3 text-sm"
        />
        <div className="flex items-center gap-3">
          <select
            value={flow}
            onChange={(e) => setFlow(e.target.value)}
            className="rounded border border-zinc-700 bg-zinc-900 p-2 text-sm"
          >
            <option value="login">login</option>
            <option value="checkout">checkout</option>
          </select>
          <button
            type="submit"
            className="rounded bg-emerald-600 px-4 py-2 text-sm font-medium hover:bg-emerald-500"
          >
            Run check
          </button>
        </div>
      </form>

      {error && <p className="mt-4 text-sm text-red-400">{error}</p>}

      <ul className="mt-8 flex flex-col gap-3">
        {runs.map((run) => (
          <li key={run.id} className="rounded border border-zinc-800 bg-zinc-900/50 p-4">
            <div className="flex items-baseline justify-between">
              <span className="text-sm">{run.instruction}</span>
              <span className={`text-xs ${STATUS_COLOR[run.status]}`}>
                {run.outcome ?? run.status}
              </span>
            </div>
            <div className="mt-1 text-xs text-zinc-500">
              {run.flow} / {run.id}
            </div>
            {run.reasoning && <p className="mt-2 text-sm text-zinc-300">{run.reasoning}</p>}
            {run.steps.length > 0 && (
              <ol className="mt-2 list-decimal pl-5 text-xs text-zinc-400">
                {run.steps.map((s, i) => (
                  <li key={i}>{s}</li>
                ))}
              </ol>
            )}
            {run.error && <p className="mt-2 text-xs text-red-400">{run.error}</p>}
          </li>
        ))}
      </ul>
    </main>
  );
}
