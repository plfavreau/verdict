export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type Run = {
  id: string;
  instruction: string;
  flow: string;
  status: "pending" | "running" | "done" | "failed";
  outcome: "pass" | "fail" | null;
  reasoning: string | null;
  steps: string[];
  error: string | null;
};

export async function listRuns(): Promise<Run[]> {
  const res = await fetch(`${API_URL}/runs`, { cache: "no-store" });
  if (!res.ok) throw new Error(`list runs failed: ${res.status}`);
  return res.json();
}

export async function submitRun(instruction: string, flow: string): Promise<Run> {
  const res = await fetch(`${API_URL}/runs`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ instruction, flow }),
  });
  if (!res.ok) throw new Error(`submit failed: ${res.status}`);
  return res.json();
}
