import { Link } from "react-router-dom";

import type { RunHistoryItem } from "../api/types";
import { formatDateTime, formatMoney, formatNumber, formatPercent } from "../utils/formatters";
import { StatusBadge } from "./StatusBadge";

interface RunHistoryTableProps {
  runs: RunHistoryItem[];
}

export function RunHistoryTable({ runs }: RunHistoryTableProps) {
  if (runs.length === 0) {
    return (
      <div className="rounded-lg border border-dashed border-line bg-white p-5 text-sm text-muted">
        No research runs yet. Launch a backtest to populate run history.
      </div>
    );
  }

  return (
    <div className="overflow-hidden rounded-lg border border-line bg-white shadow-subtle">
      <div className="border-b border-line px-4 py-3">
        <h2 className="text-lg font-semibold text-ink">Run History</h2>
      </div>
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-line text-sm">
          <thead className="bg-slate-50 text-left text-xs uppercase tracking-wide text-muted">
            <tr>
              <th className="px-4 py-3">Run ID</th>
              <th className="px-4 py-3">Created</th>
              <th className="px-4 py-3">Strategy</th>
              <th className="px-4 py-3">Factors</th>
              <th className="px-4 py-3">Universe</th>
              <th className="px-4 py-3">Sharpe</th>
              <th className="px-4 py-3">Max DD</th>
              <th className="px-4 py-3">Final NAV</th>
              <th className="px-4 py-3">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-line">
            {runs.map((run) => (
              <tr key={run.run_id}>
                <td className="px-4 py-3 font-mono text-xs font-semibold text-accent">
                  <Link to={`/runs/${run.run_id}`}>{run.run_id}</Link>
                </td>
                <td className="px-4 py-3">{formatDateTime(run.created_at)}</td>
                <td className="px-4 py-3">{run.strategy_type ?? "N/A"}</td>
                <td className="max-w-64 truncate px-4 py-3">
                  {run.factor_names?.join(", ") ?? "N/A"}
                </td>
                <td className="px-4 py-3">{run.universe_size ?? "N/A"}</td>
                <td className="px-4 py-3">{formatNumber(run.metrics?.sharpe_ratio)}</td>
                <td className="px-4 py-3">{formatPercent(run.metrics?.maximum_drawdown)}</td>
                <td className="px-4 py-3">{formatMoney(run.metrics?.final_nav)}</td>
                <td className="px-4 py-3">
                  <StatusBadge
                    label={run.status ?? "unknown"}
                    tone={run.status === "succeeded" ? "success" : "neutral"}
                  />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
