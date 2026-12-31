import { CircleAlert } from 'lucide-react'
import { Button } from './Button'

const LAYOUT = 'flex h-full flex-col items-center justify-center px-6 py-16 text-center'

export function EmptyState({ icon: Icon, title, children }) {
  return (
    <div className={LAYOUT}>
      <Icon size={22} className="mb-3 text-muted" aria-hidden />
      <p className="font-medium">{title}</p>
      {children && <p className="mt-1 max-w-xs text-[13px] text-muted">{children}</p>}
    </div>
  )
}

export function ErrorState({ error, onRetry }) {
  return (
    <div role="alert" className={LAYOUT}>
      <CircleAlert size={22} className="mb-3 text-danger" aria-hidden />
      <p className="font-medium">Could not load this</p>
      <p className="mt-1 mb-4 max-w-xs text-[13px] text-muted">{error.message}</p>
      <Button onClick={onRetry}>Try again</Button>
    </div>
  )
}

export function Skeleton({ className }) {
  return <div className={`animate-pulse rounded bg-line/70 ${className}`} />
}

export function InlineError({ error }) {
  if (!error) return null
  return (
    <p role="alert" className="text-[13px] text-danger">
      {error.message}
    </p>
  )
}
