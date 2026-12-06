/**
 * User management and profile API functions.
 *
 * Exports:
 * - CreateUserPayload, UpdateUserPayload
 * - getMe, listUsers, createUser, updateUser
 */

import { apiRequest } from "@/lib/api/client";
import type { Page, Role, User } from "@/types/api";

export interface CreateUserPayload {
  email: string;
  full_name: string;
  password: string;
  role: Role;
}

export interface UpdateUserPayload {
  full_name?: string;
  role?: Role;
  is_active?: boolean;
}

/**
 * Fetch the currently authenticated user's profile.
 * @returns Current User object.
 */
export async function getMe(): Promise<User> {
  return apiRequest<User>("/users/me");
}

/**
 * Fetch a paginated list of users (ADMIN only).
 * @param page 1-based page number.
 * @param size Page size (max 100).
 * @returns Paginated User list.
 */
export async function listUsers(
  page = 1,
  size = 20
): Promise<Page<User>> {
  const params = new URLSearchParams({
    page: String(page),
    size: String(size),
  });
  return apiRequest<Page<User>>(`/users?${params.toString()}`);
}

/**
 * Create a new user with an explicit role (ADMIN only).
 * @param payload New user details including role.
 * @returns Created User object.
 */
export async function createUser(payload: CreateUserPayload): Promise<User> {
  return apiRequest<User>("/users", {
    method: "POST",
    body: payload,
  });
}

/**
 * Partially update an existing user (ADMIN only).
 * @param id Target user UUID.
 * @param payload Fields to update (full_name, role, is_active).
 * @returns Updated User object.
 */
export async function updateUser(
  id: string,
  payload: UpdateUserPayload
): Promise<User> {
  return apiRequest<User>(`/users/${id}`, {
    method: "PATCH",
    body: payload,
  });
}
