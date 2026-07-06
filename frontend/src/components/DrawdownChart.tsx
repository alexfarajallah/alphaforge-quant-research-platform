import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import type { DailyReturnRow } from "../api/types";
import { formatPercent } from "../utils/formatters";

interface DrawdownChartProps {
  returns: DailyReturnRow[];
}

export function DrawdownChart({ returns }: DrawdownChartProps) {
  const rowsWithDrawdown = returns.filter((row) => row.drawdown !== undefined);

  if (rowsWithDrawdown.length === 0) {
    return (
      <div className="rounded-lg border border-dashed border-line bg-white p-5 text-sm text-muted">
        No drawdown data returned by the backend yet.
      </div>
    );
  }

  return (
    <div className="h-80 rounded-lg border border-line bg-white p-4 shadow-subtle">
      <h3 className="mb-3 text-sm font-semibold text-ink">Drawdown Curve</h3>
      <ResponsiveContainer width="100%" height="90%">
        <AreaChart data={rowsWithDrawdown}>
          <CartesianGrid stroke="#e5eaf2" strokeDasharray="3 3" />
          <XAxis dataKey="date" tick={{ fontSize: 11 }} minTickGap={30} />
          <YAxis
            tick={{ fontSize: 11 }}
            tickFormatter={(value: number) => formatPercent(value)}
            width={72}
          />
          <Tooltip formatter={(value: number) => [formatPercent(value), "Drawdown"]} />
          <Area
            type="monotone"
            dataKey="drawdown"
            stroke="#dc2626"
            fill="#fee2e2"
            strokeWidth={2}
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
