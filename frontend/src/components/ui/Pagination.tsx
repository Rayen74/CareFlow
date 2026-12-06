/**
 * Accessible pagination controls primitive.
 *
 * Exports:
 * - Pagination, PaginationProps
 */

import { Button } from "@/components/ui/Button";

export interface PaginationProps {
  page: number;
  size: number;
  total: number;
  onPageChange: (nextPage: number) => void;
}

/**
 * Render previous/next pagination controls with total item summary.
 * @param props PaginationProps with current page, size, total, and onPageChange.
 * @returns Pagination bar.
 */
export function Pagination({
  page,
  size,
  total,
  onPageChange,
}: PaginationProps) {
  const totalPages = Math.max(1, Math.ceil(total / size));

  return (
    <nav
      aria-label="Pagination"
      className="flex items-center justify-between border-t border-slate-200 pt-4 text-sm text-slate-600"
    >
      <span>
        Page <strong className="text-slate-900">{page}</strong> of{" "}
        <strong className="text-slate-900">{totalPages}</strong> ({total} total)
      </span>
      <div className="flex items-center gap-2">
        <Button
          variant="secondary"
          size="sm"
          disabled={page <= 1}
          onClick={() => onPageChange(page - 1)}
        >
          Previous
        </Button>
        <Button
          variant="secondary"
          size="sm"
          disabled={page >= totalPages}
          onClick={() => onPageChange(page + 1)}
        >
          Next
        </Button>
      </div>
    </nav>
  );
}
