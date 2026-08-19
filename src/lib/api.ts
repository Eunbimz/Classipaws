/**
 * Centralized API client for communicating with the FastAPI backend.
 * Handles base URL, auth headers, and 401 token expiry.
 */

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

/**
 * Get the stored JWT token from localStorage.
 */
export function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("classipaws_token");
}

/**
 * Store a JWT token in localStorage.
 */
export function setToken(token: string): void {
  localStorage.setItem("classipaws_token", token);
}

/**
 * Remove the JWT token from localStorage.
 */
export function clearToken(): void {
  localStorage.removeItem("classipaws_token");
}

/**
 * Typed API error with status code and detail message.
 */
export class ApiError extends Error {
  constructor(public status: number, public detail: string) {
    super(detail);
    this.name = "ApiError";
  }
}

/**
 * Generic fetch wrapper that:
 *  - Prepends the API base URL
 *  - Attaches the Bearer token if available
 *  - Parses JSON responses
 *  - Throws ApiError on non-OK responses
 */
export async function fetchApi<T = unknown>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const token = getToken();
  const headers = new Headers(options.headers);

  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  // Only set Content-Type for non-FormData bodies
  if (options.body && !(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    let detail = "An unexpected error occurred";
    try {
      const errorBody = await response.json();
      detail = errorBody.detail || detail;
    } catch {
      // Response body wasn't JSON
    }
    throw new ApiError(response.status, detail);
  }

  // 204 No Content — return undefined
  if (response.status === 204) {
    return undefined as T;
  }

  return response.json() as Promise<T>;
}
