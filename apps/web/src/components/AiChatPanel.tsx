"use client";

import { useState, type FormEvent } from "react";

type ChatEvidence = {
  waitComparison?: {
    recent3DayAvgWaitMin: number;
    prior3DayAvgWaitMin: number;
    recent3DayAvgArrivals: number;
    prior3DayAvgArrivals: number;
    recent3DayAvgWaitingForBed: number;
    prior3DayAvgWaitingForBed: number;
  };
  peakWaitDays?: Array<{ day: string; avgWaitMin: number; arrivals: number }>;
  beds?: { occupancyPct: number; occupied: number; free: number };
};

type ChatMessage = {
  role: "user" | "assistant";
  text: string;
  evidence?: ChatEvidence;
  model?: string;
};

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8001";

const SUGGESTIONS = [
  "Why did ER wait time go up?",
  "Are we too full on beds right now?",
  "What is driving Left Without Being Seen?",
  "Summarize hospital operations for today",
];

export default function AiChatPanel() {
  const [open, setOpen] = useState(true);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      role: "assistant",
      text: "Ask about hospital operations. I answer using live Postgres numbers (synthetic demo data), not guesses.",
    },
  ]);

  async function ask(question: string) {
    const cleaned = question.trim();
    if (!cleaned || loading) return;

    setError(null);
    setLoading(true);
    setMessages((prev) => [...prev, { role: "user", text: cleaned }]);
    setInput("");

    try {
      const res = await fetch(`${API_URL}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: cleaned }),
      });

      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.detail ?? `Chat API returned ${res.status}`);
      }

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: data.answer as string,
          evidence: data.evidence as ChatEvidence,
          model: data.model as string,
        },
      ]);
    } catch (err) {
      const message = err instanceof Error ? err.message : "Chat failed";
      setError(message);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: `I could not answer that. ${message}`,
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    void ask(input);
  }

  if (!open) {
    return (
      <button
        type="button"
        onClick={() => setOpen(true)}
        className="fixed bottom-5 right-5 z-40 rounded-full bg-teal-700 px-5 py-3 text-sm font-semibold text-white shadow-lg hover:bg-teal-800"
      >
        Ask AI
      </button>
    );
  }

  return (
    <aside className="fixed bottom-5 right-5 z-40 flex h-[32rem] w-[min(100%-1.5rem,24rem)] flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-2xl">
      <div className="flex items-center justify-between border-b border-slate-200 bg-slate-50 px-4 py-3">
        <div>
          <p className="text-sm font-semibold text-slate-900">AI Ops Assistant</p>
          <p className="text-xs text-slate-500">Grounded in live dashboard data</p>
        </div>
        <button
          type="button"
          onClick={() => setOpen(false)}
          className="rounded-md px-2 py-1 text-xs text-slate-500 hover:bg-slate-200"
        >
          Close
        </button>
      </div>

      <div className="flex-1 space-y-3 overflow-y-auto px-4 py-3">
        {messages.map((msg, idx) => (
          <div
            key={`${msg.role}-${idx}`}
            className={`rounded-xl px-3 py-2 text-sm ${
              msg.role === "user"
                ? "ml-8 bg-teal-700 text-white"
                : "mr-4 bg-slate-100 text-slate-800"
            }`}
          >
            <p className="whitespace-pre-wrap">{msg.text}</p>
            {msg.evidence?.waitComparison && (
              <div className="mt-2 rounded-lg bg-white/80 p-2 text-xs text-slate-600 ring-1 ring-slate-200">
                <p className="font-medium text-slate-700">Evidence snapshot</p>
                <p>
                  Recent 3-day wait: {msg.evidence.waitComparison.recent3DayAvgWaitMin} min
                  {" vs "}
                  prior: {msg.evidence.waitComparison.prior3DayAvgWaitMin} min
                </p>
                <p>
                  Recent arrivals/day: {msg.evidence.waitComparison.recent3DayAvgArrivals}
                  {" vs "}
                  prior: {msg.evidence.waitComparison.prior3DayAvgArrivals}
                </p>
                {msg.model && <p className="mt-1 text-slate-400">Model: {msg.model}</p>}
              </div>
            )}
          </div>
        ))}
        {loading && (
          <p className="text-xs text-slate-500">Reading Postgres + asking Gemini…</p>
        )}
      </div>

      <div className="space-y-2 border-t border-slate-200 px-3 py-3">
        <div className="flex flex-wrap gap-2">
          {SUGGESTIONS.map((s) => (
            <button
              key={s}
              type="button"
              disabled={loading}
              onClick={() => void ask(s)}
              className="rounded-full bg-teal-50 px-2.5 py-1 text-[11px] font-medium text-teal-800 ring-1 ring-teal-200 hover:bg-teal-100 disabled:opacity-50"
            >
              {s}
            </button>
          ))}
        </div>

        {error && <p className="text-xs text-rose-600">{error}</p>}

        <form onSubmit={onSubmit} className="flex gap-2">
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Why did ER wait time go up?"
            className="flex-1 rounded-xl border border-slate-300 px-3 py-2 text-sm outline-none ring-teal-600 focus:ring-2"
            disabled={loading}
          />
          <button
            type="submit"
            disabled={loading || !input.trim()}
            className="rounded-xl bg-teal-700 px-3 py-2 text-sm font-semibold text-white hover:bg-teal-800 disabled:opacity-50"
          >
            Ask
          </button>
        </form>
      </div>
    </aside>
  );
}
