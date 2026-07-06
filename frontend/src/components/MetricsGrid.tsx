import type { PerformanceMetrics } from "../api/types";
import { MetricCard } from "./MetricCard";

interface MetricsGridProps {
  metrics?: PerformanceMetrics;
}

export function MetricsGrid({ metrics }: MetricsGridProps) {
  if (!metrics) {
    return (
      <div className="rounded-lg border border-dashed border-line bg-white p-5 text-sm text-muted">
        No run metrics available yet.
      </div>
    );
  }

  return (
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
      <MetricCard label="Total Return" value={metrics.total_return} format="percent" />
      <MetricCard label="CAGR" value={metrics.cagr} format="percent" />
      <MetricCard label="Sharpe Ratio" value={metrics.sharpe_ratio} format="number" />
      <MetricCard label="Volatility" value={metrics.annualized_volatility} format="percent" />
      <MetricCard label="Max Drawdown" value={metrics.maximum_drawdown} format="percent" />
      <MetricCard label="Calmar Ratio" value={metrics.calmar_ratio} format="number" />
      <MetricCard label="Win Rate" value={metrics.win_rate} format="percent" />
      <MetricCard label="Average Turnover" value={metrics.average_turnover} format="percent" />
      <MetricCard
        label="Total Transaction Costs"
        value={metrics.total_transaction_costs}
        format="percent"
      />
      <MetricCard label="Final NAV" value={metrics.final_nav} format="money" />
    </div>
  );
}
