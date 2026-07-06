import type { FactorInfo } from "../api/types";

interface FactorSelectorProps {
  availableFactors: FactorInfo[];
  selectedFactors: string[];
  onChange: (factors: string[]) => void;
}

const fallbackFactors: FactorInfo[] = [
  { name: "momentum_20", lookback: 20, description: "20-day adjusted-close momentum" },
  { name: "momentum_60", lookback: 60, description: "60-day adjusted-close momentum" },
  { name: "mean_reversion_5", lookback: 5, description: "Negative 5-day return" },
  { name: "volatility_20", lookback: 20, description: "20-day realized volatility" },
  { name: "volume_surprise", lookback: 20, description: "Volume versus 20-day average" },
  { name: "ma_trend_50", lookback: 50, description: "Price versus 50-day moving average" },
];

export function FactorSelector({
  availableFactors,
  selectedFactors,
  onChange,
}: FactorSelectorProps) {
  const factors = availableFactors.length > 0 ? availableFactors : fallbackFactors;

  function toggleFactor(name: string) {
    if (selectedFactors.includes(name)) {
      onChange(selectedFactors.filter((factor) => factor !== name));
      return;
    }
    onChange([...selectedFactors, name]);
  }

  return (
    <div className="grid gap-2 sm:grid-cols-2">
      {factors.map((factor) => (
        <label
          key={factor.name}
          className="flex cursor-pointer gap-3 rounded-md border border-line bg-white p-3 text-sm"
        >
          <input
            type="checkbox"
            className="mt-1 h-4 w-4 rounded border-line text-accent"
            checked={selectedFactors.includes(factor.name)}
            onChange={() => toggleFactor(factor.name)}
          />
          <span>
            <span className="block font-semibold text-ink">{factor.name}</span>
            <span className="text-xs text-muted">{factor.description}</span>
          </span>
        </label>
      ))}
    </div>
  );
}
