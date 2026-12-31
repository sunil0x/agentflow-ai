import { Inbox } from 'lucide-react'
import { Link } from 'react-router'
import { useCounts, useEmails, useStats, useSyncStatus } from '../api/hooks'
import { CategoryBadge } from '../components/Badge'
import { EmptyState, ErrorState, Skeleton } from '../components/States'
import { SyncControl } from '../components/SyncControl'
import { CATEGORIES } from '../lib/folders'
import { capitalize, percent, seconds, senderName, shortDate } from '../lib/format'

const BAR_COLORS = {
  work: 'bg-accent',
  personal: 'bg-success',
  promotional: 'bg-warning',
  spam: 'bg-danger',
}

function Panel({ title, action, children }) {
  return (
    <section className="rounded-lg border border-line bg-surface">
      <div className="flex h-11 items-center justify-between border-b border-line px-4">
        <h2 className="text-[13px] font-semibold">{title}</h2>
        {action}
      </div>
      {children}
    </section>
  )
}

/** Shows loading and error states until the query has data. */
function Loaded({ query, height = 'h-32', children }) {
  if (query.data) return children(query.data)
  if (query.isError) return <ErrorState error={query.error} onRetry={query.refetch} />
  return (
    <div className="p-4" role="status" aria-label="Loading">
      <Skeleton className={`w-full ${height}`} />
    </div>
  )
}

function Figure({ label, value, hint, to }) {
  const content = (
    <>
      <p className="text-[13px] text-muted">{label}</p>
      <p className="mt-1 text-2xl font-semibold tabular-nums">{value ?? '–'}</p>
      <p className="mt-0.5 text-xs text-muted">{hint}</p>
    </>
  )
  const style = 'block bg-surface px-4 py-4'
  return to ? (
    <Link to={to} className={`${style} -outline-offset-2 hover:bg-canvas`}>
      {content}
    </Link>
  ) : (
    <div className={style}>{content}</div>
  )
}

function Distribution({ counts }) {
  if (counts.total === 0) {
    return (
      <EmptyState icon={Inbox} title="No emails yet">
        Categories appear after the first sync.
      </EmptyState>
    )
  }
  return (
    <div className="p-4">
      <div className="flex h-2.5 gap-0.5 overflow-hidden rounded-full" aria-hidden>
        {CATEGORIES.filter((category) => counts[category] > 0).map((category) => (
          <div
            key={category}
            className={BAR_COLORS[category]}
            style={{ width: `${(counts[category] / counts.total) * 100}%` }}
          />
        ))}
      </div>
      <ul className="mt-3">
        {CATEGORIES.map((category) => (
          <li key={category}>
            <Link
              to={`/${category}`}
              className="-mx-2 flex items-center gap-2.5 rounded-md px-2 py-2 text-[13px] hover:bg-canvas"
            >
              <span className={`size-2 rounded-full ${BAR_COLORS[category]}`} aria-hidden />
              <span className="flex-1">{capitalize(category)}</span>
              <span className="font-medium tabular-nums">{counts[category]}</span>
              <span className="w-10 text-right text-muted tabular-nums">
                {percent(counts[category] / counts.total)}
              </span>
            </Link>
          </li>
        ))}
      </ul>
    </div>
  )
}

function GmailPanel({ status }) {
  if (!status.connected) {
    return (
      <p className="p-4 text-[13px] text-muted">
        Gmail is not connected. The README explains how to connect it.
      </p>
    )
  }
  const rows = [
    ['Account', status.email],
    [
      'Automatic sync',
      status.interval_minutes ? `Every ${status.interval_minutes} min` : 'Off',
    ],
  ]
  return (
    <div className="p-4">
      <dl className="space-y-3 text-[13px]">
        {rows.map(([label, value]) => (
          <div key={label} className="flex justify-between gap-4">
            <dt className="shrink-0 text-muted">{label}</dt>
            <dd className="min-w-0 truncate font-medium">{value}</dd>
          </div>
        ))}
      </dl>
      <div className="mt-3 border-t border-line pt-2">
        <SyncControl />
      </div>
    </div>
  )
}

