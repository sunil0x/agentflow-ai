import { NavLink } from 'react-router'
import { useCounts } from '../api/hooks'
import { NAVIGATION } from '../lib/folders'
import { Logo } from './Logo'

export function Sidebar({ compact = false, onNavigate }) {
  const counts = useCounts()

  return (
    <div className="flex h-full flex-col">
      <div className={`flex h-14 items-center ${compact ? 'justify-center' : 'px-5'}`}>
        <Logo compact={compact} />
      </div>
      <nav aria-label="Main" className="flex-1 space-y-5 overflow-y-auto px-3 py-2">
        {NAVIGATION.map(({ label, items }) => (
          <div key={label}>
            {!compact && (
              <p className="px-2 pb-1.5 text-[11px] font-medium tracking-wide text-muted uppercase">
                {label}
              </p>
            )}
            <ul className="space-y-0.5">
              {items.map(({ path, title, icon: Icon, count }) => (
                <li key={path}>
                  <NavLink
                    to={`/${path}`}
                    onClick={onNavigate}
                    title={compact ? title : undefined}
                    aria-label={compact ? title : undefined}
                    className={({ isActive }) =>
                      `flex h-8 items-center gap-2.5 rounded-md px-2 text-[13px] font-medium ${
                        compact ? 'justify-center' : ''
                      } ${
                        isActive
                          ? 'bg-accent/8 text-accent'
                          : 'text-muted hover:bg-canvas hover:text-ink'
                      }`
                    }
                  >
                    <Icon size={16} aria-hidden />
                    {!compact && (
                      <>
                        <span className="flex-1">{title}</span>
                        <span className="text-xs font-normal tabular-nums">
                          {counts.data?.[count]}
                        </span>
                      </>
                    )}
                  </NavLink>
                </li>
              ))}
            </ul>
          </div>
        ))}
      </nav>
    </div>
  )
}
