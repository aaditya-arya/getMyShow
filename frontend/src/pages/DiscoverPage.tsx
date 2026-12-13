import { useState } from 'react'
import type { Request, ShowEvent } from '../api'
import { errorText, money, showDate } from '../api'
import { CollectionStatus, ErrorMessage, Modal, Notice } from '../ui'
import { useCollection, useNow } from '../hooks'

export function DiscoverPage({ request }: { request: Request }) {
  const now = useNow()
  const [query, setQuery] = useState('')
  const collection = useCollection<ShowEvent>(query ? `/api/events/search?${query}` : '/api/events', request)
  const [selected, setSelected] = useState<ShowEvent | null>(null)
  const [tickets, setTickets] = useState('1')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  function search(event: React.SubmitEvent<HTMLFormElement>) {
    event.preventDefault()
    const params = new URLSearchParams()
    new FormData(event.currentTarget).forEach((value, key) => { if (String(value).trim()) params.set(key, String(value).trim()) })
    setQuery(params.toString()); collection.reload()
  }
  async function book(event: React.SubmitEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!selected) return
    setBusy(true); setError('')
    try {
      await request(`/api/events/${selected.id}/book`, 'POST', { tickets: Number(tickets) })
      setSelected(null); setNotice('Booking confirmed. View your tickets in My bookings.'); collection.reload()
    } catch (reason) { setError(errorText(reason)); collection.reload() }
    finally { setBusy(false) }
  }
  return <main className="workspace">
    <section className="discovery-banner">
      <div><p className="eyebrow">MAKE TIME FOR A GOOD TIME</p><h1>Find your kind<br />of unforgettable.</h1><p>Live music, big ideas and a place for you.</p></div>
      <img src="/images/stage-concert.png" alt="Live music with a crowd under purple lights" />
      <span className="discovery-star" aria-hidden="true">✳</span>
    </section>
    <div className="section-heading"><div><p className="eyebrow">THE NEXT THING TO LOOK FORWARD TO</p><h2>Upcoming events</h2></div><span className="muted">Times in India (IST)</span></div>
    <form className="search-form" onSubmit={search} onReset={() => { setQuery(''); collection.reload() }}>
      <label>Event name<input name="name" placeholder="Find your next show" /></label>
      <label>Venue<input name="venue" placeholder="City or venue" /></label>
      <label>Category<input name="category" placeholder="e.g. Concert" /></label>
      <label>From date<input name="date_from" type="date" /></label>
      <label>To date<input name="date_to" type="date" /></label>
      <label>Minimum price<input name="min_price" type="number" min="0" step="0.01" placeholder="₹ 0" /></label>
      <label>Maximum price<input name="max_price" type="number" min="0" step="0.01" placeholder="Any price" /></label>
      <div className="form-actions"><button className="primary-button">Search events</button><button className="text-button" type="reset">Clear filters</button></div>
    </form>
    <Notice message={notice} />
    <CollectionStatus {...collection} label="events" retry={collection.reload} />
    {!collection.loading && !collection.error && collection.items.length === 0 && <div className="empty-state"><h3>No events found.</h3><p>Try another search, or check back for something new.</p></div>}
    <div className="event-grid">
      {!collection.loading && !collection.error && collection.items.map(event => {
        const past = new Date(event.date_time).getTime() <= now
        return <article className="event-card" key={event.id}>
          <div className="event-image"><img src={event.category.toLowerCase() === 'concert' ? '/images/stage-concert.png' : '/images/stage-conference.png'} alt="" /><span className="category-chip">{event.category}</span></div>
          <div className="event-card-body"><p className="event-code">{event.event_code}</p><h3>{event.name}</h3><p className="muted">{event.venue}</p><p>{showDate(event.date_time)}</p>
            <div className="event-price"><strong>{money(event.ticket_price)}</strong><span className="muted">{event.available_seats} seats left</span></div>
            <button className="primary-button" disabled={past || event.available_seats === 0} aria-label={past ? 'Event started' : event.available_seats === 0 ? 'Sold out' : `Book ${event.name}`} onClick={() => { setSelected(event); setTickets('1'); setError(''); setNotice('') }}>{past ? 'Event started' : event.available_seats === 0 ? 'Sold out' : 'Book tickets →'}</button>
          </div>
        </article>
      })}
    </div>
    {selected && <Modal title="Confirm booking" busy={busy} onClose={() => setSelected(null)}>
      <p className="muted">{selected.category} · {selected.venue}</p><h3>{selected.name}</h3><p>{showDate(selected.date_time)}</p>
      <form className="stack-form" onSubmit={book}>
        <label>Tickets<input type="number" min="1" max={selected.available_seats} step="1" required value={tickets} onChange={e => setTickets(e.target.value)} autoFocus /></label>
        <div className="booking-total"><span>{money(selected.ticket_price)} per ticket</span><strong>{money(Number(selected.ticket_price) * Number(tickets))}</strong></div>
        <p className="field-hint">Confirm to reserve your tickets. The server checks the latest price and availability.</p>
        <ErrorMessage message={error} /><button className="primary-button" disabled={busy}>{busy ? 'Confirming…' : 'Confirm booking'}</button>
      </form>
    </Modal>}
  </main>
}