function Usage({ usage }) {
  if (usage.length === 0) {
    return <p className="p-4 text-[13px] text-muted">No provider has classified an email yet.</p>
  }
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-left text-[13px]">
        <thead className="text-xs text-muted">
          <tr>
            <th className="px-4 pt-3 pb-1 font-medium">Provider</th>
            <th className="px-4 pt-3 pb-1 text-right font-medium">Emails</th>
            <th className="px-4 pt-3 pb-1 text-right font-medium">Average time</th>
          </tr>
        </thead>
        <tbody>
          {usage.map((row) => (
            <tr key={`${row.provider}/${row.model}`} className="border-line not-last:border-b">
              <td className="px-4 py-2.5">
                <span className="font-medium">{capitalize(row.provider)}</span>
                <span className="block text-xs text-muted">{row.model}</span>
              </td>
              <td className="px-4 py-2.5 text-right tabular-nums">{row.emails}</td>
              <td className="px-4 py-2.5 text-right whitespace-nowrap tabular-nums">
                {seconds(row.average_latency_ms)}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

function Recent({ emails }) {
  if (emails.length === 0) {
    return <p className="p-4 text-[13px] text-muted">Nothing has been classified yet.</p>
  }
  return (
    <ul>
      {emails.map((email) => (
        <li key={email.id} className="border-line not-last:border-b">
          <Link
            to={`/inbox/${email.id}`}
            className="flex items-center gap-3 px-4 py-2.5 text-[13px] -outline-offset-2 hover:bg-canvas"
          >
            <span className="min-w-0 flex-1">
              <span className="block truncate font-medium">{email.subject || '(no subject)'}</span>
              <span className="block truncate text-xs text-muted">{senderName(email.sender)}</span>
            </span>
            <CategoryBadge category={email.label} />
            <span className="w-16 shrink-0 text-right text-xs text-muted tabular-nums">
              {shortDate(email.classified_at)}
            </span>
          </Link>
        </li>
      ))}
    </ul>
  )
}

export function OverviewPage() {
  const counts = useCounts()
  const stats = useStats()
  const status = useSyncStatus()
  const recent = useEmails({ sort: 'classified', limit: 6 })

  const { total, need_review: needReview } = counts.data ?? {}
  return (
    <div className="h-full overflow-y-auto">
      <div className="mx-auto max-w-6xl space-y-4 p-4 md:p-6">
        <div className="grid grid-cols-2 gap-px overflow-hidden rounded-lg border border-line bg-line lg:grid-cols-4">
          <Figure label="Total emails" value={total} hint="Classified and saved" to="/inbox" />
          <Figure
            label="Accepted"
            value={counts.data && total - needReview}
            hint="Confident, or approved by you"
          />
          <Figure
            label="Needs review"
            value={needReview}
            hint="Low confidence, or marked by you"
            to="/review"
          />
          <Figure
            label="Failed"
            value={stats.data?.failed}
            hint="Synced emails without a result"
          />
        </div>

        <div className="grid items-start gap-4 grid-cols-[minmax(0,1fr)] lg:grid-cols-[minmax(0,3fr)_minmax(0,2fr)]">
          <Panel title="Categories">
            <Loaded query={counts}>{(data) => <Distribution counts={data} />}</Loaded>
          </Panel>
          <Panel title="Gmail">
            <Loaded query={status}>{(data) => <GmailPanel status={data} />}</Loaded>
          </Panel>
          <Panel
            title="Recently classified"
            action={
              <Link to="/history" className="text-[13px] font-medium text-accent hover:underline">
                View all
              </Link>
            }
          >
            <Loaded query={recent} height="h-60">
              {(data) => <Recent emails={data.items} />}
            </Loaded>
          </Panel>
          <Panel title="Provider usage">
            <Loaded query={stats}>{(data) => <Usage usage={data.usage} />}</Loaded>
          </Panel>
        </div>
      </div>
    </div>
  )
}
