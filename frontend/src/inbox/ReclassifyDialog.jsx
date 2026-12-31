import { RefreshCw } from 'lucide-react'
import { useState } from 'react'
import { useProviders, useReclassify } from '../api/hooks'
import { Button } from '../components/Button'
import { Modal } from '../components/Modal'
import { InlineError, Skeleton } from '../components/States'
import { capitalize } from '../lib/format'

export function ReclassifyDialog({ email, onClose }) {
  const providers = useProviders()
  const reclassify = useReclassify(String(email.id))
  const [choice, setChoice] = useState(null)

  const selected =
    providers.data?.find((provider) => provider.name === choice) ??
    providers.data?.find((provider) => provider.is_default)
  const name = selected && capitalize(selected.name)

  return (
    <Modal title="Reclassify email" onClose={onClose}>
      {providers.isPending && <Skeleton className="h-32 w-full" />}
      <InlineError error={providers.error} />
      {providers.data && (
        <fieldset disabled={reclassify.isPending} className="space-y-2">
          <legend className="mb-2 text-[13px] text-muted">Choose an AI provider</legend>
          {providers.data.map((provider) => (
            <label
              key={provider.name}
              className={`flex items-center gap-3 rounded-md border px-3 py-2.5 ${
                provider === selected ? 'border-accent' : 'border-line'
              } ${provider.configured ? 'cursor-pointer' : 'opacity-60'}`}
            >
              <input
                type="radio"
                name="provider"
                className="accent-accent"
                disabled={!provider.configured}
                checked={provider === selected}
                onChange={() => setChoice(provider.name)}
              />
              <span className="min-w-0 flex-1">
                <span className="block text-[13px] font-medium">{capitalize(provider.name)}</span>
                <span className="block truncate text-xs text-muted">{provider.model}</span>
              </span>
              <span className="text-xs text-muted">
                {!provider.configured ? 'No API key' : provider.is_local ? 'Self-hosted' : 'Cloud'}
              </span>
            </label>
          ))}
        </fieldset>
      )}

      {selected && !selected.is_local && (
        <p className="mt-3 rounded-md bg-warning/10 px-3 py-2 text-[13px]">
          This sends the email's text and addresses to {name}'s servers.
        </p>
      )}
      <p className="mt-3 text-[13px] text-muted">
        This replaces the current prediction{email.corrected_category && ', but keeps the category you chose'}.
      </p>
      <div className="mt-2">
        <InlineError error={reclassify.error} />
      </div>

      <div className="mt-4 flex justify-end gap-2">
        <Button onClick={onClose}>{reclassify.isPending ? 'Close' : 'Cancel'}</Button>
        <Button
          variant="primary"
          icon={reclassify.isPending ? RefreshCw : undefined}
          busy={reclassify.isPending}
          disabled={reclassify.isPending || !selected?.configured}
          onClick={() => reclassify.mutate(selected.name, { onSuccess: onClose })}
        >
          {reclassify.isPending
            ? 'Reclassifying'
            : selected?.is_local === false
              ? `Send to ${name}`
              : 'Reclassify'}
        </Button>
      </div>
    </Modal>
  )
}
