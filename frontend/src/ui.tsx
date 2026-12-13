import { useEffect, useRef, useState } from 'react'
import type { ReactNode } from 'react'
import { errorText } from './api'
import type { Request } from './api'

export function useCollection<T>(path: string, request: Request) {
  const [items, setItems] = useState<T[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [version, setVersion] = useState(0)
  useEffect(() => {
    let active = true
    setLoading(true); setError('')
    request<T[]>(path).then(data => { if (active) setItems(data) })
      .catch(reason => { if (active) setError(errorText(reason)) })
      .finally(() => { if (active) setLoading(false) })
    return () => { active = false }
  }, [path, request, version])
  return { items, loading, error, reload: () => setVersion(v => v + 1) }
}

export function ErrorMessage({ message }: { message: string }) {
  return message ? <p className="error-message" role="alert">{message}</p> : null
}
export function Notice({ message }: { message: string }) {
  return message ? <p className="notice" role="status">{message}</p> : null
}
export function CollectionStatus({ loading, error, label, retry }: { loading: boolean; error: string; label: string; retry: () => void }) {
  return <>
    {loading && <p role="status" className="loading">Loading {label}…</p>}
    <ErrorMessage message={error} />
    {error && <button className="outline-button" onClick={retry}>Try again</button>}
  </>
}
export function Modal({ title, onClose, children, busy = false }: { title: string; onClose: () => void; children: ReactNode; busy?: boolean }) {
  const ref = useRef<HTMLDialogElement>(null)
  useEffect(() => { ref.current?.showModal() }, [])
  return <dialog ref={ref} className="live-dialog" aria-label={title} onCancel={event => { event.preventDefault(); if (!busy) onClose() }}>
    <div className="dialog-top"><h2>{title}</h2><button className="close-button" disabled={busy} aria-label="Close dialog" onClick={onClose}>×</button></div>
    {children}
  </dialog>
}
