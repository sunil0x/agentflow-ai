import { Paperclip } from 'lucide-react'
import { Link, useLocation } from 'react-router'
import { CategoryBadge, ReviewBadge } from '../components/Badge'
import { EmptyState, ErrorState, Skeleton } from '../components/States'
import { capitalize, percent, senderName, shortDate } from '../lib/format'

function Row({ email, selected, to }) {
  return (
    <li>
      <Link
        to={to}
        aria-current={selected ? 'true' : undefined}
        className={`block border-b border-line px-4 py-3 -outline-offset-2 ${selected ? 'bg-accent/5' : 'hover:bg-canvas'}`}
      >
        <div className="flex items-baseline gap-2">
          <span className="min-w-0 flex-1 truncate font-medium">{senderName(email.sender)}</span>
          {email.attachments.length > 0 && (
            <Paperclip size={13} className="shrink-0 self-center text-muted" aria-label="Has attachments" />
          )}
          <time
            dateTime={email.received_at ?? email.classified_at}
            className="shrink-0 text-xs text-muted tabular-nums"
          >
            {shortDate(email.received_at ?? email.classified_at)}
          </time>
        </div>
        <p className="truncate text-[13px]">{email.subject || '(no subject)'}</p>
        <p className="truncate text-[13px] text-muted">{email.preview}</p>
        <div className="mt-2 flex items-center gap-2 text-xs text-muted">
          <CategoryBadge category={email.label} />
          {email.review_status === 'need_review' && <ReviewBadge />}
          <span className={email.priority === 'high' ? 'font-medium text-danger' : ''}>
            {capitalize(email.priority)}
          </span>
          <span className="ml-auto tabular-nums" title="The model's own confidence in its category">
            {percent(email.confidence)}
          </span>
        </div>
      </Link>
    </li>
  )
}

function emptyText(folder, filtered) {
  if (filtered) return ['No matching emails', 'Try a different search or filter.']
  if (folder.path === 'review')
    return ['Nothing to review', 'Low-confidence emails and ones you mark for review appear here.']
  if (folder.path === 'inbox')
    return ['No emails yet', 'Connect Gmail, and your newest emails will be classified and shown here.']
  return [`No ${folder.title.toLowerCase()} emails`, 'Classified emails will appear here.']
}

export function EmailList({ emails, folder, selectedId, filtered }) {
  const { search } = useLocation()

  if (emails.isPending) {
    return (
      <div aria-label="Loading emails" role="status">
        {Array.from({ length: 6 }, (_, index) => (
          <div key={index} className="space-y-2 border-b border-line px-4 py-3.5">
            <Skeleton className="h-3.5 w-1/2" />
            <Skeleton className="h-3 w-4/5" />
            <Skeleton className="h-3 w-1/3" />
          </div>
        ))}
      </div>
    )
  }
  // A failed background refresh keeps showing the emails already loaded.
  if (!emails.data) return <ErrorState error={emails.error} onRetry={emails.refetch} />
  if (emails.data.items.length === 0) {
    const [title, text] = emptyText(folder, filtered)
    return (
      <EmptyState icon={folder.icon} title={title}>
        {text}
      </EmptyState>
    )
  }

  return (
    <ul className={emails.isPlaceholderData ? 'opacity-60' : ''}>
      {emails.data.items.map((email) => (
        <Row
          key={email.id}
          email={email}
          selected={String(email.id) === selectedId}
          to={{ pathname: `/${folder.path}/${email.id}`, search }}
        />
      ))}
    </ul>
  )
}
