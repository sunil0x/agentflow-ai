import { RefreshCw } from 'lucide-react'
import { useEffect, useState } from 'react'
import { useSync, useSyncStatus } from '../api/hooks'
import { fullDate, relativeTime } from '../lib/format'
import { IconButton } from './Button'
import { InlineError } from './States'

function useNow() {
  const [now, setNow] = useState(Date.now)
  useEffect(() => {
    const timer = setInterval(() => setNow(Date.now()), 30_000)
    return () => clearInterval(timer)
  }, [])
  return now
}

function LastSynced({ status }) {
  const now = useNow()
  if (!status.last_sync_at) return 'Not synced yet'
  return (
    <time dateTime={status.last_sync_at} title={fullDate(status.last_sync_at)}>
      Synced {relativeTime(status.last_sync_at, now)}
    </time>
  )
}

function resultText({ classified, failed, stopped }) {
  const parts = [classified.length ? `${classified.length} new classified` : 'No new emails']
  if (failed) parts.push(`${failed} failed, will retry`)
  if (stopped) parts.push(`stopped: ${stopped}`)
  return parts.join(' · ')
}

export function SyncControl() {
  const status = useSyncStatus()
  const sync = useSync()
  if (!status.data?.connected) return null

  const running = sync.isPending || status.data.running
  return (
    <div className="flex min-h-8 w-full items-center justify-between gap-2 text-xs text-muted">
      <div role="status" className="min-w-0">
        {running ? (
          'Syncing'
        ) : sync.isError ? (
          <InlineError error={sync.error} />
        ) : (
          <>
            <LastSynced status={status.data} />
            {sync.isSuccess && ` · ${resultText(sync.data)}`}
            {!sync.isSuccess && status.data.last_error && (
              <span className="text-danger"> · Last attempt: {status.data.last_error}</span>
            )}
          </>
        )}
      </div>
      <IconButton
        icon={RefreshCw}
        label="Sync now"
        spinning={running}
        disabled={running}
        onClick={() => sync.mutate()}
      />
    </div>
  )
}
