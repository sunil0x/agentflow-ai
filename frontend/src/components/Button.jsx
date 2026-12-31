const VARIANTS = {
  primary: 'bg-accent text-white hover:bg-accent/90',
  secondary: 'border border-line bg-surface hover:bg-canvas',
  danger: 'bg-danger text-white hover:bg-danger/90',
}

export function Button({
  variant = 'secondary',
  icon: Icon,
  busy = false,
  children,
  className = '',
  ...props
}) {
  return (
    <button
      type="button"
      disabled={busy}
      className={`inline-flex h-8 shrink-0 items-center justify-center gap-1.5 rounded-md px-3 text-[13px] font-medium whitespace-nowrap disabled:cursor-not-allowed disabled:opacity-60 ${VARIANTS[variant]} ${className}`}
      {...props}
    >
      {Icon && <Icon size={15} className={busy ? 'animate-spin' : ''} aria-hidden />}
      {children}
    </button>
  )
}

export function IconButton({ icon: Icon, label, spinning = false, className = '', ...props }) {
  return (
    <button
      type="button"
      aria-label={label}
      title={label}
      className={`inline-flex size-8 shrink-0 items-center justify-center rounded-md text-muted hover:bg-canvas hover:text-ink disabled:opacity-40 ${className}`}
      {...props}
    >
      <Icon size={17} className={spinning ? 'animate-spin' : ''} aria-hidden />
    </button>
  )
}
