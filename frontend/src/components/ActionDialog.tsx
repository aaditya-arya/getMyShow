import { useEffect, useRef } from 'react'
import type { Action } from '../actions'
import { Sparkle } from './Sparkle'

export function ActionDialog({ action, onClose }: { action: Action | null; onClose: () => void }) {
  const dialogRef = useRef<HTMLDialogElement>(null)

  useEffect(() => {
    const dialog = dialogRef.current
    if (action && dialog && !dialog.open) dialog.showModal()
    if (!action && dialog?.open) dialog.close()
  }, [action])

  const message = action === 'Register now'
    ? 'Account registration will be available soon.'
    : action === 'Sign in'
      ? 'Account sign-in will be available soon.'
      : 'This option will be available soon.'

  return (
    <dialog
      ref={dialogRef} className="action-dialog" aria-labelledby="action-dialog-title"
      aria-describedby="action-dialog-description" onClose={onClose}
      onCancel={event => { event.preventDefault(); onClose() }}
    >
      <button className="dialog-close" aria-label="Close dialog" onClick={onClose}>×</button>
      <Sparkle className="dialog-sparkle" />
      <p className="eyebrow">GOOD THINGS ARE ON THE WAY</p>
      <h2 id="action-dialog-title">{action}</h2>
      <p id="action-dialog-description">{message}</p>
      <a className="primary-button" href="#events" onClick={onClose}>Keep exploring</a>
    </dialog>
  )
}
