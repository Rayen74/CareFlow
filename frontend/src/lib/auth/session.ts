/**
 * Token storage abstraction for client-side authentication state.
 *
 * Trade-off note:
 * Storing JWTs in `sessionStorage` is vulnerable to XSS if an attacker injects
 * script into the page, whereas `httpOnly` cookies set via Next.js route
 * handlers mitigate XSS token theft at the cost of CSRF considerations and
 * extra server-side proxy plumbing. This module isolates storage behind
 * getToken/setToken/clearToken so the mechanism can be swapped without
 * touching callers.
 *
 * Exports:
 * - TOKEN_STORAGE_KEY
 * - getToken, setToken, clearToken
 */

export const TOKEN_STORAGE_KEY = "flowcare_access_token";

/**
 * Retrieve the stored JWT access token, or null if absent or running on the server.
 * @returns The stored bearer token or null.
 */
export function getToken(): string | null {
  if (typeof window === "undefined") {
    return null;
  }
  return window.sessionStorage.getItem(TOKEN_STORAGE_KEY);
}

/**
 * Persist the JWT access token in sessionStorage.
 * @param token The JWT access token string.
 */
export function setToken(token: string): void {
  if (typeof window === "undefined") {
    return;
  }
  window.sessionStorage.setItem(TOKEN_STORAGE_KEY, token);
}

/**
 * Remove the stored JWT access token from sessionStorage.
 */
export function clearToken(): void {
  if (typeof window === "undefined") {
    return;
  }
  window.sessionStorage.removeItem(TOKEN_STORAGE_KEY);
}
