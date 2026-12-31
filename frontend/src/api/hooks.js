import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { request } from './client'

// Emails synced in the background appear without reloading the page.
const REFRESH_MS = 30_000

export const useSession = () =>
  useQuery({ queryKey: ['session'], queryFn: () => request('/session') })

export function useSignIn() {
  const client = useQueryClient()
  return useMutation({
    mutationFn: (key) => request('/session', { method: 'POST', body: { key } }),
    onSuccess: () => client.invalidateQueries({ queryKey: ['session'] }),
  })
}

export function useSignOut() {
  const client = useQueryClient()
  return useMutation({
    mutationFn: () => request('/session', { method: 'DELETE' }),
    onSuccess: async () => {
      await client.invalidateQueries({ queryKey: ['session'] })
      // Remove the emails from memory too.
      client.removeQueries({ predicate: (query) => query.queryKey[0] !== 'session' })
    },
  })
}

export const useEmails = (filters) =>
  useQuery({
    queryKey: ['emails', filters],
    queryFn: () => request('/emails', { params: filters }),
    placeholderData: keepPreviousData,
    refetchInterval: REFRESH_MS,
  })

export const useCounts = () =>
  useQuery({
    queryKey: ['counts'],
    queryFn: () => request('/emails/counts'),
    refetchInterval: REFRESH_MS,
  })

export const useEmail = (id) =>
  useQuery({ queryKey: ['email', id], queryFn: () => request(`/emails/${id}`) })

function useEmailMutation(id, mutationFn) {
  const client = useQueryClient()
  return useMutation({
    mutationFn,
    onSuccess: (email) => {
      client.setQueryData(['email', id], email)
      client.invalidateQueries({ queryKey: ['emails'] })
      client.invalidateQueries({ queryKey: ['counts'] })
    },
  })
}

export const useUpdateEmail = (id) =>
  useEmailMutation(id, (change) => request(`/emails/${id}`, { method: 'PATCH', body: change }))

export const useReclassify = (id) =>
  useEmailMutation(id, (provider) =>
    request(`/emails/${id}/reclassify`, { method: 'POST', params: { provider } }),
  )

export const useProviders = () =>
  useQuery({ queryKey: ['providers'], queryFn: () => request('/providers') })

export const useGmailStatus = () =>
  useQuery({
    queryKey: ['gmail-status'],
    queryFn: () => request('/auth/google/status'),
    refetchInterval: REFRESH_MS,
  })

export function useSync() {
  const client = useQueryClient()
  return useMutation({
    mutationFn: () => request('/gmail/sync', { method: 'POST' }),
    onSettled: () => {
      client.invalidateQueries({ queryKey: ['emails'] })
      client.invalidateQueries({ queryKey: ['counts'] })
    },
  })
}
