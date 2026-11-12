"use client";

import type { ReactNode } from "react";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

export type ChartPayload = {
  erTrend: Array<{
    label: string;
    day: string;
    erArrivals: number;
    avgWaitMin: number;
    lwbsCount: number;
    waitingForBed: number;
  }>;
  patientFlow: Array<{
    label: string;
    day: string;
    admissions: number;
    discharges: number;
  }>;
  bedStatus: Array<{ name: string; value: number }>;
  bedsByDepartment: Array<{
    department: string;
    occupied: number;
    total: number;
    occupancyPct: number;
  }>;
};

const BED_COLORS = ["#0f766e", "#cbd5e1"];

function ChartCard({
  title,
  subtitle,
  children,
}: {
  title: string;
  subtitle: string;
  children: ReactNode;
}) {
  return (
    <article className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <h3 className="text-sm font-semibold text-slate-800">{title}</h3>
      <p className="mt-1 text-xs text-slate-500">{subtitle}</p>
      <div className="mt-4 h-64 w-full">{children}</div>
    </article>
  );
}

export default function DashboardCharts({ data }: { data: ChartPayload }) {
  return (
    <section className="mt-8 space-y-4">
      <div>
        <h2 className="text-lg font-semibold text-slate-900">Operations charts</h2>
        <p className="mt-1 text-sm text-slate-600">
          Last 14 days from Postgres, plus current bed status.
        </p>
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <ChartCard
          title="ER Arrivals"
          subtitle="How many people came to the ER each day"
        >
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={data.erTrend}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis dataKey="label" tick={{ fontSize: 11 }} />
              <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
              <Tooltip />
              <Area
                type="monotone"
                dataKey="erArrivals"
                name="ER Arrivals"
                stroke="#0f766e"
                fill="#99f6e4"
              />
            </AreaChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard
          title="ER Wait Time"
          subtitle="Average minutes before seeing a doctor"
        >
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={data.erTrend}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis dataKey="label" tick={{ fontSize: 11 }} />
              <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
              <Tooltip />
              <Line
                type="monotone"
                dataKey="avgWaitMin"
                name="Wait (min)"
                stroke="#0369a1"
                strokeWidth={2}
                dot={false}
              />
            </LineChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard
          title="Admissions vs Discharges"
          subtitle="Patients checked in vs patients who left"
        >
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data.patientFlow}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis dataKey="label" tick={{ fontSize: 11 }} />
              <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
              <Tooltip />
              <Legend />
              <Bar dataKey="admissions" name="Admissions" fill="#0f766e" radius={[4, 4, 0, 0]} />
              <Bar dataKey="discharges" name="Discharges" fill="#38bdf8" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard
          title="Waiting for Bed & Left Without Being Seen"
          subtitle="Pressure signals in the ER"
        >
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data.erTrend}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis dataKey="label" tick={{ fontSize: 11 }} />
              <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
              <Tooltip />
              <Legend />
              <Bar
                dataKey="waitingForBed"
                name="Waiting for Bed"
                fill="#f59e0b"
                radius={[4, 4, 0, 0]}
              />
              <Bar
                dataKey="lwbsCount"
                name="Left Without Being Seen"
                fill="#f43f5e"
                radius={[4, 4, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard
          title="Bed Status Now"
          subtitle="Occupied vs free beds right now"
        >
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie
                data={data.bedStatus}
                dataKey="value"
                nameKey="name"
                cx="50%"
                cy="50%"
                innerRadius={55}
                outerRadius={90}
                paddingAngle={3}
              >
                {data.bedStatus.map((entry, index) => (
                  <Cell key={entry.name} fill={BED_COLORS[index % BED_COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard
          title="Occupancy by Department"
          subtitle="Which units are most full"
        >
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data.bedsByDepartment} layout="vertical" margin={{ left: 24 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis type="number" domain={[0, 100]} tick={{ fontSize: 11 }} unit="%" />
              <YAxis type="category" dataKey="department" width={90} tick={{ fontSize: 11 }} />
              <Tooltip formatter={(value) => [`${value}%`, "Occupancy"]} />
              <Bar dataKey="occupancyPct" name="Occupancy %" fill="#0f766e" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>
      </div>
    </section>
  );
}
