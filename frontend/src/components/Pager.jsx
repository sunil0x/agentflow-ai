import { ChevronLeft, ChevronRight } from 'lucide-react'
import { IconButton } from './Button'

export function Pager({ page, pageSize, total, onChange }) {
  if (!total) return null
  const first = (page - 1) * pageSize + 1
  const last = Math.min(page * pageSize, total)

  return (
    <div className="flex h-11 shrink-0 items-center justify-between border-t border-line px-3 text-[13px] text-muted tabular-nums">
      <span>{first <= last ? `${first}–${last} of ${total}` : `${total} in total`}</span>
      <span className="flex">
        <IconButton
          icon={ChevronLeft}
          label="Previous page"
          disabled={page === 1}
          onClick={() => onChange(page - 1)}
        />
        <IconButton
          icon={ChevronRight}
          label="Next page"
          disabled={last >= total}
          onClick={() => onChange(page + 1)}
        />
      </span>
    </div>
  )
}
