const time = new Intl.DateTimeFormat(undefined, { hour: 'numeric', minute: '2-digit' })
const day = new Intl.DateTimeFormat(undefined, { month: 'short', day: 'numeric' })
const dayWithYear = new Intl.DateTimeFormat(undefined, { dateStyle: 'medium' })
const full = new Intl.DateTimeFormat(undefined, { dateStyle: 'medium', timeStyle: 'short' })

const HALF_YEAR_MS = 183 * 24 * 60 * 60 * 1000

export function shortDate(value) {
  const date = new Date(value)
  const now = new Date()
  if (date.toDateString() === now.toDateString()) return time.format(date)
  return (now - date < HALF_YEAR_MS ? day : dayWithYear).format(date)
}

export const fullDate = (value) => full.format(new Date(value))

const relative = new Intl.RelativeTimeFormat(undefined, { numeric: 'auto', style: 'short' })

export function relativeTime(value, now) {
  const minutes = Math.round((new Date(value) - now) / 60_000)
  if (minutes >= 0) return 'just now'
  if (minutes > -60) return relative.format(minutes, 'minute')
  if (minutes > -24 * 60) return relative.format(Math.round(minutes / 60), 'hour')
  return relative.format(Math.round(minutes / 1440), 'day')
}

export const seconds = (ms) => (ms === null ? 'Not recorded' : `${(ms / 1000).toFixed(1)} s`)

/** "Ram Rai <ram@example.com>" becomes "Ram Rai". */
export function senderName(sender) {
  const name = sender.replace(/<[^>]*>\s*$/, '').replace(/^"|"\s*$/g, '').trim()
  return name || sender.replace(/[<>]/g, '')
}

export const percent = (value) => `${Math.round(value * 100)}%`

export const capitalize = (text) => text.charAt(0).toUpperCase() + text.slice(1)

export function fileSize(bytes) {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 ** 2) return `${Math.round(bytes / 1024)} KB`
  return `${(bytes / 1024 ** 2).toFixed(1)} MB`
}
