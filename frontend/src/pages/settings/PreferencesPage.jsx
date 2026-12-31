import { useState } from 'react'
import { useSettings, useUpdateSettings } from '../../api/hooks'
import { Button } from '../../components/Button'
import { SettingRow, SettingsPage, SettingsPanel } from '../../components/Settings'
import { ErrorState, InlineError, Skeleton } from '../../components/States'

function ReviewLimit({ saved }) {
  const [text, setText] = useState(String(saved))
  const update = useUpdateSettings()

  const value = Number(text)
  const valid = text.trim() !== '' && Number.isInteger(value) && value >= 0 && value <= 100
  const changed = value !== saved

  const submit = (event) => {
    event.preventDefault()
    if (valid && changed) update.mutate({ review_threshold: value / 100 })
  }

  return (
    <SettingRow
      label="Review limit"
      htmlFor="review-limit"
      hint="Emails with a lower confidence go to the Review Queue. This applies to emails classified from now on."
    >
      <form onSubmit={submit} noValidate>
        <div className="flex items-center gap-2">
          <input
            id="review-limit"
            inputMode="numeric"
            value={text}
            aria-invalid={!valid}
            aria-describedby="review-limit-message"
            onChange={(event) => {
              setText(event.target.value)
              update.reset()
            }}
            className={`h-8 w-16 rounded-md border px-2.5 text-right tabular-nums ${valid ? 'border-line' : 'border-danger'}`}
          />
          <span className="text-muted">%</span>
          <Button type="submit" variant="primary" disabled={!valid || !changed || update.isPending}>
            Save
          </Button>
        </div>
        <div id="review-limit-message" role="status" className="mt-1.5 empty:hidden">
          {!valid && <span className="text-danger">Enter a whole number from 0 to 100.</span>}
          {valid && update.isSuccess && <span className="text-success">Saved</span>}
          <InlineError error={update.error} />
        </div>
      </form>
    </SettingRow>
  )
}

export function PreferencesPage() {
  const settings = useSettings()

  if (!settings.data && settings.isError) {
    return <ErrorState error={settings.error} onRetry={settings.refetch} />
  }
  return (
    <SettingsPage>
      <SettingsPanel title="Classification">
        {settings.data ? (
          <ReviewLimit saved={Math.round(settings.data.review_threshold * 100)} />
        ) : (
          <div className="p-4">
            <Skeleton className="h-10 w-full" />
          </div>
        )}
      </SettingsPanel>
    </SettingsPage>
  )
}
