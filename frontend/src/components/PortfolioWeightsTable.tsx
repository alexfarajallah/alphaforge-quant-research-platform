import type { PortfolioWeightRow } from "../api/types";
import { formatPercent } from "../utils/formatters";

interface PortfolioWeightsTableProps {
  weights: PortfolioWeightRow[];
}

export function PortfolioWeightsTable({ weights }: PortfolioWeightsTableProps) {
  if (weights.length === 0) {
    return (
      <div className="rounded-lg border border-dashed border-line bg-white p-5 text-sm text-muted">
        No portfolio weights available yet.
      </div>
    );
  }

  const recentWeights = [...weights]
    .sort((left, right) => right.date.localeCompare(left.date))
    .slice(0, 60);

  return (
    <div className="overflow-hidden rounded-lg border border-line bg-white shadow-subtle">
      <div className="border-b border-line px-4 py-3">
        <h3 className="text-sm font-semibold text-ink">Portfolio Weights</h3>
        <p className="mt-1 text-xs text-muted">Most recent active weights returned by the backend.</p>
      </div>
      <div className="max-h-96 overflow-auto">
        <table className="min-w-full divide-y divide-line text-sm">
          <thead className="sticky top-0 bg-slate-50 text-left text-xs uppercase tracking-wide text-muted">
            <tr>
              <th className="px-4 py-3">Date</th>
              <th className="px-4 py-3">Symbol</th>
              <th className="px-4 py-3">Weight</th>
              <th className="px-4 py-3">Signal date</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-line">
            {recentWeights.map((row) => (
              <tr key={`${row.date}-${row.symbol}-${row.signal_date}`}>
                <td className="px-4 py-3">{row.date}</td>
                <td className="px-4 py-3 font-semibold text-ink">{row.symbol}</td>
                <td className="px-4 py-3">{formatPercent(row.weight)}</td>
                <td className="px-4 py-3 text-muted">{row.signal_date ?? "N/A"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
