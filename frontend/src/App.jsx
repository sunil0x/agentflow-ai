import { Navigate, Route, Routes } from 'react-router'
import { useSession } from './api/hooks'
import { ErrorState } from './components/States'
import { AppShell } from './layout/AppShell'
import { FOLDERS } from './lib/folders'
import { HistoryPage } from './pages/HistoryPage'
import { InboxPage } from './pages/InboxPage'
import { OverviewPage } from './pages/OverviewPage'
import { GmailPage } from './pages/settings/GmailPage'
import { PreferencesPage } from './pages/settings/PreferencesPage'
import { ProvidersPage } from './pages/settings/ProvidersPage'
import { SignInPage } from './pages/SignInPage'

export default function App() {
  const session = useSession()

  if (session.isPending) return null
  if (session.isError) {
    return (
      <div className="h-dvh">
        <ErrorState error={session.error} onRetry={session.refetch} />
      </div>
    )
  }
  if (!session.data.signed_in) return <SignInPage />

  return (
    <Routes>
      <Route element={<AppShell canSignOut={session.data.required} />}>
        {FOLDERS.map((folder) => (
          <Route
            key={folder.path}
            path={`${folder.path}/:emailId?`}
            element={<InboxPage key={folder.path} folder={folder} />}
          />
        ))}
        <Route path="overview" element={<OverviewPage />} />
        <Route path="history" element={<HistoryPage />} />
        <Route path="settings/providers" element={<ProvidersPage />} />
        <Route path="settings/gmail" element={<GmailPage />} />
        <Route path="settings/preferences" element={<PreferencesPage />} />
        <Route path="*" element={<Navigate to="/overview" replace />} />
      </Route>
    </Routes>
  )
}
