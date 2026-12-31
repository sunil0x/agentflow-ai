import { useEffect, useState } from 'react'
import { Outlet } from 'react-router'
import { Sidebar } from './Sidebar'
import { TopBar } from './TopBar'

const STORAGE_KEY = 'sidebar-compact'

export function AppShell({ canSignOut }) {
  const [compact, setCompact] = useState(() => localStorage.getItem(STORAGE_KEY) === 'true')
  const [menuOpen, setMenuOpen] = useState(false)

  useEffect(() => localStorage.setItem(STORAGE_KEY, compact), [compact])

  useEffect(() => {
    if (!menuOpen) return
    const close = (event) => event.key === 'Escape' && setMenuOpen(false)
    document.addEventListener('keydown', close)
    return () => document.removeEventListener('keydown', close)
  }, [menuOpen])

  return (
    <div className="flex h-dvh">
      <aside
        className={`shrink-0 border-r border-line bg-surface max-md:hidden ${compact ? 'w-15' : 'w-56'}`}
      >
        <Sidebar compact={compact} />
      </aside>

      {menuOpen && (
        <div className="fixed inset-0 z-30 md:hidden">
          <div className="absolute inset-0 bg-ink/30" onClick={() => setMenuOpen(false)} />
          <aside className="relative h-full w-64 border-r border-line bg-surface">
            <Sidebar onNavigate={() => setMenuOpen(false)} />
          </aside>
        </div>
      )}

      <div className="flex min-w-0 flex-1 flex-col">
        <TopBar
          canSignOut={canSignOut}
          onToggleSidebar={() => setCompact(!compact)}
          onOpenMenu={() => setMenuOpen(true)}
        />
        <main className="min-h-0 flex-1">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
