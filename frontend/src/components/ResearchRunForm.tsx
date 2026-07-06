import { useState } from "react";

import type { FactorInfo, RebalanceFrequency, ResearchConfig, StrategyType } from "../api/types";
import { FactorSelector } from "./FactorSelector";

const defaultUniverse = ["AAPL", "MSFT", "AMZN", "GOOGL", "META", "NVDA", "JPM", "XOM", "UNH", "SPY"];

interface ResearchRunFormProps {
  availableFactors: FactorInfo[];
  isSubmitting: boolean;
  onSubmit: (config: ResearchConfig) => Promise<void> | void;
}

interface FormState {
  universe: string[];
  startDate: string;
  endDate: string;
  factors: string[];
  strategyType: StrategyType;
  topN: number;
  rebalance: RebalanceFrequency;
  transactionCostBps: number;
  startingCapital: number;
}

export function ResearchRunForm({
  availableFactors,
  isSubmitting,
  onSubmit,
}: ResearchRunFormProps) {
  const [form, setForm] = useState<FormState>({
    universe: defaultUniverse,
    startDate: "2020-01-01",
    endDate: "2024-12-31",
    factors: ["momentum_20", "momentum_60", "mean_reversion_5"],
    strategyType: "long_short",
    topN: 3,
    rebalance: "weekly",
    transactionCostBps: 5,
    startingCapital: 100_000,
  });
  const [errors, setErrors] = useState<string[]>([]);

  function toggleUniverse(symbol: string) {
    setForm((current) => ({
      ...current,
      universe: current.universe.includes(symbol)
        ? current.universe.filter((item) => item !== symbol)
        : [...current.universe, symbol],
    }));
  }

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const validationErrors = validateForm(form);
    setErrors(validationErrors);
    if (validationErrors.length > 0) {
      return;
    }

    await onSubmit({
      universe: form.universe,
      start_date: form.startDate,
      end_date: form.endDate,
      factors: form.factors,
      strategy: {
        type: form.strategyType,
        top_n: form.topN,
        rebalance: form.rebalance,
        transaction_cost_bps: form.transactionCostBps,
        starting_capital: form.startingCapital,
      },
      output: {
        directory: "artifacts/runs",
      },
    });
  }

  return (
    <form
      noValidate
      onSubmit={handleSubmit}
      className="space-y-5 rounded-lg border border-line bg-white p-5 shadow-subtle"
    >
      <div>
        <h2 className="text-lg font-semibold text-ink">Research Run Form</h2>
        <p className="mt-1 text-sm text-muted">
          Configure a backend research run. Metrics and portfolio results are computed by FastAPI.
        </p>
      </div>

      {errors.length > 0 ? (
        <div className="rounded-md border border-red-200 bg-red-50 p-3 text-sm text-red-800">
          <p className="font-semibold">Check the run configuration</p>
          <ul className="mt-1 list-disc space-y-1 pl-5">
            {errors.map((error) => (
              <li key={error}>{error}</li>
            ))}
          </ul>
        </div>
      ) : null}

      <fieldset>
        <legend className="mb-2 text-sm font-semibold text-ink">Universe</legend>
        <div className="grid grid-cols-2 gap-2 sm:grid-cols-5">
          {defaultUniverse.map((symbol) => (
            <label key={symbol} className="flex items-center gap-2 text-sm">
              <input
                type="checkbox"
                checked={form.universe.includes(symbol)}
                onChange={() => toggleUniverse(symbol)}
                className="h-4 w-4 rounded border-line text-accent"
              />
              {symbol}
            </label>
          ))}
        </div>
      </fieldset>

      <div className="grid gap-4 md:grid-cols-2">
        <label className="text-sm font-medium text-ink">
          Start date
          <input
            type="date"
            value={form.startDate}
            onChange={(event) => setForm({ ...form, startDate: event.target.value })}
            className="mt-1 w-full rounded-md border border-line px-3 py-2"
          />
        </label>
        <label className="text-sm font-medium text-ink">
          End date
          <input
            type="date"
            value={form.endDate}
            onChange={(event) => setForm({ ...form, endDate: event.target.value })}
            className="mt-1 w-full rounded-md border border-line px-3 py-2"
          />
        </label>
      </div>

      <fieldset>
        <legend className="mb-2 text-sm font-semibold text-ink">Factors</legend>
        <FactorSelector
          availableFactors={availableFactors}
          selectedFactors={form.factors}
          onChange={(factors) => setForm({ ...form, factors })}
        />
      </fieldset>

      <div className="grid gap-4 md:grid-cols-3">
        <label className="text-sm font-medium text-ink">
          Strategy type
          <select
            value={form.strategyType}
            onChange={(event) =>
              setForm({ ...form, strategyType: event.target.value as StrategyType })
            }
            className="mt-1 w-full rounded-md border border-line px-3 py-2"
          >
            <option value="long_only">long_only</option>
            <option value="long_short">long_short</option>
          </select>
        </label>
        <label className="text-sm font-medium text-ink">
          Rebalance
          <select
            value={form.rebalance}
            onChange={(event) =>
              setForm({ ...form, rebalance: event.target.value as RebalanceFrequency })
            }
            className="mt-1 w-full rounded-md border border-line px-3 py-2"
          >
            <option value="daily">daily</option>
            <option value="weekly">weekly</option>
            <option value="monthly">monthly</option>
          </select>
        </label>
        <label className="text-sm font-medium text-ink">
          Top N
          <input
            type="number"
            min={1}
            value={form.topN}
            onChange={(event) => setForm({ ...form, topN: Number(event.target.value) })}
            className="mt-1 w-full rounded-md border border-line px-3 py-2"
          />
        </label>
        <label className="text-sm font-medium text-ink">
          Transaction cost bps
          <input
            type="number"
            min={0}
            value={form.transactionCostBps}
            onChange={(event) =>
              setForm({ ...form, transactionCostBps: Number(event.target.value) })
            }
            className="mt-1 w-full rounded-md border border-line px-3 py-2"
          />
        </label>
        <label className="text-sm font-medium text-ink md:col-span-2">
          Starting capital
          <input
            type="number"
            min={1}
            value={form.startingCapital}
            onChange={(event) =>
              setForm({ ...form, startingCapital: Number(event.target.value) })
            }
            className="mt-1 w-full rounded-md border border-line px-3 py-2"
          />
        </label>
      </div>

      <button
        type="submit"
        disabled={isSubmitting}
        className="inline-flex rounded-md bg-accent px-4 py-2 text-sm font-semibold text-white disabled:cursor-not-allowed disabled:bg-slate-400"
      >
        {isSubmitting ? "Running..." : "Run Research Backtest"}
      </button>
    </form>
  );
}

function validateForm(form: FormState): string[] {
  const errors: string[] = [];
  if (form.universe.length === 0) {
    errors.push("Select at least one symbol.");
  }
  if (form.factors.length === 0) {
    errors.push("Select at least one factor.");
  }
  if (new Date(form.startDate) > new Date(form.endDate)) {
    errors.push("Start date must be before end date.");
  }
  if (!Number.isFinite(form.topN) || form.topN < 1) {
    errors.push("top_n must be at least 1.");
  }
  if (!Number.isFinite(form.startingCapital) || form.startingCapital <= 0) {
    errors.push("starting capital must be greater than 0.");
  }
  if (!Number.isFinite(form.transactionCostBps) || form.transactionCostBps < 0) {
    errors.push("transaction cost bps cannot be negative.");
  }
  return errors;
}
