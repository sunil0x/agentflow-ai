import { ChevronDown } from 'lucide-react'

export function Select({ label, options, className = '', ...props }) {
  return (
    <span className={`relative inline-flex ${className}`}>
      <select
        aria-label={label}
        className="h-8 w-full appearance-none rounded-md border border-line bg-surface pr-7 pl-2.5 text-[13px] font-medium hover:bg-canvas disabled:opacity-60"
        {...props}
      >
        {options.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
      <ChevronDown
        size={14}
        className="pointer-events-none absolute top-1/2 right-2 -translate-y-1/2 text-muted"
        aria-hidden
      />
    </span>
  )
}
