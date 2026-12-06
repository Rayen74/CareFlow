/**
 * Shared API types, role constants, and the normalized ApiError class.
 *
 * Exports:
 * - ROLES, Role, ROLE_LABELS
 * - User, Page, TokenResponse
 * - ApiError
 */

export const ROLES = {
  PATIENT: "PATIENT",
  RECEPTIONIST: "RECEPTIONIST",
  MEDICAL_STAFF: "MEDICAL_STAFF",
  ADMIN: "ADMIN",
} as const;

export type Role = (typeof ROLES)[keyof typeof ROLES];

export const ROLE_LABELS: Record<Role, string> = {
  PATIENT: "Patient",
  RECEPTIONIST: "Receptionist",
  MEDICAL_STAFF: "Medical Staff",
  ADMIN: "Admin",
};

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: Role;
  is_active: boolean;
  created_at: string;
}

export interface Page<T> {
  items: T[];
  total: number;
  page: number;
  size: number;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
}

/**
 * Normalized error thrown by the API client for non-2xx responses and network failures.
 */
export class ApiError extends Error {
  readonly status: number;
  readonly fieldErrors: Record<string, string>;

  /**
   * @param status HTTP status code (0 for network/parse errors)
   * @param message Human-readable summary message
   * @param fieldErrors Map of field name to validation error message
   */
  constructor(
    status: number,
    message: string,
    fieldErrors: Record<string, string> = {}
  ) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.fieldErrors = fieldErrors;
  }
}
