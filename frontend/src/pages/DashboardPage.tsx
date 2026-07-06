import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";

import { ApiError } from "../api/client";
import {
  getFactors,
  getHealth,
  getPlatformMetrics,
  getReady,
  getResearchArtifacts,
  getResearchReturns,
  getResearchRun,
  getResearchWeights,
  listResearchRuns,
  startResearchRun,
} from "../api/researchApi";
import type {
  ArtifactInfo,
  DailyReturnRow,
  FactorInfo,
  PerformanceMetrics,
  PlatformMetricsResponse,
  ReadyResponse,
  ResearchConfig,
  ResearchRunDetail,
  RunHistoryItem,
  StrategyType,
  PortfolioWeightRow,
} from "../api/types";
import { ArtifactLinks } from "../components/ArtifactLinks";
import { DrawdownChart } from "../components/DrawdownChart";
import { EquityCurveChart } from "../components/EquityCurveChart";
import { ErrorState } from "../components/ErrorState";
import { LoadingState } from "../components/LoadingState";
import { MetricCard } from "../components/MetricCard";
import { MetricsGrid } from "../components/MetricsGrid";
import { PortfolioWeightsTable } from "../components/PortfolioWeightsTable";
import { ResearchRunForm } from "../components/ResearchRunForm";
import { RunHistoryTable } from "../components/RunHistoryTable";
import { StatusBadge } from "../components/StatusBadge";
import { formatSeconds } from "../utils/formatters";

interface PlatformState {
  healthStatus?: string;
  ready?: ReadyResponse;
  metrics?: PlatformMetricsResponse;
}

interface RunBundle {
  detail: ResearchRunDetail;
  returns: DailyReturnRow[];
  weights: PortfolioWeightRow[];
  artifacts: ArtifactInfo[];
}

export function DashboardPage() {
  const [platform, setPlatform] = useState<PlatformState>({});
  const [factors, setFactors] = useState<FactorInfo[]>([]);
  const [history, setHistory] = useState<RunHistoryItem[]>([]);
  const [selectedRun, setSelectedRun] = useState<RunBundle | null>(null);
  const [isLoadingPlatform, setIsLoadingPlatform] = useState(true);
  const [isRunning, setIsRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);

  useEffect(() => {
    void loadInitialData();
  }, []);

  async function loadInitialData() {
    setIsLoadingPlatform(true);
    setError(null);
    try {
      const [health, ready, metrics, factorResponse, historyResponse] = await Promise.all([
        getHealth(),
        getReady(),
        getPlatformMetrics(),
        getFactors(),
        listResearchRuns(),
      ]);

      setPlatform({
        healthStatus: health.status,
        ready,
        metrics,
      });
      setFactors(factorResponse.factors);
      setHistory(historyResponse.runs);
    } catch (caughtError) {
      setError(errorMessage(caughtError));
    } finally {
      setIsLoadingPlatform(false);
    }
  }

  async function handleRunSubmit(config: ResearchConfig) {
    setIsRunning(true);
    setError(null);
    setSuccessMessage(null);
    try {
      const response = await startResearchRun(config);
      const bundle = await loadRunBundle(response.run_id);
      const historyResponse = await listResearchRuns();
      setSelectedRun(bundle);
      setHistory(historyResponse.runs);
      setSuccessMessage(`Run ${response.run_id} completed and artifacts were saved.`);
    } catch (caughtError) {
      setError(errorMessage(caughtError));
    } finally {
      setIsRunning(false);
    }
  }

  async function loadRunBundle(runId: string): Promise<RunBundle> {
    const [detail, returnsResponse, weightsResponse, artifactsResponse] = await Promise.all([
      getResearchRun(runId),
      getResearchReturns(runId),
      getResearchWeights(runId),
      getResearchArtifacts(runId),
    ]);
    return {
      detail,
      returns: returnsResponse.returns,
      weights: weightsResponse.weights,
      artifacts: artifactsResponse.artifacts,
    };
  }

  const latestMetrics: PerformanceMetrics | undefined = useMemo(
    () => selectedRun?.detail.metrics,
    [selectedRun],
  );

  return (
    <div className="space-y-6">
      <section className="flex flex-col justify-between gap-4 rounded-lg border border-line bg-white p-6 shadow-subtle md:flex-row md:items-center">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-ink">
            AlphaForge Research Dashboard
          </h1>
          <p className="mt-2 max-w-3xl text-sm text-muted">
            Launch backend research runs, inspect risk/performance metrics, and review artifacts
            from the FastAPI research platform.
          </p>
        </div>
        {selectedRun ? (
          <Link
            to={`/runs/${selectedRun.detail.metadata.run_id}`}
            className="rounded-md border border-line px-4 py-2 text-sm font-semibold text-ink hover:bg-slate-50"
          >
            Open Run Detail
          </Link>
        ) : null}
      </section>

      {error ? <ErrorState message={error} /> : null}
      {successMessage ? (
        <div className="rounded-lg border border-emerald-200 bg-emerald-50 p-4 text-sm text-emerald-800">
          {successMessage}
        </div>
      ) : null}

      <section className="space-y-3">
        <h2 className="text-lg font-semibold text-ink">Platform Status</h2>
        {isLoadingPlatform ? (
          <LoadingState label="Loading platform status..." />
        ) : (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
            <MetricCard value={platform.healthStatus ?? "unknown"} label="API Status" />
            <div className="rounded-lg border border-line bg-white p-4 shadow-subtle">
              <p className="text-sm font-medium text-muted">Database</p>
              <div className="mt-3">
                <StatusBadge
                  label={platform.ready?.database_connected ? "connected" : "not ready"}
                  tone={platform.ready?.database_connected ? "success" : "danger"}
                />
              </div>
            </div>
            <MetricCard
              value={formatSeconds(platform.metrics?.uptime_seconds)}
              label="Uptime"
            />
            <MetricCard
              value={platform.metrics?.registered_factors.length}
              label="Registered Factors"
              format="integer"
            />
            <MetricCard
              value={platform.metrics?.available_endpoints.length}
              label="Endpoint Count"
              format="integer"
            />
          </div>
        )}
      </section>

      <div className="grid gap-6 xl:grid-cols-[minmax(0,0.95fr)_minmax(0,1.05fr)]">
        <ResearchRunForm
          availableFactors={factors}
          isSubmitting={isRunning}
          onSubmit={handleRunSubmit}
        />

        <section className="space-y-4">
          <div>
            <h2 className="text-lg font-semibold text-ink">Results Summary</h2>
            <p className="mt-1 text-sm text-muted">
              Populated after a research run completes. Values come from backend metrics.
            </p>
          </div>
          {isRunning ? <LoadingState label="Backend research run in progress..." /> : null}
          <MetricsGrid metrics={latestMetrics} />
        </section>
      </div>

      <section className="grid gap-6 lg:grid-cols-2">
        <EquityCurveChart returns={selectedRun?.returns ?? []} />
        <DrawdownChart returns={selectedRun?.returns ?? []} />
      </section>

      <section className="grid gap-6 xl:grid-cols-[minmax(0,1.2fr)_minmax(320px,0.8fr)]">
        <PortfolioWeightsTable weights={selectedRun?.weights ?? []} />
        <ArtifactLinks artifacts={selectedRun?.artifacts ?? []} />
      </section>

      <RunHistoryTable runs={history} />
    </div>
  );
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
