/**
 * Single source of truth for route constants and role-based navigation permissions.
 *
 * Note: Client-side route guarding is a UX convenience only; the backend
 * enforces real authorization on every API endpoint.
 *
 * Exports:
 * - ROUTES
 * - NavItem
 * - getAllowedNavItems, isRouteAllowed, getDefaultRouteForRole
 */

import { ROLES, type Role } from "@/types/api";

export const ROUTES = {
  LOGIN: "/login",
  REGISTER: "/register",
  DASHBOARD: "/dashboard",
  PROFILE: "/profile",
  ADMIN_USERS: "/admin/users",
  FORBIDDEN: "/forbidden",
} as const;

export interface NavItem {
  label: string;
  href: string;
  roles: readonly Role[];
}

const ALL_ROLES: readonly Role[] = [
  ROLES.PATIENT,
  ROLES.RECEPTIONIST,
  ROLES.MEDICAL_STAFF,
  ROLES.ADMIN,
];

const NAV_ITEMS: readonly NavItem[] = [
  {
    label: "Dashboard",
    href: ROUTES.DASHBOARD,
    roles: ALL_ROLES,
  },
  {
    label: "Profile",
    href: ROUTES.PROFILE,
    roles: ALL_ROLES,
  },
  {
    label: "User Management",
    href: ROUTES.ADMIN_USERS,
    roles: [ROLES.ADMIN],
  },
];

/**
 * Return navigation items visible to the given role.
 * @param role The authenticated user's role.
 * @returns Filtered list of NavItem objects.
 */
export function getAllowedNavItems(role: Role): NavItem[] {
  return NAV_ITEMS.filter((item) => item.roles.includes(role));
}

/**
 * Check whether a role is allowed to access a given pathname.
 * @param pathname The current route pathname.
 * @param role The authenticated user's role.
 * @returns True if the route is permitted for the role.
 */
export function isRouteAllowed(pathname: string, role: Role): boolean {
  const matched = NAV_ITEMS.find(
    (item) => pathname === item.href || pathname.startsWith(`${item.href}/`)
  );
  if (!matched) {
    return true;
  }
  return matched.roles.includes(role);
}

/**
 * Return the default landing route after login for a given role.
 * @param role The authenticated user's role.
 * @returns The target route path.
 */
export function getDefaultRouteForRole(role: Role): string {
  return role === ROLES.ADMIN ? ROUTES.ADMIN_USERS : ROUTES.DASHBOARD;
}
