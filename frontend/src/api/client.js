export class ApiError extends Error {
  constructor(status, message) {
    super(message)
    this.status = status
  }
}

export async function request(path, { method = 'GET', params = {}, body } = {}) {
  const query = new URLSearchParams(
    Object.entries(params).filter(([, value]) => value !== undefined && value !== ''),
  ).toString()

  let response
  try {
    response = await fetch(query ? `${path}?${query}` : path, {
      method,
      // The server requires X-Dashboard on changes made with the session cookie.
      headers: { 'X-Dashboard': '1', ...(body && { 'Content-Type': 'application/json' }) },
      body: body && JSON.stringify(body),
    })
  } catch {
    throw new ApiError(0, 'The AgentFlow server is not responding. Check that it is running.')
  }

  if (response.status === 204) return null
  const data = await response.json().catch(() => null)
  if (!response.ok) {
    const detail = typeof data?.detail === 'string' ? data.detail : null
    throw new ApiError(response.status, detail ?? `Request failed (${response.status})`)
  }
  return data
}
