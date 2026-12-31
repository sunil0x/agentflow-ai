import { History } from 'lucide-react'
import { Link } from 'react-router'
import { useEmails } from '../api/hooks'
import { CategoryBadge } from '../components/Badge'
import { Pager } from '../components/Pager'
import { Select } from '../components/Select'
import { EmptyState, ErrorState, Skeleton } from '../components/States'
import { CATEGORIES, PROVIDERS } from '../lib/folders'
import { capitalize, fullDate, percent, seconds, senderName } from '../lib/format'
import { optionsFor, useUrlFilters } from '../lib/useUrlFilters'

const PAGE_SIZE = 25
const CATEGORY_OPTIONS = optionsFor('All categories', CATEGORIES)
const PROVIDER_OPTIONS = optionsFor('All providers', PROVIDERS)
const COLUMNS = ['Email', 'Predicted', 'Provider', 'Confidence', 'Time', 'Classified']

function Row({ email }) {
  return (
    <tr className="border-b border-line hover:bg-canvas">
      <td className="max-w-80 px-4 py-2.5">
        <Link to={`/inbox/${email.id}`} className="block truncate font-medium hover:text-accent">
          {email.subject || '(no subject)'}
        </Link>
        <span className="block truncate text-xs text-muted">{senderName(email.sender)}</span>
      </td>
      <td className="px-4 py-2.5 whitespace-nowrap">
        <CategoryBadge category={email.category} />
        {email.corrected_category && (
          <span className="mt-1 block text-xs text-muted">
            You chose {email.corrected_category}
          </span>
        )}
      </td>
      <td className="px-4 py-2.5 whitespace-nowrap">
        {capitalize(email.provider)}
        <span className="block text-xs text-muted">{email.model}</span>
      </td>
      <td className="px-4 py-2.5 tabular-nums">{percent(email.confidence)}</td>
      <td className="px-4 py-2.5 whitespace-nowrap tabular-nums">{seconds(email.latency_ms)}</td>
      <td className="px-4 py-2.5 whitespace-nowrap tabular-nums">{fullDate(email.classified_at)}</td>
    </tr>
  )
}

function Results({ emails, filtered }) {
  if (emails.isPending) {
    return (
      <div className="space-y-4 p-4" role="status" aria-label="Loading history">
        {Array.from({ length: 8 }, (_, index) => (
          <Skeleton key={index} className="h-8 w-full" />
        ))}
      </div>
    )
  }
  if (!emails.data) return <ErrorState error={emails.error} onRetry={emails.refetch} />
  if (emails.data.items.length === 0) {
    return (
      <EmptyState icon={History} title={filtered ? 'No matching results' : 'No history yet'}>
        {filtered ? 'Try a different search or filter.' : 'Classified emails will be listed here.'}
      </EmptyState>
    )
  }
  return (
    <table className={`w-full text-left text-[13px] ${emails.isPlaceholderData ? 'opacity-60' : ''}`}>
      <thead className="sticky top-0 bg-surface text-xs text-muted shadow-[inset_0_-1px_var(--color-line)]">
        <tr>
          {COLUMNS.map((column) => (
            <th key={column} scope="col" className="px-4 py-2.5 font-medium">
              {column}
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {emails.data.items.map((email) => (
          <Row key={email.id} email={email} />
        ))}
      </tbody>
    </table>
  )
}

export function HistoryPage() {
  const filters = useUrlFilters()
  const { page, search } = filters
  const category = filters.get('category', CATEGORIES)
  const provider = filters.get('provider', PROVIDERS)
  const emails = useEmails({
    category,
    provider,
    q: search,
    sort: 'classified',
    limit: PAGE_SIZE,
    offset: (page - 1) * PAGE_SIZE,
  })

  return (
    <div className="flex h-full flex-col bg-surface">
      <div className="flex flex-wrap items-center gap-2 border-b border-line px-4 py-2.5">
        <Select
          label="Category"
          options={CATEGORY_OPTIONS}
          value={category}
          onChange={(event) => filters.set('category', event.target.value)}
        />
        <Select
          label="Provider"
          options={PROVIDER_OPTIONS}
          value={provider}
          onChange={(event) => filters.set('provider', event.target.value)}
        />
        <p className="text-xs text-muted">Shows the latest result for each email.</p>
      </div>
      <div className="min-h-0 flex-1 overflow-auto">
        <Results emails={emails} filtered={Boolean(search || category || provider)} />
      </div>
      <Pager
        page={page}
        pageSize={PAGE_SIZE}
        total={emails.data?.total}
        onChange={filters.setPage}
      />
    </div>
  )
}
