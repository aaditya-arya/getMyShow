import { useRef, useState } from 'react'
import type { Request, ShowEvent } from '../api'
import { errorText, money, showDate } from '../api'
import { CollectionStatus, ErrorMessage, Modal, Notice } from '../ui'
import { useCollection, useNow } from '../hooks'

function localInput(value: string) {
  const date = new Date(value)
  return new Date(date.getTime() - date.getTimezoneOffset() * 60000).toISOString().slice(0, 16)
}

export function AdminPage({ request }: { request: Request }) {
  const now = useNow()
  const collection = useCollection<ShowEvent>('/api/events/manage', request)
  const [editing, setEditing] = useState<ShowEvent | null>(null)
  const [action, setAction] = useState<{ kind: 'seats' | 'delete'; event: ShowEvent } | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [seats, setSeats] = useState('50')
  const formRef = useRef<HTMLFormElement>(null)
  async function save(event: React.SubmitEvent<HTMLFormElement>) {
    event.preventDefault(); setBusy(true); setError(''); setNotice('')
    const form = new FormData(event.currentTarget)
    try {
      await request(editing ? `/api/events/${editing.id}` : '/api/events', editing ? 'PUT' : 'POST', {
        event_code: String(form.get('event_code')).trim(), name: String(form.get('name')).trim(),
        venue: String(form.get('venue')).trim(), category: String(form.get('category')).trim(),
        date_time: new Date(String(form.get('date_time'))).toISOString(),
        ticket_price: String(form.get('ticket_price')), available_seats: Number(form.get('available_seats')),
      })
      setNotice(editing ? 'Event updated.' : 'Event created.'); setEditing(null); formRef.current?.reset(); collection.reload()
    } catch (reason) { setError(errorText(reason)) }
    finally { setBusy(false) }
  }
  async function confirm(event?: React.SubmitEvent<HTMLFormElement>) {
    event?.preventDefault()
    if (!action) return
    setBusy(true); setError(''); setNotice('')
    try {
      await request(`/api/events/${action.event.id}${action.kind === 'seats' ? '/add-seats' : ''}`,
        action.kind === 'seats' ? 'POST' : 'DELETE', action.kind === 'seats' ? { seats: Number(seats) } : undefined)
      setNotice(action.kind === 'seats' ? 'Seats added.' : 'Event deleted.')
      if (editing?.id === action.event.id) setEditing(null)
      setAction(null); collection.reload()
    } catch (reason) { setError(errorText(reason)) }
    finally { setBusy(false) }
  }
  return <main className="workspace">
    <div className="page-intro"><p className="eyebrow">MAKE THE GOOD TIMES HAPPEN</p><h1>Manage events</h1><p className="muted">Create experiences, keep details fresh and make room for more.</p></div>
    <Notice message={notice} />
    <div className="admin-layout">
      <section className="admin-form-panel">
        <h2>{editing ? 'Update event' : 'Create event'}</h2><p className="field-hint">Date and time use your browser’s local timezone. Customers see India time.</p>
        <form key={editing?.id ?? 'new'} ref={formRef} className="stack-form" onSubmit={save}>
          <label>Event code<input name="event_code" required maxLength={50} defaultValue={editing?.event_code} /></label>
          <label>Event name<input name="name" required maxLength={200} defaultValue={editing?.name} /></label>
          <label>Venue<input name="venue" required maxLength={200} defaultValue={editing?.venue} /></label>
          <label>Category<input name="category" required maxLength={100} defaultValue={editing?.category} /></label>
          <label>Date and time<input name="date_time" type="datetime-local" required defaultValue={editing ? localInput(editing.date_time) : ''} /></label>
          <div className="form-pair"><label>Ticket price<input name="ticket_price" type="number" min="0" max="99999999.99" step="0.01" required defaultValue={editing?.ticket_price} /></label>
            <label>Available seats<input name="available_seats" type="number" min="0" max="2147483647" step="1" required defaultValue={editing?.available_seats} /></label></div>
          {!action && <ErrorMessage message={error} />}
          <button className="primary-button" disabled={busy}>{busy ? 'Saving…' : editing ? 'Save changes' : 'Create event'}</button>
          {editing && <button className="text-button" type="button" onClick={() => { setEditing(null); setError('') }}>Cancel editing</button>}
        </form>
      </section>
      <section className="admin-inventory"><div className="section-heading"><h2>Event inventory</h2><span className="muted">Includes past events</span></div>
        <CollectionStatus {...collection} label="inventory" retry={collection.reload} />
        {!collection.loading && !collection.error && collection.items.length === 0 && <div className="empty-state"><h3>Your stage is ready.</h3><p>Create your first event to get started.</p></div>}
        {!collection.loading && !collection.error && collection.items.map(event => <article className="inventory-card" key={event.id}>
          <div><p className="event-code">{event.event_code} · #{event.id}</p><h3>{event.name}</h3><p className="muted">{event.venue} · {event.category}</p><p>{showDate(event.date_time)}</p><p><strong>{money(event.ticket_price)}</strong> · {event.available_seats} available seats {new Date(event.date_time).getTime() <= now && <span className="status-chip">Past event</span>}</p></div>
          <div className="inventory-actions"><button className="outline-button" disabled={busy} aria-label={`Edit ${event.name}`} onClick={() => { setEditing(event); setError(''); setNotice(''); formRef.current?.scrollIntoView?.({ behavior: 'smooth', block: 'center' }) }}>Edit</button>
            <button className="outline-button" disabled={busy} aria-label={`Add seats to ${event.name}`} onClick={() => { setAction({ kind: 'seats', event }); setSeats('50'); setError('') }}>Add seats</button>
            <button className="text-button danger" disabled={busy} aria-label={`Delete ${event.name}`} onClick={() => { setAction({ kind: 'delete', event }); setError('') }}>Delete</button></div>
        </article>)}
      </section>
    </div>
    {action && <Modal title={action.kind === 'seats' ? 'Add available seats' : 'Delete event'} busy={busy} onClose={() => { setAction(null); setError('') }}>
      <h3>{action.event.name}</h3>
      {action.kind === 'seats' ? <form className="stack-form" onSubmit={confirm}><label>Seats to add<input type="number" min="1" step="1" max="2147483647" required value={seats} onChange={e => setSeats(e.target.value)} autoFocus /></label><ErrorMessage message={error} /><button className="primary-button" disabled={busy}>{busy ? 'Adding…' : 'Add seats'}</button></form>
        : <><p className="muted">This removes the event permanently. Events with booking history cannot be deleted.</p><ErrorMessage message={error} /><button className="primary-button danger-button" disabled={busy} onClick={() => confirm()}>{busy ? 'Deleting…' : 'Confirm deletion'}</button></>}
    </Modal>}
  </main>
}
