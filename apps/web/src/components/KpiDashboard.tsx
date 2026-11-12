"use client";

import { useEffect, useState } from "react";

import AiChatPanel from "@/components/AiChatPanel";
import DashboardCharts, { type ChartPayload } from "@/components/DashboardCharts";

type Kpi = {
  id: string;
  name: string;
  value: string;
  unit: string;
  hint: string;
};

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8001";

const placeholderKpis: Kpi[] = [
  { id: "er_arrivals", name: "ER Arrivals", value: "—", unit: "today", hint: "People who came to ER" },
  { id: "er_wait_time", name: "ER Wait Time", value: "—", unit: "min", hint: "Average minutes before doctor" },
  { id: "bed_occupancy", name: "Bed Occupancy %", value: "—", unit: "filled", hint: "How full the hospital is" },
  { id: "average_stay", name: "Average Stay", value: "—", unit: "days", hint: "How long patients stay" },
  { id: "discharges", name: "Discharges", value: "—", unit: "today", hint: "Patients who left today" },
  { id: "waiting_for_bed", name: "Waiting for Bed", value: "—", unit: "patients", hint: "ER patients waiting for a room" },
  { id: "return_rate_30d", name: "30-Day Return Rate", value: "—", unit: "returned", hint: "Came back within 30 days" },
  { id: "lwbs", name: "Left Without Being Seen", value: "—", unit: "of ER visits", hint: "Quit waiting in ER" },
];

export default function KpiDashboard() {
  const [kpis, setKpis] = useState<Kpi[]>(placeholderKpis);
  const [charts, setCharts] = useState<ChartPayload | null>(null);
  const [status, setStatus] = useState<"loading" | "live" | "error">("loading");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function load() {
      try {
        const [kpiRes, chartRes] = await Promise.all([
          fetch(`${API_URL}/kpis`, { cache: "no-store" }),
          fetch(`${API_URL}/charts`, { cache: "no-store" }),
        ]);

        if (!kpiRes.ok) {
          throw new Error(`KPI API returned ${kpiRes.status}`);
        }
        if (!chartRes.ok) {
          throw new Error(`Charts API returned ${chartRes.status}`);
        }

        const kpiData = (await kpiRes.json()) as { kpis: Kpi[] };
        const chartData = (await chartRes.json()) as ChartPayload;

        if (!cancelled) {
          setKpis(kpiData.kpis);
          setCharts(chartData);
          setStatus("live");
          setError(null);
        }
      } catch (err) {
        if (!cancelled) {
          setStatus("error");
          setError(err instanceof Error ? err.message : "Failed to load dashboard");
        }
      }
    }

    load();
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-5">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.18em] text-teal-700">
              Day 4 · KPIs + Charts + AI Chat
            </p>
            <h1 className="mt-1 text-2xl font-semibold tracking-tight sm:text-3xl">
              Healthcare AI Dashboard
            </h1>
          </div>
          <span
            className={`rounded-full px-3 py-1 text-xs font-medium ring-1 ${
              status === "live"
                ? "bg-teal-50 text-teal-800 ring-teal-200"
                : status === "loading"
                  ? "bg-amber-50 text-amber-800 ring-amber-200"
                  : "bg-rose-50 text-rose-800 ring-rose-200"
            }`}
          >
            {status === "live" && "Live DB"}
            {status === "loading" && "Loading…"}
            {status === "error" && "API offline"}
          </span>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-6 py-8">
        <p className="mb-6 max-w-2xl text-sm text-slate-600">
          Hospital operations overview with live KPI cards, trend charts, and an
          AI assistant grounded in Postgres (synthetic demo data).
        </p>

        {error && (
          <div className="mb-6 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800">
            Could not reach API at <code>{API_URL}</code>. {error}. Start the API
            with <code>uvicorn</code> in <code>services/api</code>.
          </div>
        )}

        <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {kpis.map((kpi) => (
            <article
              key={kpi.id}
              className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:border-teal-200 hover:shadow-md"
            >
              <h2 className="text-sm font-medium text-slate-500">{kpi.name}</h2>
              <p className="mt-3 text-3xl font-semibold tracking-tight text-slate-900">
                {kpi.value}
              </p>
              <p className="mt-1 text-xs font-medium uppercase tracking-wide text-teal-700">
                {kpi.unit}
              </p>
              <p className="mt-3 text-sm text-slate-500">{kpi.hint}</p>
            </article>
          ))}
        </section>

        {charts ? (
          <DashboardCharts data={charts} />
        ) : (
          status === "loading" && (
            <p className="mt-8 text-sm text-slate-500">Loading charts…</p>
          )
        )}
      </main>

      <AiChatPanel />
    </div>
  );
}
