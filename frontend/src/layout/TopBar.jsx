import { LogOut, Menu, PanelLeft, Search, User, X } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import { useLocation, useNavigate, useSearchParams } from 'react-router'
import { useSignOut, useSyncStatus } from '../api/hooks'
import { IconButton } from '../components/Button'
import { NAVIGATION } from '../lib/folders'

const PAGES = NAVIGATION.flatMap((group) => group.items)

function SearchBox() {
  const [params] = useSearchParams()
  const { pathname } = useLocation()
  const navigate = useNavigate()
  const query = params.get('q') ?? ''
  const current = pathname.split('/')[1]
  // Overview has no list of its own, so searching there opens the inbox.
  const folder = current === 'overview' ? 'inbox' : current

  const search = (text) => {
    const next = new URLSearchParams(params)
    next.delete('page')
    if (text) next.set('q', text)
    else next.delete('q')
    navigate({ pathname: `/${folder}`, search: next.toString() })
  }

  return (
    <form
      key={`${folder}:${query}`}
      role="search"
      className="relative min-w-0 max-w-md flex-1"
      onSubmit={(event) => {
        event.preventDefault()
        search(new FormData(event.currentTarget).get('q').trim())
      }}
    >
      <Search
        size={15}
        className="pointer-events-none absolute top-1/2 left-2.5 -translate-y-1/2 text-muted"
        aria-hidden
      />
      <input
        name="q"
        defaultValue={query}
        maxLength={200}
        placeholder="Search emails"
        aria-label="Search sender, subject and text"
        className="h-8 w-full rounded-md border border-line bg-canvas pr-8 pl-8 text-[13px] placeholder:text-muted"
      />
      {query && (
        <button
          type="button"
          aria-label="Clear search"
          onClick={() => search('')}
          className="absolute top-1/2 right-2 -translate-y-1/2 text-muted hover:text-ink"
        >
          <X size={15} aria-hidden />
        </button>
      )}
    </form>
  )
}

function GmailStatus({ status }) {
  if (status.isPending) return null
  const [color, text] = status.isError
    ? ['bg-warning', 'Gmail status unknown']
    : status.data.connected
      ? ['bg-success', 'Gmail connected']
      : ['bg-danger', 'Gmail not connected']
  return (
    <span className="flex items-center gap-2 text-[13px] whitespace-nowrap text-muted" title={text}>
      <span className={`size-2 rounded-full ${color}`} aria-hidden />
      <span className="sr-only lg:not-sr-only">{text}</span>
    </span>
  )
}

function AccountMenu({ email, canSignOut }) {
  const [open, setOpen] = useState(false)
  const ref = useRef(null)
  const signOut = useSignOut()

  useEffect(() => {
    if (!open) return
    const close = (event) => {
      if (event.key === 'Escape' || (event.type === 'pointerdown' && !ref.current.contains(event.target)))
        setOpen(false)
    }
    document.addEventListener('pointerdown', close)
    document.addEventListener('keydown', close)
    return () => {
      document.removeEventListener('pointerdown', close)
      document.removeEventListener('keydown', close)
    }
  }, [open])

  return (
    <div ref={ref} className="relative">
      <IconButton
        icon={User}
        label="Account"
        aria-expanded={open}
        onClick={() => setOpen(!open)}
        className="border border-line"
      />
      {open && (
        <div className="absolute right-0 z-20 mt-1.5 w-60 rounded-lg border border-line bg-surface py-1.5 shadow-lg">
          <p className="truncate px-3 py-1.5 text-[13px]">{email ?? 'No Gmail account'}</p>
          {canSignOut ? (
            <button
              type="button"
              onClick={() => signOut.mutate()}
              className="flex w-full items-center gap-2 border-t border-line px-3 pt-2.5 pb-1.5 text-[13px] text-muted hover:text-ink"
            >
              <LogOut size={15} aria-hidden /> Sign out
            </button>
          ) : (
            <p className="border-t border-line px-3 pt-2.5 pb-1.5 text-xs text-muted">
              No API key is set, so sign-in is off.
            </p>
          )}
        </div>
      )}
    </div>
  )
}

export function TopBar({ canSignOut, onToggleSidebar, onOpenMenu }) {
  const { pathname } = useLocation()
  const status = useSyncStatus()
  const title = PAGES.find((page) => page.path === pathname.split('/')[1])?.title

  useEffect(() => {
    document.title = title ? `${title} · AgentFlow AI` : 'AgentFlow AI'
  }, [title])

  return (
    <header className="flex h-14 shrink-0 items-center gap-3 border-b border-line bg-surface px-3 md:px-4">
      <IconButton icon={Menu} label="Open menu" onClick={onOpenMenu} className="md:hidden" />
      <IconButton
        icon={PanelLeft}
        label="Toggle sidebar"
        onClick={onToggleSidebar}
        className="max-md:hidden"
      />
      <h1 className="text-[15px] font-semibold whitespace-nowrap max-sm:sr-only md:min-w-32">{title}</h1>
      <SearchBox />
      <div className="ml-auto flex items-center gap-3">
        <GmailStatus status={status} />
        <AccountMenu email={status.data?.email} canSignOut={canSignOut} />
      </div>
    </header>
  )
}
