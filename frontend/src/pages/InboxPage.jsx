import { MailOpen } from 'lucide-react'
import { useParams } from 'react-router'
import { useEmails } from '../api/hooks'
import { Pager } from '../components/Pager'
import { Select } from '../components/Select'
import { EmptyState } from '../components/States'
import { SyncControl } from '../components/SyncControl'
import { EmailDetail } from '../inbox/EmailDetail'
import { EmailList } from '../inbox/EmailList'
import { CATEGORIES, PRIORITIES } from '../lib/folders'
import { optionsFor, useUrlFilters } from '../lib/useUrlFilters'

const PAGE_SIZE = 25
const CATEGORY_OPTIONS = optionsFor('All categories', CATEGORIES)
const PRIORITY_OPTIONS = optionsFor('Any priority', PRIORITIES)

export function InboxPage({ folder }) {
  const { emailId } = useParams()
  const filters = useUrlFilters()
  const { page, search } = filters
  const category = filters.get('category', CATEGORIES)
  const priority = filters.get('priority', PRIORITIES)

  const emails = useEmails({
    category,
    priority,
    ...folder.filter,
    q: search,
    limit: PAGE_SIZE,
    offset: (page - 1) * PAGE_SIZE,
  })

  return (
    <div className="flex h-full">
      <section
        aria-label="Email list"
        className={`flex w-full flex-col border-r border-line bg-surface lg:w-[400px] lg:shrink-0 ${emailId ? 'max-lg:hidden' : ''}`}
      >
        <div className="flex flex-wrap items-center gap-2 border-b border-line px-3 pt-2.5 pb-1.5">
          {!folder.filter.category && (
            <Select
              label="Category"
              options={CATEGORY_OPTIONS}
              value={category}
              onChange={(event) => filters.set('category', event.target.value)}
            />
          )}
          <Select
            label="Priority"
            options={PRIORITY_OPTIONS}
            value={priority}
            onChange={(event) => filters.set('priority', event.target.value)}
          />
          <SyncControl />
        </div>

        <div className="min-h-0 flex-1 overflow-y-auto">
          <EmailList
            emails={emails}
            folder={folder}
            selectedId={emailId}
            filtered={Boolean(search || category || priority)}
          />
        </div>

        <Pager
          page={page}
          pageSize={PAGE_SIZE}
          total={emails.data?.total}
          onChange={filters.setPage}
        />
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
