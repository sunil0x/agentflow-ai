import { RefreshCw } from 'lucide-react'
import { useState } from 'react'
import { useProviders, useProviderStatus, useUpdateSettings } from '../../api/hooks'
import { Button } from '../../components/Button'
import { ConfirmDialog } from '../../components/ConfirmDialog'
import { SettingsPage, SettingsPanel } from '../../components/Settings'
import { ErrorState, InlineError, Skeleton } from '../../components/States'
import { capitalize } from '../../lib/format'

const STATUS = {
  ready: ['bg-success', 'Connected'],
  error: ['bg-danger', 'Problem'],
  not_configured: ['bg-muted', 'Not set up'],
}

function Status({ check }) {
  if (check.isFetching) return <span className="text-muted">Checking</span>
  if (!check.data) return <span className="text-danger">Check failed</span>
  const [color, text] = STATUS[check.data.status]
  return (
    <span className="flex items-center gap-2">
      <span className={`size-2 shrink-0 rounded-full ${color}`} aria-hidden />
      {text}
    </span>
  )
}

export function ProvidersPage() {
  const providers = useProviders()
  const status = useProviderStatus()
  const update = useUpdateSettings()
  const [pending, setPending] = useState(null)

  const makeDefault = (provider) =>
    update.mutate({ default_provider: provider.name }, { onSuccess: () => setPending(null) })

  return (
    <SettingsPage>
      <SettingsPanel
        title="AI providers"
        description="The default provider classifies new emails, including during automatic sync."
        action={
          <Button icon={RefreshCw} busy={status.isFetching} onClick={() => status.refetch()}>
            Check again
          </Button>
        }
      >
        {providers.isPending && (
          <div className="p-4" role="status" aria-label="Loading providers">
            <Skeleton className="h-40 w-full" />
          </div>
        )}
        {providers.isError && !providers.data && (
          <ErrorState error={providers.error} onRetry={providers.refetch} />
        )}
        <ul>
          {providers.data?.map((provider) => {
            const result = status.data?.find((item) => item.name === provider.name)
            return (
              <li
                key={provider.name}
                className="grid grid-cols-[minmax(0,1fr)_auto] items-center gap-x-4 gap-y-2 border-line px-4 py-3.5 text-[13px] not-last:border-b sm:grid-cols-[minmax(0,1fr)_7rem_8rem]"
              >
                <div>
                  <p className="font-medium">
                    {capitalize(provider.name)}
                    <span className="ml-2 font-normal text-muted">
                      {provider.is_local ? 'Self-hosted' : 'Cloud'}
                    </span>
                  </p>
                  <p className="truncate text-xs text-muted">{provider.model}</p>
                  {!status.isFetching && result?.detail && (
                    <p className="mt-1 text-xs break-words">{result.detail}</p>
                  )}
                </div>
                <Status check={{ isFetching: status.isFetching, data: result }} />
                <div className="max-sm:col-span-2 sm:text-right">
                  {provider.is_default ? (
                    <span className="font-medium text-accent">Default</span>
                  ) : (
                    <Button
                      disabled={!provider.configured || update.isPending}
                      onClick={() => (provider.is_local ? makeDefault(provider) : setPending(provider))}
                    >
                      Make default
                    </Button>
                  )}
                </div>
              </li>
            )
          })}
        </ul>
        {update.isError && !pending && (
          <div className="border-t border-line px-4 py-3">
            <InlineError error={update.error} />
          </div>
        )}
      </SettingsPanel>
      <p className="px-1 text-[13px] text-muted">
        API keys and model names are set in the server's .env file and are never shown here.
      </p>

      {pending && (
        <ConfirmDialog
          title={`Use ${capitalize(pending.name)} by default?`}
          confirmLabel={`Use ${capitalize(pending.name)}`}
          mutation={update}
          onConfirm={() => makeDefault(pending)}
          onClose={() => {
            update.reset()
            setPending(null)
          }}
        >
          <p>
            Every new email, including its text and addresses, will be sent to{' '}
            {capitalize(pending.name)}'s servers for classification.
          </p>
        </ConfirmDialog>
      )}
    </SettingsPage>
  )
}
