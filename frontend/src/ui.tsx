import { useEffect, useRef } from 'react'
import type { ReactNode } from 'react'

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
