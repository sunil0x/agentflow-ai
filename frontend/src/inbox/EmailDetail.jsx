import { ArrowLeft, Check, Copy, Flag, Paperclip, RefreshCw } from 'lucide-react'
import { useState } from 'react'
import { useLocation, useNavigate } from 'react-router'
import { useEmail, useUpdateEmail } from '../api/hooks'
import { CategoryBadge, ReviewBadge } from '../components/Badge'
import { Button, IconButton } from '../components/Button'
import { Select } from '../components/Select'
import { ErrorState, InlineError, Skeleton } from '../components/States'
import { CATEGORIES } from '../lib/folders'
import { capitalize, fileSize, fullDate, percent } from '../lib/format'
import { ReclassifyDialog } from './ReclassifyDialog'

const CATEGORY_OPTIONS = CATEGORIES.map((value) => ({ value, label: capitalize(value) }))

function Fact({ label, children }) {
  return (
    <div>
      <dt className="text-xs text-muted">{label}</dt>
      <dd className="mt-1 text-[13px] font-medium break-words">{children}</dd>
    </div>
  )
}

function CopyButton({ text }) {
  const [copied, setCopied] = useState(false)
  const copy = async () => {
    await navigator.clipboard.writeText(text)
    setCopied(true)
    setTimeout(() => setCopied(false), 1500)
  }
  return <IconButton icon={copied ? Check : Copy} label={copied ? 'Copied' : 'Copy reply'} onClick={copy} />
}

function Actions({ email, onBack }) {
  const [dialogOpen, setDialogOpen] = useState(false)
  const update = useUpdateEmail(String(email.id))
  const inReview = email.review_status === 'need_review'

  return (
    <div className="sticky top-0 z-10 border-b border-line bg-surface px-3 py-2.5 md:px-6">
      <div className="flex flex-wrap items-center gap-2">
        <IconButton icon={ArrowLeft} label="Back to list" onClick={onBack} className="lg:hidden" />
        <Select
          label="Change category"
          options={CATEGORY_OPTIONS}
          value={email.label}
          disabled={update.isPending}
          onChange={(event) => update.mutate({ category: event.target.value })}
        />
        <Button
          icon={inReview ? Check : Flag}
          disabled={update.isPending}
          onClick={() => update.mutate({ review_status: inReview ? 'accepted' : 'need_review' })}
        >
          {inReview ? 'Approve' : 'Mark for review'}
        </Button>
        <Button icon={RefreshCw} onClick={() => setDialogOpen(true)}>
          Reclassify
        </Button>
      </div>
      {update.isError && (
        <div className="mt-2">
          <InlineError error={update.error} />
        </div>
      )}
      {dialogOpen && <ReclassifyDialog email={email} onClose={() => setDialogOpen(false)} />}
    </div>
  )
}

export function EmailDetail({ id, folder }) {
  const email = useEmail(id)
  const navigate = useNavigate()
  const { search } = useLocation()
  const back = () => navigate({ pathname: `/${folder.path}`, search })

  if (email.isPending) {
    return (
      <div className="space-y-4 p-6" role="status" aria-label="Loading email">
        <Skeleton className="h-5 w-2/3" />
        <Skeleton className="h-3.5 w-1/3" />
        <Skeleton className="h-40 w-full" />
      </div>
    )
  }
  if (!email.data) return <ErrorState error={email.error} onRetry={email.refetch} />

  const data = email.data
  return (
    <article>
      <Actions email={data} onBack={back} />
      <div className="mx-auto max-w-3xl px-4 py-6 md:px-6">
        <h2 className="text-lg font-semibold break-words">{data.subject || '(no subject)'}</h2>
        <div className="mt-2 text-[13px] text-muted">
          <p className="break-words text-ink">{data.sender}</p>
          <p className="break-words">To {data.recipient}</p>
          <p>
            {data.received_at ? `Received ${fullDate(data.received_at)}` : 'Not from Gmail, no received time'}
          </p>
        </div>

        <section
          aria-labelledby="classification"
          className="mt-6 rounded-lg border border-line bg-surface"
        >
          <div className="flex items-center gap-2 border-b border-line px-4 py-3">
            <h3 id="classification" className="flex-1 text-[13px] font-semibold">
              Classification
            </h3>
            {data.review_status === 'need_review' && <ReviewBadge />}
            <CategoryBadge category={data.label} />
          </div>
          <dl className="grid grid-cols-2 gap-x-4 gap-y-4 px-4 py-4 sm:grid-cols-3">
            <Fact label="Predicted category">{capitalize(data.category)}</Fact>
            <Fact label="Priority">{capitalize(data.priority)}</Fact>
            <Fact label="Model confidence">{percent(data.confidence)}</Fact>
            <Fact label="Provider and model">
              {capitalize(data.provider)} · {data.model}
            </Fact>
            <Fact label="Classified">{fullDate(data.classified_at)}</Fact>
            <Fact label="Processing time">
              {data.latency_ms === null ? 'Not recorded' : `${(data.latency_ms / 1000).toFixed(1)} s`}
            </Fact>
          </dl>
          {data.corrected_category && (
            <p className="border-t border-line px-4 py-3 text-[13px] text-muted">
              You changed this from {data.category} to {data.corrected_category}.
            </p>
          )}
          <div className="border-t border-line px-4 py-4">
            <h4 className="text-xs text-muted">Summary</h4>
            <p className="mt-1 leading-relaxed break-words">{data.summary}</p>
          </div>
          <div className="border-t border-line px-4 py-4">
            <div className="flex items-center justify-between">
              <h4 className="text-xs text-muted">Suggested reply</h4>
              {data.suggested_reply && <CopyButton text={data.suggested_reply} />}
            </div>
            <p
              className={`mt-1 leading-relaxed break-words whitespace-pre-wrap ${data.suggested_reply ? '' : 'text-muted'}`}
            >
              {data.suggested_reply || 'No reply suggested.'}
            </p>
          </div>
        </section>

        {data.attachments.length > 0 && (
          <section aria-labelledby="attachments" className="mt-6">
            <h3 id="attachments" className="mb-2 text-[13px] font-semibold">
              Attachments
            </h3>
            <ul className="space-y-1.5">
              {data.attachments.map((file, index) => (
                <li key={index} className="flex items-center gap-2 text-[13px]">
                  <Paperclip size={14} className="shrink-0 text-muted" aria-hidden />
                  <span className="truncate">{file.name}</span>
                  <span className="shrink-0 text-muted">{fileSize(file.size)}</span>
                </li>
              ))}
            </ul>
            <p className="mt-2 text-xs text-muted">Files stay in Gmail. Open the email there to view them.</p>
          </section>
        )}

        <section aria-labelledby="original" className="mt-6">
          <h3 id="original" className="mb-2 text-[13px] font-semibold">
            Original email
          </h3>
          <div className="rounded-lg border border-line bg-surface p-4 leading-relaxed break-words whitespace-pre-wrap">
            {data.body}
          </div>
        </section>
      </div>
    </article>
  )
}
