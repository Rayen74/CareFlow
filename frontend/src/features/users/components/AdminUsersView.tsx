/**
 * Admin user management view with paginated table, create modal, and edit modal.
 *
 * Exports:
 * - AdminUsersView
 */

"use client";

import { useCallback, useEffect, useState, type FormEvent } from "react";
import { Alert } from "@/components/ui/Alert";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { Modal } from "@/components/ui/Modal";
import { Pagination } from "@/components/ui/Pagination";
import { PasswordInput } from "@/components/ui/PasswordInput";
import { Select, type SelectOption } from "@/components/ui/Select";
import { Table, type Column } from "@/components/ui/Table";
import { createUser, listUsers, updateUser } from "@/lib/api/users";
import { useAuth } from "@/providers/AuthProvider";
import { ApiError, ROLE_LABELS, ROLES, type Role, type User } from "@/types/api";

const PAGE_SIZE = 10;

const ROLE_OPTIONS: readonly SelectOption[] = Object.values(ROLES).map(
  (role) => ({
    value: role,
    label: ROLE_LABELS[role],
  })
);

/**
 * Render the admin user management table and create/edit dialogs.
 * @returns AdminUsersView component.
 */
export function AdminUsersView() {
  const { user: currentUser } = useAuth();
  const [users, setUsers] = useState<User[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Create modal state
  const [isCreateOpen, setIsCreateOpen] = useState(false);
  const [createName, setCreateName] = useState("");
  const [createEmail, setCreateEmail] = useState("");
  const [createPassword, setCreatePassword] = useState("");
  const [createRole, setCreateRole] = useState<Role>(ROLES.PATIENT);
  const [createError, setCreateError] = useState<string | null>(null);
  const [isCreating, setIsCreating] = useState(false);

  // Edit modal state
  const [editingUser, setEditingUser] = useState<User | null>(null);
  const [editName, setEditName] = useState("");
  const [editRole, setEditRole] = useState<Role>(ROLES.PATIENT);
  const [editActive, setEditActive] = useState(true);
  const [editError, setEditError] = useState<string | null>(null);
  const [isSaving, setIsSaving] = useState(false);

  const fetchUsers = useCallback(async (targetPage: number) => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await listUsers(targetPage, PAGE_SIZE);
      setUsers(data.items);
      setTotal(data.total);
      setPage(data.page);
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Failed to load users."
      );
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    void Promise.resolve().then(() => fetchUsers(1));
  }, [fetchUsers]);

  function openEditModal(target: User) {
    setEditingUser(target);
    setEditName(target.full_name);
    setEditRole(target.role);
    setEditActive(target.is_active);
    setEditError(null);
  }

  async function handleCreateSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setCreateError(null);
    setIsCreating(true);
    try {
      await createUser({
        full_name: createName.trim(),
        email: createEmail.trim(),
        password: createPassword,
        role: createRole,
      });
      setIsCreateOpen(false);
      setCreateName("");
      setCreateEmail("");
      setCreatePassword("");
      setCreateRole(ROLES.PATIENT);
      await fetchUsers(1);
    } catch (err) {
      setCreateError(
        err instanceof ApiError ? err.message : "Failed to create user."
      );
    } finally {
      setIsCreating(false);
    }
  }

  async function handleEditSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!editingUser) return;
    setEditError(null);
    setIsSaving(true);
    try {
      await updateUser(editingUser.id, {
        full_name: editName.trim(),
        role: editRole,
        is_active: editActive,
      });
      setEditingUser(null);
      await fetchUsers(page);
    } catch (err) {
      setEditError(
        err instanceof ApiError ? err.message : "Failed to update user."
      );
    } finally {
      setIsSaving(false);
    }
  }

  const isEditingSelf = editingUser?.id === currentUser?.id;

  const columns: readonly Column<User>[] = [
    {
      key: "full_name",
      header: "Name",
      render: (row) => (
        <span className="font-medium text-slate-900">{row.full_name}</span>
      ),
    },
    {
      key: "email",
      header: "Email",
      render: (row) => row.email,
    },
    {
      key: "role",
      header: "Role",
      render: (row) => <Badge variant="info">{ROLE_LABELS[row.role]}</Badge>,
    },
    {
      key: "is_active",
      header: "Status",
      render: (row) => (
        <Badge variant={row.is_active ? "success" : "danger"}>
          {row.is_active ? "Active" : "Inactive"}
        </Badge>
      ),
    },
    {
      key: "created_at",
      header: "Created",
      render: (row) => new Date(row.created_at).toLocaleDateString(),
    },
    {
      key: "actions",
      header: "Actions",
      render: (row) => (
        <Button
          variant="secondary"
          size="sm"
          onClick={() => openEditModal(row)}
        >
          Edit
        </Button>
      ),
    },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">User Management</h1>
          <p className="mt-1 text-sm text-slate-600">
            Create and manage clinic user accounts and roles.
          </p>
        </div>
        <Button onClick={() => setIsCreateOpen(true)}>Create user</Button>
      </div>

      {error && <Alert variant="error">{error}</Alert>}

      <Table
        columns={columns}
        data={users}
        keyExtractor={(row) => row.id}
        isLoading={isLoading}
        emptyMessage="No users found."
      />

      {!isLoading && total > 0 && (
        <Pagination
          page={page}
          size={PAGE_SIZE}
          total={total}
          onPageChange={(nextPage) => fetchUsers(nextPage)}
        />
      )}

      <Modal
        isOpen={isCreateOpen}
        onClose={() => setIsCreateOpen(false)}
        title="Create user"
      >
        <form onSubmit={handleCreateSubmit} className="flex flex-col gap-4">
          {createError && <Alert variant="error">{createError}</Alert>}
          <Input
            label="Full name"
            value={createName}
            onChange={(e) => setCreateName(e.target.value)}
            required
            disabled={isCreating}
          />
          <Input
            label="Email"
            type="email"
            value={createEmail}
            onChange={(e) => setCreateEmail(e.target.value)}
            required
            disabled={isCreating}
          />
          <PasswordInput
            label="Password"
            value={createPassword}
            onChange={(e) => setCreatePassword(e.target.value)}
            required
            disabled={isCreating}
          />
          <Select
            label="Role"
            options={ROLE_OPTIONS}
            value={createRole}
            onChange={(e) => setCreateRole(e.target.value as Role)}
            disabled={isCreating}
          />
          <div className="mt-2 flex justify-end gap-2">
            <Button
              variant="secondary"
              onClick={() => setIsCreateOpen(false)}
              disabled={isCreating}
            >
              Cancel
            </Button>
            <Button type="submit" isLoading={isCreating}>
              Create
            </Button>
          </div>
        </form>
      </Modal>

      <Modal
        isOpen={editingUser !== null}
        onClose={() => setEditingUser(null)}
        title="Edit user"
      >
        <form onSubmit={handleEditSubmit} className="flex flex-col gap-4">
          {editError && <Alert variant="error">{editError}</Alert>}
          <Input
            label="Full name"
            value={editName}
            onChange={(e) => setEditName(e.target.value)}
            required
            disabled={isSaving}
          />
          <Select
            label="Role"
            options={ROLE_OPTIONS}
            value={editRole}
            onChange={(e) => setEditRole(e.target.value as Role)}
            disabled={isSaving || isEditingSelf}
          />
          <label className="flex items-center gap-2 text-sm text-slate-700">
            <input
              type="checkbox"
              checked={editActive}
              onChange={(e) => setEditActive(e.target.checked)}
              disabled={isSaving || isEditingSelf}
              className="h-4 w-4 rounded border-slate-300 text-brand-600 focus:ring-brand-500"
            />
            Active account
          </label>
          {isEditingSelf && (
            <p className="text-xs text-slate-500">
              You cannot change your own role or deactivate your own account.
            </p>
          )}
          <div className="mt-2 flex justify-end gap-2">
            <Button
              variant="secondary"
              onClick={() => setEditingUser(null)}
              disabled={isSaving}
            >
              Cancel
            </Button>
            <Button type="submit" isLoading={isSaving}>
              Save changes
            </Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
