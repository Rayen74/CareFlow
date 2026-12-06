/**
 * Single HTTP fetch wrapper for all backend API communication.
 *
 * Responsibilities:
 * - Resolves base URL from NEXT_PUBLIC_API_URL (default http://localhost:8000).
 * - Attaches Authorization: Bearer <token> when a token is present.
 * - Normalizes FastAPI 422 validation arrays and string error details into ApiError.
 * - Triggers a registered global 401 handler on unauthorized responses.
 *
 * Exports:
 * - API_BASE_URL
 * - setUnauthorizedHandler
 * - apiRequest
 */

import { getToken } from "@/lib/auth/session";
import { ApiError } from "@/types/api";

export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

type UnauthorizedHandler = () => void;

let onUnauthorized: UnauthorizedHandler | null = null;

/**
 * Register a global callback invoked whenever the API returns HTTP 401.
 * @param handler Callback to clear session and redirect to login, or null to unregister.
 */
export function setUnauthorizedHandler(
  handler: UnauthorizedHandler | null
): void {
  onUnauthorized = handler;
}

interface FastApiValidationItem {
  loc?: Array<string | number>;
  msg?: string;
}

interface FastApiErrorBody {
  detail?: string | FastApiValidationItem[];
}

function parseErrorBody(
  status: number,
  body: FastApiErrorBody | null
): ApiError {
  if (!body || body.detail === undefined) {
    return new ApiError(status, `Request failed with status ${status}`);
  }

  if (typeof body.detail === "string") {
    return new ApiError(status, body.detail);
  }

  if (Array.isArray(body.detail)) {
    const fieldErrors: Record<string, string> = {};
    const messages: string[] = [];

    for (const item of body.detail) {
      const msg = item.msg || "Invalid value";
      messages.push(msg);
      if (Array.isArray(item.loc) && item.loc.length > 0) {
        const field = String(item.loc[item.loc.length - 1]);
        if (field && !fieldErrors[field]) {
          fieldErrors[field] = msg;
        }
      }
    }

    return new ApiError(
      status,
      messages[0] || "Validation failed",
      fieldErrors
    );
  }

  return new ApiError(status, `Request failed with status ${status}`);
}

export interface RequestOptions {
  method?: "GET" | "POST" | "PATCH" | "PUT" | "DELETE";
  body?: unknown;
  formBody?: URLSearchParams;
  headers?: Record<string, string>;
  skipAuth?: boolean;
}

/**
 * Execute an HTTP request against the FlowCare backend API.
 * @param path Endpoint path starting with `/` (e.g. `/users/me`).
 * @param options Request method, body, headers, and auth options.
 * @returns Parsed JSON response typed as T.
 * @throws {ApiError} On non-2xx responses or network failures.
 */
export async function apiRequest<T>(
  path: string,
  options: RequestOptions = {}
): Promise<T> {
  const { method = "GET", body, formBody, headers = {}, skipAuth = false } =
    options;

  const requestHeaders: Record<string, string> = { ...headers };

  if (!skipAuth) {
    const token = getToken();
    if (token) {
      requestHeaders["Authorization"] = `Bearer ${token}`;
    }
  }

  let requestBody: BodyInit | undefined;
  if (formBody) {
    requestHeaders["Content-Type"] = "application/x-www-form-urlencoded";
    requestBody = formBody.toString();
  } else if (body !== undefined) {
    requestHeaders["Content-Type"] = "application/json";
    requestBody = JSON.stringify(body);
  }

  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      method,
      headers: requestHeaders,
      body: requestBody,
    });
  } catch {
    throw new ApiError(0, "Network error. Please check your connection.");
  }

  if (response.status === 401 && !skipAuth && onUnauthorized) {
    onUnauthorized();
  }

  const contentType = response.headers.get("content-type") || "";
  const isJson = contentType.includes("application/json");
  const parsedBody = isJson ? await response.json().catch(() => null) : null;

  if (!response.ok) {
    throw parseErrorBody(
      response.status,
      parsedBody as FastApiErrorBody | null
    );
  }

  return parsedBody as T;
}
