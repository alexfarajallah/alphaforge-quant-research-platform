import { formatInteger, formatMoney, formatNumber, formatPercent } from "../utils/formatters";

interface MetricCardProps {
  label: string;
  value: number | string | undefined;
  format?: "percent" | "money" | "number" | "integer" | "text";
  helper?: string;
}

export function MetricCard({ label, value, format = "text", helper }: MetricCardProps) {
  const displayValue = formatMetricValue(value, format);

  return (
    <div className="rounded-lg border border-line bg-white p-4 shadow-subtle">
      <p className="text-sm font-medium text-muted">{label}</p>
      <p className="mt-2 text-2xl font-semibold tracking-tight text-ink">{displayValue}</p>
      {helper ? <p className="mt-1 text-xs text-muted">{helper}</p> : null}
    </div>
  );
}

function formatMetricValue(
  value: number | string | undefined,
  format: NonNullable<MetricCardProps["format"]>,
): string {
  if (typeof value === "string") {
    return value;
  }
  if (format === "percent") {
    return formatPercent(value);
  }
  if (format === "money") {
    return formatMoney(value);
  }
  if (format === "integer") {
    return formatInteger(value);
  }
  if (format === "number") {
    return formatNumber(value);
  }
  return value === undefined ? "N/A" : String(value);
}
