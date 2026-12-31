import { useState } from 'react'
import { useSignIn } from '../api/hooks'
import { Button } from '../components/Button'
import { InlineError } from '../components/States'
import { Logo } from '../layout/Logo'

export function SignInPage() {
  const [key, setKey] = useState('')
  const signIn = useSignIn()

  const submit = (event) => {
    event.preventDefault()
    signIn.mutate(key.trim())
  }

  return (
    <main className="flex min-h-dvh items-center justify-center p-4">
      <form
        onSubmit={submit}
        className="w-full max-w-sm rounded-lg border border-line bg-surface p-6"
      >
        <Logo />
        <h1 className="mt-6 text-base font-semibold">Sign in</h1>
        <p className="mt-1 mb-5 text-[13px] text-muted">
          Enter the APP_API_KEY value from your .env file.
        </p>
        <label htmlFor="key" className="mb-1.5 block text-[13px] font-medium">
          API key
        </label>
        <input
          id="key"
          type="password"
          autoComplete="current-password"
          autoFocus
          required
          value={key}
          onChange={(event) => setKey(event.target.value)}
          className="mb-3 h-9 w-full rounded-md border border-line px-3"
        />
        <InlineError error={signIn.error} />
        <Button
          type="submit"
          variant="primary"
          disabled={signIn.isPending || !key.trim()}
          className="mt-3 h-9 w-full"
        >
          {signIn.isPending ? 'Signing in' : 'Sign in'}
        </Button>
      </form>
    </main>
  )
}
