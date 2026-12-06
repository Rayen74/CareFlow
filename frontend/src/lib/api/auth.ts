/**
 * Authentication API functions for login and public patient registration.
 *
 * Exports:
 * - RegisterPayload
 * - login, register
 */

import { apiRequest } from "@/lib/api/client";
import type { TokenResponse, User } from "@/types/api";

export interface RegisterPayload {
  email: string;
  full_name: string;
  password: string;
}

/**
 * Authenticate a user with email and password using OAuth2 form-urlencoded body.
 * @param email User's email address (sent as `username`).
 * @param password User's password.
 * @returns Bearer token response.
 */
export async function login(
  email: string,
  password: string
): Promise<TokenResponse> {
  const formBody = new URLSearchParams();
  formBody.set("username", email);
  formBody.set("password", password);

  return apiRequest<TokenResponse>("/auth/login", {
    method: "POST",
    formBody,
    skipAuth: true,
  });
}

/**
 * Register a new public patient account.
 * @param payload Registration fields (email, full_name, password).
 * @returns Created User object.
 */
export async function register(payload: RegisterPayload): Promise<User> {
  return apiRequest<User>("/auth/register", {
    method: "POST",
    body: payload,
    skipAuth: true,
  });
}
