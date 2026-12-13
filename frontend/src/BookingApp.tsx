import { useCallback, useEffect, useState } from 'react'
import { ApiError, api, expiresAt, readSession, SESSION_KEY } from './api'
import type { Session } from './api'
import type { Action } from './actions'
import { EntryPage } from './components/EntryPage'
import { EventHero } from './components/EventHero'
import { AuthPage } from './pages/AuthPage'
import { DiscoverPage } from './pages/DiscoverPage'
import { MyBookingsPage } from './pages/MyBookingsPage'
import { AdminPage } from './pages/AdminPage'
import { Notice } from './ui'
import './app.css'

type Page = 'home' | 'register' | 'login' | 'events' | 'bookings' | 'admin'

export default function BookingApp() {
  const [session, setSession] = useState<Session | null>(readSession)
  const [page, setPage] = useState<Page>(() => readSession() ? 'events' : 'home')
  const [notice, setNotice] = useState('')
  const [email, setEmail] = useState('')
  const signOut = useCallback((expired = false) => {
    sessionStorage.removeItem(SESSION_KEY); setSession(null); setPage(expired ? 'login' : 'home')
    setNotice(expired ? 'Your session expired. Sign in again.' : '')
  }, [])
  const request = useCallback(async function request<T>(path: string, method = 'GET', body?: unknown): Promise<T> {
    try { return await api<T>(path, method, body, session?.access) }
    catch (error) { if (error instanceof ApiError && error.status === 401 && session) signOut(true); throw error }
  }, [session, signOut])
  useEffect(() => {
    if (!session) return
    const expiry = expiresAt(session.access)
    if (expiry === null) return
    const timer = window.setTimeout(() => signOut(true), Math.max(0, expiry - Date.now()))
    return () => window.clearTimeout(timer)
  }, [session, signOut])
  function login(value: Session) {
    sessionStorage.setItem(SESSION_KEY, JSON.stringify(value)); setSession(value); setNotice(''); setPage('events')
  }
  function landingAction(action: Action) {
    if (action === 'Register now') setPage('register')
    else if (!session) setPage('login')
    else setPage(action === 'My bookings' || action === 'Cancel booking' ? 'bookings' : ['Create event', 'Update event', 'Delete event', 'Add seats'].includes(action) && session.user.role === 'admin' ? 'admin' : 'events')
    setNotice(''); window.scrollTo?.({ top: 0 })
  }
  const authenticated = session && !['login', 'register', 'home'].includes(page)
  return <div className="application">
    <a className="skip-link" href="#app-content">Skip to content</a>
    {authenticated && <header className="app-header">
      <button className="brand" onClick={() => setPage('events')}>getMyShow<span>.</span></button>
      <nav aria-label="Main navigation"><button aria-current={page === 'events' ? 'page' : undefined} onClick={() => setPage('events')}>Discover</button><button aria-current={page === 'bookings' ? 'page' : undefined} onClick={() => setPage('bookings')}>My bookings</button>
        {session.user.role === 'admin' && <button aria-current={page === 'admin' ? 'page' : undefined} onClick={() => setPage('admin')}>Manage events</button>}</nav>
      <div className="account-nav"><span>{session.user.full_name || session.user.email}</span><button className="text-button" onClick={() => signOut()}>Sign out</button></div>
    </header>}
    <div id="app-content" tabIndex={-1}>
      <Notice message={notice} />
      {page === 'home' && <main><EntryPage onAction={landingAction} /><EventHero onAction={landingAction} /></main>}
      {(page === 'register' || page === 'login') && <AuthPage key={page} register={page === 'register'} initialEmail={email} onLogin={login}
        onRegistered={value => { setEmail(value); setNotice('Account created. Sign in to continue.'); setPage('login') }}
        changeMode={() => { setPage(page === 'register' ? 'login' : 'register'); setNotice('') }} back={() => { setPage(session ? 'events' : 'home'); setNotice('') }} />}
      {authenticated && page === 'events' && <DiscoverPage request={request} />}
      {authenticated && page === 'bookings' && <MyBookingsPage request={request} />}
      {authenticated && page === 'admin' && session.user.role === 'admin' && <AdminPage request={request} />}
    </div>
    {authenticated && <footer className="app-footer"><span>getMyShow · Good people. Great moments.</span><span>Made for being there.</span></footer>}
  </div>
}
