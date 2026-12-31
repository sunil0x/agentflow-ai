export function SettingsPage({ children }) {
  return (
    <div className="h-full overflow-y-auto">
      <div className="mx-auto max-w-3xl space-y-4 p-4 md:p-6">{children}</div>
    </div>
  )
}

export function SettingsPanel({ title, description, action, children }) {
  return (
    <section className="rounded-lg border border-line bg-surface">
      <div className="flex items-start justify-between gap-4 border-b border-line px-4 py-3">
        <div>
          <h2 className="text-[13px] font-semibold">{title}</h2>
          {description && <p className="mt-0.5 text-[13px] text-muted">{description}</p>}
        </div>
        {action}
      </div>
      {children}
    </section>
  )
}

export function SettingRow({ label, hint, htmlFor, children }) {
  const Label = htmlFor ? 'label' : 'p'
  return (
    <div className="flex flex-wrap items-center justify-between gap-x-6 gap-y-2 border-line px-4 py-3.5 not-last:border-b">
      <div className="min-w-0 max-w-md">
        <Label htmlFor={htmlFor} className="text-[13px] font-medium">
          {label}
        </Label>
        {hint && <p className="mt-0.5 text-[13px] text-muted">{hint}</p>}
      </div>
      <div className="min-w-0 text-[13px]">{children}</div>
    </div>
  )
}
