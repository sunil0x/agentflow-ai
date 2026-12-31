import { useSearchParams } from 'react-router'
import { capitalize } from './format'

export const optionsFor = (all, values) => [
  { value: '', label: all },
  ...values.map((value) => ({ value, label: capitalize(value) })),
]

/** Filters kept in the address bar, so reloading or going back keeps them. */
export function useUrlFilters() {
  const [params, setParams] = useSearchParams()

  const set = (name, value) => {
    const next = new URLSearchParams(params)
    if (name !== 'page') next.delete('page')
    if (value) next.set(name, value)
    else next.delete(name)
    setParams(next)
  }

  return {
    page: Math.max(1, Number.parseInt(params.get('page'), 10) || 1),
    search: params.get('q') ?? '',
    // Unknown values in the address are ignored.
    get: (name, allowed) => allowed.find((value) => value === params.get(name)) ?? '',
    set,
    setPage: (page) => set('page', page > 1 ? String(page) : ''),
  }
}
