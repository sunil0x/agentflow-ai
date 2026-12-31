import { ChevronLeft, ChevronRight, MailOpen, RefreshCw } from 'lucide-react'
import { useParams, useSearchParams } from 'react-router'
import { useEmails, useSync } from '../api/hooks'
import { Button, IconButton } from '../components/Button'
import { Select } from '../components/Select'
import { EmptyState, InlineError } from '../components/States'
import { EmailDetail } from '../inbox/EmailDetail'
import { EmailList } from '../inbox/EmailList'
import { CATEGORIES, PRIORITIES } from '../lib/folders'
import { capitalize } from '../lib/format'

const PAGE_SIZE = 25

const optionsFor = (all, values) => [
  { value: '', label: all },
  ...values.map((value) => ({ value, label: capitalize(value) })),
]
const CATEGORY_OPTIONS = optionsFor('All categories', CATEGORIES)
const PRIORITY_OPTIONS = optionsFor('Any priority', PRIORITIES)

function syncMessage({ classified, failed, stopped }) {
  const parts = [classified.length ? `${classified.length} new classified` : 'No new emails']
  if (failed) parts.push(`${failed} failed, will retry`)
  if (stopped) parts.push(`stopped: ${stopped}`)
  return parts.join(' · ')
}

export function InboxPage({ folder }) {
  const { emailId } = useParams()
  const [params, setParams] = useSearchParams()
  const page = Math.max(1, Number.parseInt(params.get('page'), 10) || 1)
  const search = params.get('q') ?? ''
  const category = CATEGORIES.find((value) => value === params.get('category')) ?? ''
  const priority = PRIORITIES.find((value) => value === params.get('priority')) ?? ''

  const emails = useEmails({
    category,
    priority,
    ...folder.filter,
    q: search,
    limit: PAGE_SIZE,
    offset: (page - 1) * PAGE_SIZE,
  })
  const sync = useSync()

  const setParam = (name, value) => {
    const next = new URLSearchParams(params)
    if (name !== 'page') next.delete('page')
    if (value) next.set(name, value)
    else next.delete(name)
    setParams(next)
  }

  const total = emails.data?.total ?? 0
  const first = (page - 1) * PAGE_SIZE + 1
  const last = Math.min(page * PAGE_SIZE, total)

  return (
    <div className="flex h-full">
      <section
        aria-label="Email list"
        className={`flex w-full flex-col border-r border-line bg-surface lg:w-[400px] lg:shrink-0 ${emailId ? 'max-lg:hidden' : ''}`}
      >
        <div className="flex flex-wrap items-center gap-2 border-b border-line px-3 py-2.5">
          {!folder.filter.category && (
            <Select
              label="Category"
              options={CATEGORY_OPTIONS}
              value={category}
              onChange={(event) => setParam('category', event.target.value)}
            />
          )}
          <Select
            label="Priority"
            options={PRIORITY_OPTIONS}
            value={priority}
            onChange={(event) => setParam('priority', event.target.value)}
          />
          <Button
            icon={RefreshCw}
            busy={sync.isPending}
            onClick={() => sync.mutate()}
            title="Classify the newest inbox emails that are not here yet"
            className="ml-auto"
          >
            {sync.isPending ? 'Syncing' : 'Sync now'}
          </Button>
          {(sync.isError || sync.isSuccess) && (
            <div role="status" className="w-full text-[13px] text-muted">
              {sync.isError ? <InlineError error={sync.error} /> : syncMessage(sync.data)}
            </div>
          )}
        </div>

        <div className="min-h-0 flex-1 overflow-y-auto">
          <EmailList
            emails={emails}
            folder={folder}
            selectedId={emailId}
            filtered={Boolean(search || category || priority)}
          />
        </div>

        {total > 0 && (
          <div className="flex h-11 shrink-0 items-center justify-between border-t border-line px-3 text-[13px] text-muted tabular-nums">
            <span>{first <= last ? `${first}–${last} of ${total}` : `${total} in total`}</span>
            <span className="flex">
              <IconButton
                icon={ChevronLeft}
                label="Previous page"
                disabled={page === 1}
                onClick={() => setParam('page', page > 2 ? String(page - 1) : '')}
              />
              <IconButton
                icon={ChevronRight}
                label="Next page"
                disabled={last >= total}
                onClick={() => setParam('page', String(page + 1))}
              />
            </span>
          </div>
        )}
      </section>

      <section
        aria-label="Email details"
        className={`min-w-0 flex-1 overflow-y-auto ${emailId ? '' : 'max-lg:hidden'}`}
      >
        {emailId ? (
          <EmailDetail key={emailId} id={emailId} folder={folder} />
        ) : (
          <EmptyState icon={MailOpen} title="No email selected">
            Choose an email to see its content and classification.
          </EmptyState>
        )}
      </section>
    </div>
  )
}
