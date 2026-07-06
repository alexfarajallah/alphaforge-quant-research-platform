import axios, { AxiosError } from "axios";

import type { ApiErrorPayload } from "./types";

const baseURL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

export class ApiError extends Error {
  readonly status?: number;

  constructor(message: string, status?: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

export const apiClient = axios.create({
  baseURL,
  timeout: 120_000,
  headers: {
    "Content-Type": "application/json",
  },
});

export function toApiError(error: unknown, fallbackMessage: string): ApiError {
  if (axios.isAxiosError(error)) {
    const axiosError = error as AxiosError<ApiErrorPayload>;
    const status = axiosError.response?.status;
    const detail = axiosError.response?.data?.detail;
    const message = detail ?? axiosError.message ?? fallbackMessage;

    if (status === 404) {
      return new ApiError(`${fallbackMessage}: endpoint or run was not found.`, status);
    }
    if (!axiosError.response) {
      return new ApiError(
        `${fallbackMessage}: backend is unreachable at ${baseURL}.`,
        status,
      );
    }
    return new ApiError(message, status);
  }

  if (error instanceof Error) {
    return new ApiError(error.message);
  }
  return new ApiError(fallbackMessage);
}

export function apiBaseUrl(): string {
  return baseURL;
}
