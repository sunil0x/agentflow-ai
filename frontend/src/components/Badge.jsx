import { capitalize } from '../lib/format'

const CATEGORY_COLORS = {
  work: 'bg-accent/8 text-accent',
  personal: 'bg-success/10 text-success',
  promotional: 'bg-warning/10 text-warning',
  spam: 'bg-danger/8 text-danger',
}

export function CategoryBadge({ category }) {
  return (
    <span className={`rounded px-1.5 py-0.5 text-xs font-medium ${CATEGORY_COLORS[category]}`}>
      {capitalize(category)}
    </span>
  )
}

export function ReviewBadge() {
  return (
    <span className="rounded border border-warning/40 px-1.5 py-0.5 text-xs font-medium text-warning">
      Needs review
    </span>
  )
}
