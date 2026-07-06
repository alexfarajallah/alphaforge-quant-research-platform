export type StrategyType = "long_only" | "long_short";
export type RebalanceFrequency = "daily" | "weekly" | "monthly";

export interface StrategyConfig {
  type: StrategyType;
  top_n: number;
  rebalance: RebalanceFrequency;
  transaction_cost_bps: number;
  starting_capital: number;
}

export interface OutputConfig {
  directory: string;
}

export interface ResearchConfig {
  universe: string[];
  start_date: string;
  end_date: string;
  factors: string[];
  strategy: StrategyConfig;
  output: OutputConfig;
}

export interface ResearchRunResponse {
  run_id: string;
  artifact_path: string;
  metrics: PerformanceMetrics;
}

export type PerformanceMetrics = Partial<Record<MetricKey, number>> & Record<string, number | undefined>;

export type MetricKey =
  | "total_return"
  | "cagr"
  | "annualized_volatility"
  | "sharpe_ratio"
  | "sortino_ratio"
  | "maximum_drawdown"
  | "calmar_ratio"
  | "win_rate"
  | "average_daily_return"
  | "best_day"
  | "worst_day"
  | "average_turnover"
  | "total_transaction_costs"
  | "final_nav";

export interface HealthResponse {
  status: string;
}

export interface ReadyResponse {
  status: string;
  database_connected: boolean;
}

export interface PlatformMetricsResponse {
  uptime_seconds: number;
  registered_factors: string[];
  available_endpoints: string[];
  database_connected: boolean;
}

export interface FactorInfo {
  name: string;
  lookback: number;
  description: string;
}

export interface FactorsResponse {
  factors: FactorInfo[];
}

export interface RunMetadata {
  run_id: string;
  created_at: string;
  python_version?: string;
  universe_size?: number;
  date_range?: {
    start_date: string;
    end_date: string;
  };
  factor_names?: string[];
  strategy_type?: string;
  git_commit_hash?: string;
  execution_time_seconds?: number;
}

export interface ResearchRunDetail {
  metadata: RunMetadata;
  config?: ResearchConfig;
  metrics: PerformanceMetrics;
}

export interface DailyReturnRow {
  date: string;
  gross_return?: number;
  transaction_cost?: number;
  net_return?: number;
  nav: number;
  turnover?: number;
  drawdown?: number;
}

export interface ReturnsResponse {
  run_id: string;
  returns: DailyReturnRow[];
}

export interface PortfolioWeightRow {
  date: string;
  symbol: string;
  weight: number;
  signal_date?: string;
}

export interface WeightsResponse {
  run_id: string;
  weights: PortfolioWeightRow[];
}

export interface ArtifactInfo {
  name: string;
  path: string;
  url?: string;
}

export interface ArtifactsResponse {
  run_id: string;
  artifacts: ArtifactInfo[];
}

export interface RunHistoryItem {
  run_id: string;
  created_at: string;
  strategy_type?: string;
  factor_names?: string[];
  universe_size?: number;
  status?: string;
  artifact_path?: string;
  metrics?: PerformanceMetrics;
}

export interface RunHistoryResponse {
  runs: RunHistoryItem[];
}

export interface ApiErrorPayload {
  error?: string;
  detail?: string;
}
