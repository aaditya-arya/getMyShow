import { useState } from 'react'
import type { Booking, Request } from '../api'
import { errorText, money, showDate } from '../api'
import { CollectionStatus, ErrorMessage, Modal, Notice } from '../ui'
import { useCollection, useNow } from '../hooks'

export function MyBookingsPage({ request }: { request: Request }) {
  const now = useNow()
  const collection = useCollection<Booking>('/api/bookings/me', request)
  const [selected, setSelected] = useState<Booking | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  async function cancel() {
    if (!selected) return
    setBusy(true); setError('')
    try {
      await request(`/api/bookings/${selected.id}/cancel`, 'POST')
      setSelected(null); setNotice('Booking cancelled. Your seats have been returned.'); collection.reload()
    } catch (reason) { setError(errorText(reason)) }
    finally { setBusy(false) }
  }
  return <main className="workspace">
    <div className="page-intro"><p className="eyebrow">YOUR PLANS, ALL IN ONE PLACE</p><h1>My bookings</h1><p className="muted">Good times on the calendar. Times shown in India (IST).</p></div>
    <Notice message={notice} /><CollectionStatus {...collection} label="bookings" retry={collection.reload} />
    {!collection.loading && !collection.error && collection.items.length === 0 && <div className="empty-state"><h2>Your next story is waiting.</h2><p>Explore events and book something to look forward to.</p></div>}
    <div className="bookings-list">{!collection.loading && !collection.error && collection.items.map(booking => {
      const started = new Date(booking.event.date_time).getTime() <= now
      return <article className="booking-card" key={booking.id}>
        <div className="booking-date"><strong>{new Date(booking.event.date_time).toLocaleDateString('en-IN', { day: '2-digit', timeZone: 'Asia/Kolkata' })}</strong><span>{new Date(booking.event.date_time).toLocaleDateString('en-IN', { month: 'short', timeZone: 'Asia/Kolkata' })}</span></div>
        <div className="booking-details"><span className={`status-chip ${booking.status}`}>{booking.status}</span><h2>{booking.event.name}</h2><p>{booking.event.venue} · {showDate(booking.event.date_time)}</p><p className="muted">Booking #{booking.id} · {booking.tickets} {booking.tickets === 1 ? 'ticket' : 'tickets'} · Booked {showDate(booking.booked_at)}</p></div>
        <div className="booking-actions"><strong>{money(booking.total_price)}</strong><span className="field-hint">Original booking total</span>
          {booking.status === 'confirmed' && !started && <button className="outline-button" onClick={() => { setSelected(booking); setError('') }}>Cancel booking</button>}
          {booking.status === 'confirmed' && started && <span className="muted">Event started · cancellation closed</span>}
        </div>
      </article>
    })}</div>
    {selected && <Modal title="Cancel booking" busy={busy} onClose={() => setSelected(null)}><p>Cancel your {selected.tickets} tickets for <strong>{selected.event.name}</strong>?</p><p className="muted">Your seats will become available again. Your booking record will be kept.</p><ErrorMessage message={error} /><div className="form-actions"><button className="outline-button" disabled={busy} onClick={() => setSelected(null)}>Keep tickets</button><button className="primary-button" disabled={busy} onClick={cancel}>{busy ? 'Cancelling…' : 'Confirm cancellation'}</button></div></Modal>}
  </main>
}
