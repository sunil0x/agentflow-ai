export function Logo({ compact = false }) {
  return (
    <span className="flex items-center gap-2.5">
      <img src={`${import.meta.env.BASE_URL}favicon.svg`} alt="" className="size-6" />
      {!compact && <span className="font-semibold tracking-tight">AgentFlow AI</span>}
    </span>
  )
}
