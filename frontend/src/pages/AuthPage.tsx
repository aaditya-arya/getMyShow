import { useState } from 'react'
import { api, errorText } from '../api'
import type { Session } from '../api'
import { ErrorMessage } from '../ui'

export function AuthPage({ register, initialEmail, onLogin, onRegistered, changeMode, back }: {
  register: boolean; initialEmail: string; onLogin: (session: Session) => void
  onRegistered: (email: string) => void; changeMode: () => void; back: () => void
}) {
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  async function submit(event: React.SubmitEvent<HTMLFormElement>) {
    event.preventDefault(); setError(''); setBusy(true)
    const data = new FormData(event.currentTarget)
    const email = String(data.get('email')).trim()
    const password = String(data.get('password'))
    try {
      if (register) {
        const confirm = String(data.get('confirm_password'))
        if (password !== confirm) throw new Error('Passwords do not match.')
        await api('/api/auth/register', 'POST', { full_name: String(data.get('full_name')).trim(), email, password, confirm_password: confirm })
        onRegistered(email)
      } else {
        onLogin(await api<Session>('/api/auth/login', 'POST', { email, password }))
      }
    } catch (reason) { setError(errorText(reason)) }
    finally { setBusy(false) }
  }
  return <main className="auth-page">
    <section className="auth-art">
      <button className="brand" onClick={back}>getMyShow<span>.</span></button>
      <div><p className="eyebrow">YOUR NEXT GREAT STORY</p><h1>Good people.<br />Great moments.</h1><p>One account. A world of experiences.</p></div>
      <img src="/images/stage-concert.png" alt="A live concert under purple stage lights" />
      <span className="auth-spark" aria-hidden="true">✳</span>
    </section>
    <section className="auth-form-panel">
      <button className="text-button" onClick={back}>← Back to home</button>
      <div className="auth-form-inner">
        <p className="eyebrow">WELCOME TO GETMYSHOW</p>
        <h2>{register ? 'Make room for memorable.' : 'Welcome back.'}</h2>
        <p className="muted">{register ? 'Create your account and find your next experience.' : 'Sign in for your next unforgettable night.'}</p>
        <form onSubmit={submit} className="stack-form">
          {register && <label>Full name<input name="full_name" autoComplete="name" required maxLength={150} /></label>}
          <label>Email<input name="email" type="email" autoComplete="email" defaultValue={initialEmail} required maxLength={254} /></label>
          <label>Password<input name="password" type="password" autoComplete={register ? 'new-password' : 'current-password'} required /></label>
          {register && <label>Confirm password<input name="confirm_password" type="password" autoComplete="new-password" required /></label>}
          {register && <p className="field-hint">Use at least 8 characters. Avoid common, numeric or personal passwords.</p>}
          <ErrorMessage message={error} />
          <button className="primary-button" disabled={busy}>{busy ? 'Please wait…' : register ? 'Create account' : 'Sign in'}</button>
        </form>
        <p className="auth-switch">{register ? 'Already have an account?' : 'New around here?'} <button className="text-button" onClick={changeMode}>{register ? 'Sign in' : 'Create an account'}</button></p>
      </div>
    </section>
  </main>
}
