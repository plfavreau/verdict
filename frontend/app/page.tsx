"use client";

import { useEffect, useState } from "react";
import { listFlows, listRuns, submitRun, type Flow, type Run } from "./api";

const STATUS_COLOR: Record<Run["status"], string> = {
  pending: "text-zinc-500",
  running: "text-amber-600",
  done: "text-emerald-600",
  failed: "text-red-600",
};

// outcome (the app's pass/fail verdict) is distinct from status (whether the
// agent ran to completion) — colour it separately so a "done" run whose
// verdict is "fail" still reads red, not green.
const OUTCOME_COLOR: Record<NonNullable<Run["outcome"]>, string> = {
  pass: "text-emerald-600",
  fail: "text-red-600",
};

// A starting check per flow, so switching flows does not leave you with an
// instruction that talks about a screen the selected flow does not have.
const DEFAULT_INSTRUCTION: Record<string, string> = {
  login: "log in with a valid account and confirm the home screen loads",
  checkout: "pay for the items in the cart and confirm the order confirmation screen appears",
};

// Element kinds the driver models, tinted so a screen reads at a glance.
const ELEMENT_STYLE: Record<string, string> = {
  input: "bg-sky-50 text-sky-700",
  button: "bg-emerald-50 text-emerald-700",
  text: "bg-zinc-100 text-zinc-600",
};

export default function Home() {
  const [instruction, setInstruction] = useState(DEFAULT_INSTRUCTION.login);
  const [flow, setFlow] = useState("login");
  const [runs, setRuns] = useState<Run[]>([]);
  const [flows, setFlows] = useState<Flow[]>([]);
  const [error, setError] = useState<string | null>(null);

  // The app under test is static, so one fetch is enough.
  useEffect(() => {
    listFlows().then(setFlows).catch(() => setFlows([]));
  }, []);

  // The backend has no push channel, so we poll.
  useEffect(() => {
    const tick = () => listRuns().then(setRuns).catch((e) => setError(String(e)));
    tick();
    const id = setInterval(tick, 1000);
    return () => clearInterval(id);
  }, []);

  // Only replace the instruction while it is still one of ours. Once you have
  // typed your own check, switching flows must not throw it away.
  function onFlowChange(next: string) {
    if (Object.values(DEFAULT_INSTRUCTION).includes(instruction)) {
      setInstruction(DEFAULT_INSTRUCTION[next] ?? "");
    }
    setFlow(next);
  }

  const selectedFlow = flows.find((f) => f.name === flow);
  // Before /flows answers, keep the current value so the select never flickers.
  const flowNames = flows.length > 0 ? flows.map((f) => f.name) : [flow];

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
      <p className="mt-1 text-sm text-zinc-500">
        Describe a check in plain English. An agent runs it against the app.
      </p>

      <form onSubmit={onSubmit} className="mt-6 flex flex-col gap-3">
        <textarea
          value={instruction}
          onChange={(e) => setInstruction(e.target.value)}
          rows={2}
          className="rounded border border-zinc-300 bg-white p-3 text-sm"
        />
        <div className="flex items-center gap-3">
          <select
            value={flow}
            onChange={(e) => onFlowChange(e.target.value)}
            className="rounded border border-zinc-300 bg-white p-2 text-sm"
          >
            {flowNames.map((f) => (
              <option key={f} value={f}>
                {f}
              </option>
            ))}
          </select>
          <button
            type="submit"
            className="rounded bg-emerald-600 px-4 py-2 text-sm font-medium text-white hover:bg-emerald-700"
          >
            Run check
          </button>
        </div>
      </form>

      {selectedFlow && (
        <section className="mt-8">
          <h2 className="text-xs font-medium uppercase tracking-wide text-zinc-500">
            The app under test
          </h2>
          <p className="mt-1 text-xs text-zinc-500">
            Every screen in the{" "}
            <span className="font-medium text-zinc-700">{selectedFlow.name}</span> flow. The agent
            opens on{" "}
            <span className="font-medium text-zinc-700">{selectedFlow.start}</span> and only ever
            sees one screen at a time — getting anywhere else is on it.
          </p>
          <div className="mt-3 flex flex-wrap gap-3">
            {selectedFlow.screens.map((screen) => (
              <div
                key={screen.name}
                className="w-52 rounded border border-zinc-200 bg-white p-3 shadow-sm"
              >
                <div className="flex items-baseline justify-between">
                  <span className="text-xs font-medium">{screen.name}</span>
                  {screen.name === selectedFlow.start && (
                    <span className="text-[10px] uppercase tracking-wide text-emerald-600">
                      start
                    </span>
                  )}
                </div>
                <ul className="mt-2 flex flex-col gap-1">
                  {screen.elements.map((el) => (
                    <li key={el.id} className="flex items-baseline gap-1.5 text-xs text-zinc-700">
                      <span
                        className={`rounded px-1 py-0.5 text-[10px] ${
                          ELEMENT_STYLE[el.type] ?? "bg-zinc-100 text-zinc-600"
                        }`}
                      >
                        {el.type}
                      </span>
                      <span>{el.label ?? el.id}</span>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </section>
      )}

      {error && <p className="mt-4 text-sm text-red-600">{error}</p>}

      <ul className="mt-8 flex flex-col gap-3">
        {runs.map((run) => (
          <li key={run.id} className="rounded border border-zinc-200 bg-white p-4 shadow-sm">
            <div className="flex items-baseline justify-between">
              <span className="text-sm">{run.instruction}</span>
              <span
                className={`text-xs ${
                  run.outcome ? OUTCOME_COLOR[run.outcome] : STATUS_COLOR[run.status]
                }`}
              >
                {run.outcome ?? run.status}
              </span>
            </div>
            <div className="mt-1 text-xs text-zinc-500">
              {run.flow} / {run.id}
            </div>
            {run.reasoning && <p className="mt-2 text-sm text-zinc-700">{run.reasoning}</p>}
            {run.steps.length > 0 && (
              <ol className="mt-2 list-decimal pl-5 text-xs text-zinc-600">
                {run.steps.map((s, i) => (
                  <li key={i}>{s}</li>
                ))}
              </ol>
            )}
            {run.error && <p className="mt-2 text-xs text-red-600">{run.error}</p>}
          </li>
        ))}
      </ul>
    </main>
  );
}
