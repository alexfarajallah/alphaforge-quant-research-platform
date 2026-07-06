import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import type { DailyReturnRow } from "../api/types";
import { formatMoney } from "../utils/formatters";

interface EquityCurveChartProps {
  returns: DailyReturnRow[];
}

export function EquityCurveChart({ returns }: EquityCurveChartProps) {
  if (returns.length === 0) {
    return <ChartEmptyState label="No equity curve data available." />;
  }

  return (
    <div className="h-80 rounded-lg border border-line bg-white p-4 shadow-subtle">
      <h3 className="mb-3 text-sm font-semibold text-ink">Equity Curve</h3>
      <ResponsiveContainer width="100%" height="90%">
        <LineChart data={returns}>
          <CartesianGrid stroke="#e5eaf2" strokeDasharray="3 3" />
          <XAxis dataKey="date" tick={{ fontSize: 11 }} minTickGap={30} />
          <YAxis
            tick={{ fontSize: 11 }}
            tickFormatter={(value: number) => formatMoney(value)}
            width={82}
          />
          <Tooltip formatter={(value: number) => [formatMoney(value), "NAV"]} />
          <Line type="monotone" dataKey="nav" stroke="#2563eb" strokeWidth={2} dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

function ChartEmptyState({ label }: { label: string }) {
  return (
    <div className="rounded-lg border border-dashed border-line bg-white p-5 text-sm text-muted">
      {label}
    </div>
  );
}
