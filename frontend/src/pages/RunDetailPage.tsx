import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import { ApiError } from "../api/client";
import {
  getResearchArtifacts,
  getResearchReturns,
  getResearchRun,
  getResearchWeights,
} from "../api/researchApi";
import type {
  ArtifactInfo,
  DailyReturnRow,
  PortfolioWeightRow,
  ResearchRunDetail,
} from "../api/types";
import { ArtifactLinks } from "../components/ArtifactLinks";
import { DrawdownChart } from "../components/DrawdownChart";
import { EquityCurveChart } from "../components/EquityCurveChart";
import { ErrorState } from "../components/ErrorState";
import { LoadingState } from "../components/LoadingState";
import { MetricsGrid } from "../components/MetricsGrid";
import { PortfolioWeightsTable } from "../components/PortfolioWeightsTable";
import { StatusBadge } from "../components/StatusBadge";
import { formatDateTime, formatSeconds } from "../utils/formatters";

export function RunDetailPage() {
  const { runId } = useParams<{ runId: string }>();
  const [detail, setDetail] = useState<ResearchRunDetail | null>(null);
  const [returns, setReturns] = useState<DailyReturnRow[]>([]);
  const [weights, setWeights] = useState<PortfolioWeightRow[]>([]);
  const [artifacts, setArtifacts] = useState<ArtifactInfo[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!runId) {
      setError("No run id was provided.");
      setIsLoading(false);
      return;
    }
    void loadRun(runId);
  }, [runId]);

  async function loadRun(id: string) {
    setIsLoading(true);
    setError(null);
    try {
      const [runDetail, returnsResponse, weightsResponse, artifactsResponse] = await Promise.all([
        getResearchRun(id),
        getResearchReturns(id),
        getResearchWeights(id),
        getResearchArtifacts(id),
      ]);
      setDetail(runDetail);
      setReturns(returnsResponse.returns);
      setWeights(weightsResponse.weights);
      setArtifacts(artifactsResponse.artifacts);
    } catch (caughtError) {
      setError(errorMessage(caughtError));
    } finally {
      setIsLoading(false);
    }
  }

  if (isLoading) {
    return <LoadingState label="Loading run detail..." />;
  }

  if (error) {
    return <ErrorState message={error} />;
  }

  if (!detail) {
    return <ErrorState message="Run detail was not returned by the backend." />;
  }

  const metadata = detail.metadata;
  const config = detail.config;

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-4 rounded-lg border border-line bg-white p-6 shadow-subtle md:flex-row md:items-start">
        <div>
          <Link to="/" className="text-sm font-semibold text-accent">
            Back to dashboard
          </Link>
          <h1 className="mt-3 text-2xl font-semibold tracking-tight text-ink">
            Run {metadata.run_id}
          </h1>
          <p className="mt-2 text-sm text-muted">
            Created {formatDateTime(metadata.created_at)}. Strategy{" "}
            <span className="font-semibold text-ink">{metadata.strategy_type ?? "N/A"}</span>.
          </p>
        </div>
        <StatusBadge label="succeeded" tone="success" />
      </div>

      <section className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <InfoCard label="Universe Size" value={String(metadata.universe_size ?? "N/A")} />
        <InfoCard label="Factors" value={metadata.factor_names?.join(", ") ?? "N/A"} />
        <InfoCard label="Date Range" value={dateRangeLabel(metadata)} />
        <InfoCard label="Runtime" value={formatSeconds(metadata.execution_time_seconds)} />
      </section>

      {config ? (
        <section className="rounded-lg border border-line bg-white p-5 shadow-subtle">
          <h2 className="text-lg font-semibold text-ink">Config Summary</h2>
          <dl className="mt-4 grid gap-3 text-sm md:grid-cols-2 lg:grid-cols-3">
            <SummaryItem label="Universe" value={config.universe.join(", ")} />
            <SummaryItem label="Factors" value={config.factors.join(", ")} />
            <SummaryItem label="Strategy" value={config.strategy.type} />
            <SummaryItem label="Top N" value={String(config.strategy.top_n)} />
            <SummaryItem label="Rebalance" value={config.strategy.rebalance} />
            <SummaryItem
              label="Transaction Cost"
              value={`${config.strategy.transaction_cost_bps} bps`}
            />
          </dl>
        </section>
      ) : null}

      <section className="space-y-3">
        <h2 className="text-lg font-semibold text-ink">Metrics</h2>
        <MetricsGrid metrics={detail.metrics} />
      </section>

      <section className="grid gap-6 lg:grid-cols-2">
        <EquityCurveChart returns={returns} />
        <DrawdownChart returns={returns} />
      </section>

      <section className="grid gap-6 xl:grid-cols-[minmax(0,1.2fr)_minmax(320px,0.8fr)]">
        <PortfolioWeightsTable weights={weights} />
        <ArtifactLinks artifacts={artifacts} />
      </section>
    </div>
  );
}

function InfoCard({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-lg border border-line bg-white p-4 shadow-subtle">
      <p className="text-sm font-medium text-muted">{label}</p>
      <p className="mt-2 text-sm font-semibold text-ink">{value}</p>
    </div>
  );
}

function SummaryItem({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <dt className="text-xs uppercase tracking-wide text-muted">{label}</dt>
      <dd className="mt-1 font-medium text-ink">{value}</dd>
    </div>
  );
}

function dateRangeLabel(metadata: ResearchRunDetail["metadata"]): string {
  if (!metadata.date_range) {
    return "N/A";
  }
  return `${metadata.date_range.start_date} to ${metadata.date_range.end_date}`;
}

function errorMessage(error: unknown): string {
  if (error instanceof ApiError) {
    return error.message;
  }
  if (error instanceof Error) {
    return error.message;
  }
  return "Unexpected frontend error.";
}
