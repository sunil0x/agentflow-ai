import { useState } from 'react'
import { useSearchParams } from 'react-router'
import {
  useConnectGmail,
  useDisconnectGmail,
  useSettings,
  useSyncStatus,
  useUpdateSettings,
} from '../../api/hooks'
import { Button } from '../../components/Button'
import { ConfirmDialog } from '../../components/ConfirmDialog'
import { Select } from '../../components/Select'
import { SettingRow, SettingsPage, SettingsPanel } from '../../components/Settings'
import { ErrorState, InlineError, Skeleton } from '../../components/States'
import { SyncControl } from '../../components/SyncControl'

const INTERVALS = [5, 10, 15, 30, 60]

// Set in the address by the server when Google sends the user back.
const OUTCOMES = {
  connected: 'Gmail is connected.',
  cancelled: 'Google sign-in was cancelled. Nothing changed.',
  expired: 'That sign-in expired. Please try again.',
  failed: 'Google sign-in failed. Check the Google settings in .env and the server log.',
}

function intervalOptions(current) {
  // Keeps a custom value from .env, such as 7 minutes, selectable.
  const values = [...new Set([...INTERVALS, ...(current ? [current] : [])])].sort((a, b) => a - b)
  return [
    { value: '', label: 'Off' },
    ...values.map((value) => ({ value: String(value), label: `Every ${value} min` })),
  ]
}

function SyncPanel() {
  const settings = useSettings()
  const update = useUpdateSettings()
  const current = settings.data?.sync_interval_minutes ?? null

  return (
    <SettingsPanel title="Synchronization">
      <SettingRow
        label="Automatic sync"
        hint="Classifies new inbox emails while the server is running. Changes apply right away."
      >
        <Select
          label="Automatic sync interval"
          options={intervalOptions(current)}
          value={current === null ? '' : String(current)}
          disabled={!settings.data || update.isPending}
          onChange={(event) =>
            update.mutate({
              sync_interval_minutes: event.target.value ? Number(event.target.value) : null,
            })
          }
        />
      </SettingRow>
      <div className="px-4 py-2">
        <InlineError error={update.error ?? settings.error} />
        <SyncControl />
      </div>
    </SettingsPanel>
  )
}

export function GmailPage() {
  const status = useSyncStatus()
  const connect = useConnectGmail()
  const disconnect = useDisconnectGmail()
  const [params] = useSearchParams()
  const [confirming, setConfirming] = useState(false)

  const code = params.get('gmail')
  const outcome = disconnect.isSuccess ? null : OUTCOMES[code]

  if (status.isPending) {
    return (
      <SettingsPage>
        <Skeleton className="h-40 w-full" />
      </SettingsPage>
    )
  }
  if (!status.data) return <ErrorState error={status.error} onRetry={status.refetch} />

  const { connected, email } = status.data
  return (
    <SettingsPage>
      {outcome && (
        <p
          role="status"
          className={`rounded-md px-4 py-2.5 text-[13px] ${code === 'connected' ? 'bg-success/10' : 'bg-warning/10'}`}
        >
          {outcome}
        </p>
      )}
      {disconnect.isSuccess && (
        <p role="status" className="rounded-md bg-warning/10 px-4 py-2.5 text-[13px]">
          {disconnect.data.revoked
            ? 'Gmail is disconnected.'
            : 'Gmail is disconnected here, but Google did not confirm it. Also remove AgentFlow AI in your Google Account connections.'}
        </p>
      )}

      <SettingsPanel title="Gmail account" description="Read-only access. The app can't send, change or delete mail.">
        <SettingRow
          label={connected ? email : 'Not connected'}
          hint={connected ? 'Connected' : 'Sign in with Google to classify your inbox.'}
        >
          <span className="flex gap-2">
            <Button
              variant={connected ? 'secondary' : 'primary'}
              disabled={connect.isPending || connect.isSuccess}
              onClick={() => connect.mutate()}
            >
              {connected ? 'Reconnect' : 'Connect Gmail'}
            </Button>
            {connected && <Button onClick={() => setConfirming(true)}>Disconnect</Button>}
          </span>
        </SettingRow>
        {connect.isError && (
          <div className="px-4 py-3">
            <InlineError error={connect.error} />
          </div>
        )}
      </SettingsPanel>

      <SyncPanel />

      {confirming && (
        <ConfirmDialog
          title="Disconnect Gmail?"
          confirmLabel="Disconnect"
          danger
          mutation={disconnect}
          onConfirm={() => disconnect.mutate(undefined, { onSuccess: () => setConfirming(false) })}
          onClose={() => setConfirming(false)}
        >
          <p>This deletes the saved access and stops syncing {email}.</p>
          <p>Emails that are already classified stay in AgentFlow AI.</p>
        </ConfirmDialog>
      )}
    </SettingsPage>
  )
}
