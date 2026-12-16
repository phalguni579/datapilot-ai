import { useMemo, useState } from "react";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

const COLORS = ["#2563eb", "#7c3aed", "#0891b2", "#16a34a", "#f59e0b", "#e11d48", "#64748b", "#0d9488"];

function pretty(name) {
  return String(name || "").replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
}

function compact(value) {
  if (value === null || value === undefined || Number.isNaN(Number(value))) return "–";
  return new Intl.NumberFormat("en-IN", { notation: "compact", maximumFractionDigits: 1 }).format(value);
}

function full(value) {
  if (value === null || value === undefined) return "–";
  return new Intl.NumberFormat("en-IN", { maximumFractionDigits: 2 }).format(value);
}

function shortDate(value) {
  const d = new Date(value);
  if (Number.isNaN(d.getTime())) return value;
  return d.toLocaleDateString("en-IN", { day: "numeric", month: "short" });
}

export default function InsightsDashboard({ insights, rows = [] }) {
  const [activeMeasure, setActiveMeasure] = useState(insights?.primary_measure);
  const [search, setSearch] = useState("");

  const series = insights?.time_series;
  const breakdowns = insights?.breakdowns || [];

  const tableRows = useMemo(() => {
    const term = search.trim().toLowerCase();
    const filtered = term
      ? rows.filter((r) => Object.values(r).some((v) => String(v ?? "").toLowerCase().includes(term)))
      : rows;
    return filtered.slice(0, 100);
  }, [rows, search]);

  const columns = rows.length ? Object.keys(rows[0]) : [];

  if (!insights || !insights.kpis?.length) {
    return null;
  }

  return (
    <div className="insights">
      {/* QUALITY + SUMMARY */}
      <div className="insight-top">
        <div className="insight-summary">
          <span className="eyebrow">KEY INSIGHTS</span>
          <h2>What your data says</h2>
          {insights.summary?.length ? (
            <ul>
              {insights.summary.map((line, i) => (
                <li key={i}>{line}</li>
              ))}
            </ul>
          ) : (
            <p className="muted">Not enough structure to generate insights yet.</p>
          )}
        </div>

        <div className="quality-score">
          <span className="eyebrow">DATA QUALITY</span>
          <div className="score-ring" style={{ "--score": insights.quality?.score ?? 0 }}>
            <strong>{insights.quality?.score ?? 0}</strong>
            <small>/ 100</small>
          </div>
          <p className="muted">
            {insights.quality?.missing_percent ?? 0}% missing · {insights.quality?.duplicate_percent ?? 0}% duplicates
          </p>
        </div>
      </div>

      {/* KPI CARDS */}
      <div className="kpi-grid">
        {insights.kpis.map((k) => (
          <div className="kpi-card" key={k.label}>
            <span className="kpi-label">{pretty(k.label).toUpperCase()}</span>
            <strong>{compact(k.total)}</strong>
            <small>
              Avg {compact(k.average)} · Max {compact(k.maximum)}
            </small>
          </div>
        ))}
      </div>

      {/* TREND */}
      {series?.points?.length > 1 && (
        <div className="chart-card">
          <div className="chart-header">
            <div>
              <h3>{series.granularity} trend</h3>
              <p>{pretty(activeMeasure)} over {pretty(series.date_column)}</p>
            </div>
            <div className="chip-row">
              {series.measures.map((m) => (
                <button
                  key={m}
                  className={`chip ${m === activeMeasure ? "chip-active" : ""}`}
                  onClick={() => setActiveMeasure(m)}
                >
                  {pretty(m)}
                </button>
              ))}
            </div>
          </div>
          <div className="chart-body">
            <ResponsiveContainer width="100%" height={280}>
              <AreaChart data={series.points} margin={{ top: 10, right: 12, left: 0, bottom: 0 }}>
                <defs>
                  <linearGradient id="trendFill" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#2563eb" stopOpacity={0.35} />
                    <stop offset="100%" stopColor="#2563eb" stopOpacity={0.02} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#e5eaf3" />
                <XAxis dataKey="period" tickFormatter={shortDate} tick={{ fontSize: 12 }} minTickGap={24} />
                <YAxis tickFormatter={compact} tick={{ fontSize: 12 }} width={48} />
                <Tooltip formatter={(v) => full(v)} labelFormatter={shortDate} />
                <Area type="monotone" dataKey={activeMeasure} stroke="#2563eb" strokeWidth={2.5} fill="url(#trendFill)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {/* BREAKDOWNS */}
      {breakdowns.length > 0 && (
        <div className="breakdown-grid">
          {breakdowns.map((b, index) => (
            <div className="chart-card" key={b.dimension}>
              <div className="chart-header">
                <div>
                  <h3>{pretty(b.measure)} by {pretty(b.dimension)}</h3>
                  <p>Top {b.items.length} categories</p>
                </div>
              </div>
              <div className="chart-body">
                {index % 2 === 0 ? (
                  <ResponsiveContainer width="100%" height={260}>
                    <BarChart data={b.items} layout="vertical" margin={{ left: 8, right: 16 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e5eaf3" horizontal={false} />
                      <XAxis type="number" tickFormatter={compact} tick={{ fontSize: 12 }} />
                      <YAxis type="category" dataKey="name" width={90} tick={{ fontSize: 12 }} />
                      <Tooltip formatter={(v) => full(v)} />
                      <Bar dataKey="value" radius={[0, 6, 6, 0]}>
                        {b.items.map((_, i) => (
                          <Cell key={i} fill={COLORS[i % COLORS.length]} />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                ) : (
                  <ResponsiveContainer width="100%" height={260}>
                    <PieChart>
                      <Pie data={b.items} dataKey="value" nameKey="name" innerRadius={55} outerRadius={95} paddingAngle={2}>
                        {b.items.map((_, i) => (
                          <Cell key={i} fill={COLORS[i % COLORS.length]} />
                        ))}
                      </Pie>
                      <Tooltip formatter={(v) => full(v)} />
                    </PieChart>
                  </ResponsiveContainer>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* CORRELATIONS + OUTLIERS */}
      {(insights.correlations?.length > 0 || insights.outliers?.length > 0) && (
        <div className="breakdown-grid">
          {insights.correlations?.length > 0 && (
            <div className="chart-card">
              <div className="chart-header">
                <div>
                  <h3>Relationships</h3>
                  <p>How numeric columns move together</p>
                </div>
              </div>
              <div className="rel-list">
                {insights.correlations.map((c) => (
                  <div className="rel-row" key={c.a + c.b}>
                    <span>{pretty(c.a)} ↔ {pretty(c.b)}</span>
                    <div className="rel-bar">
                      <div
                        className={c.value >= 0 ? "rel-fill pos" : "rel-fill neg"}
                        style={{ width: `${Math.abs(c.value) * 100}%` }}
                      />
                    </div>
                    <strong>{c.value}</strong>
                  </div>
                ))}
              </div>
            </div>
          )}

          {insights.outliers?.length > 0 && (
            <div className="chart-card">
              <div className="chart-header">
                <div>
                  <h3>Unusual values</h3>
                  <p>Outliers worth a second look</p>
                </div>
              </div>
              <div className="rel-list">
                {insights.outliers.map((o) => (
                  <div className="outlier-row" key={o.column}>
                    <strong>{pretty(o.column)}</strong>
                    <span>
                      {o.count} value(s), e.g. {o.examples.map(full).join(", ")}
                    </span>
                    <small>
                      Normal range: {full(o.lower_bound)} to {full(o.upper_bound)}
                    </small>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* DATA TABLE */}
      {rows.length > 0 && (
        <div className="chart-card">
          <div className="chart-header">
            <div>
              <h3>Data explorer</h3>
              <p>Search across your cleaned data (first 100 matches)</p>
            </div>
            <input
              className="table-search"
              placeholder="Search..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  {columns.map((c) => (
                    <th key={c}>{pretty(c)}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {tableRows.map((row, i) => (
                  <tr key={i}>
                    {columns.map((c) => (
                      <td key={c}>{row[c] ?? "–"}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
