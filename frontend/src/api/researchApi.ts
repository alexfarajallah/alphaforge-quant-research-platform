import { apiClient, toApiError } from "./client";
import type {
  ArtifactsResponse,
  FactorsResponse,
  HealthResponse,
  PlatformMetricsResponse,
  ReadyResponse,
  ResearchConfig,
  ResearchRunDetail,
  ResearchRunResponse,
  ReturnsResponse,
  RunHistoryResponse,
  WeightsResponse,
} from "./types";

export async function getHealth(): Promise<HealthResponse> {
  try {
    const response = await apiClient.get<HealthResponse>("/health");
    return response.data;
  } catch (error) {
    throw toApiError(error, "Unable to load API health");
  }
}

export async function getReady(): Promise<ReadyResponse> {
  try {
    const response = await apiClient.get<ReadyResponse>("/ready");
    return response.data;
  } catch (error) {
    throw toApiError(error, "Unable to load readiness");
  }
}

export async function getPlatformMetrics(): Promise<PlatformMetricsResponse> {
  try {
    const response = await apiClient.get<PlatformMetricsResponse>("/metrics");
    return response.data;
  } catch (error) {
    throw toApiError(error, "Unable to load platform metrics");
  }
}

export async function getFactors(): Promise<FactorsResponse> {
  try {
    const response = await apiClient.get<FactorsResponse>("/factors");
    return response.data;
  } catch (error) {
    throw toApiError(error, "Unable to load factors");
  }
}

export async function startResearchRun(config: ResearchConfig): Promise<ResearchRunResponse> {
  try {
    const response = await apiClient.post<ResearchRunResponse>("/research/runs", config);
    return response.data;
  } catch (error) {
    throw toApiError(error, "Unable to start research run");
  }
}

export async function listResearchRuns(): Promise<RunHistoryResponse> {
  try {
    const response = await apiClient.get<RunHistoryResponse>("/research/runs");
    return response.data;
  } catch (error) {
    throw toApiError(error, "Unable to load run history");
  }
}

export async function getResearchRun(runId: string): Promise<ResearchRunDetail> {
  try {
    const response = await apiClient.get<ResearchRunDetail>(`/research/runs/${runId}`);
    return response.data;
  } catch (error) {
    throw toApiError(error, "Unable to load research run");
  }
}

export async function getResearchReturns(runId: string): Promise<ReturnsResponse> {
  try {
    const response = await apiClient.get<ReturnsResponse>(`/research/runs/${runId}/returns`);
    return response.data;
  } catch (error) {
    throw toApiError(error, "Unable to load run returns");
  }
}

export async function getResearchWeights(
  runId: string,
  latest = false,
): Promise<WeightsResponse> {
  try {
    const response = await apiClient.get<WeightsResponse>(`/research/runs/${runId}/weights`, {
      params: { latest },
    });
    return response.data;
  } catch (error) {
    throw toApiError(error, "Unable to load portfolio weights");
  }
}

export async function getResearchArtifacts(runId: string): Promise<ArtifactsResponse> {
  try {
    const response = await apiClient.get<ArtifactsResponse>(`/research/runs/${runId}/artifacts`);
    return response.data;
  } catch (error) {
    throw toApiError(error, "Unable to load artifacts");
  }
}
