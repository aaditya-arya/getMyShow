import { render, screen, within, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import BookingApp from './BookingApp'

const event = { id: 1, event_code: 'GMS001', name: 'Ahmedabad Music Festival', venue: 'Ahmedabad', category: 'Concert', date_time: '2099-12-25T13:30:00Z', ticket_price: '999.00', available_seats: 10 }
const booking = { id: 5, user: 1, event, tickets: 2, total_price: '1998.00', booked_at: '2026-12-13T10:00:00Z', status: 'confirmed' }
const fetchMock = vi.fn()
const token = `header.${btoa(JSON.stringify({ exp: Math.floor(Date.now() / 1000) + 3600 }))}.signature`
function session(role = 'customer') {
  sessionStorage.setItem('getmyshow-session', JSON.stringify({ access: token, user: { id: 1, full_name: 'Avery Morgan', email: 'avery@example.com', role } }))
}
function json(data: unknown, status = 200) {
  return { ok: status >= 200 && status < 300, status, json: async () => data }
}
beforeEach(() => {
  sessionStorage.clear()
  vi.stubGlobal('fetch', fetchMock)
  fetchMock.mockReset().mockResolvedValue(json([]))
})
afterEach(() => { vi.unstubAllGlobals(); sessionStorage.clear() })

describe('connected getMyShow application', () => {
  it('registers with four English fields, then offers sign in', async () => {
    const user = userEvent.setup()
    fetchMock.mockResolvedValue(json({ id: 1, full_name: 'Avery Morgan', email: 'avery@example.com' }, 201))
    render(<BookingApp />)
    await user.click(screen.getByRole('button', { name: 'Register now' }))
    await user.type(screen.getByLabelText('Full name'), 'Avery Morgan')
    await user.type(screen.getByLabelText('Email'), 'avery@example.com')
    await user.type(screen.getByLabelText('Password', { exact: true }), 'StagePass!47Bright')
    await user.type(screen.getByLabelText('Confirm password'), 'StagePass!47Bright')
    await user.click(screen.getByRole('button', { name: 'Create account' }))
    await waitFor(() => expect(fetchMock).toHaveBeenCalledWith('/api/auth/register', expect.objectContaining({
      method: 'POST', body: JSON.stringify({ full_name: 'Avery Morgan', email: 'avery@example.com', password: 'StagePass!47Bright', confirm_password: 'StagePass!47Bright' }),
    })))
    expect(await screen.findByText('Account created. Sign in to continue.')).toBeVisible()
  })

  it('logs in using email and loads events with the Bearer token', async () => {
    const user = userEvent.setup()
    fetchMock.mockImplementation(async (url: string) => json(url.endsWith('/login') ? { access: token, user: { id: 1, full_name: 'Avery Morgan', email: 'avery@example.com', role: 'customer' } } : [event]))
    render(<BookingApp />)
    await user.click(screen.getByRole('button', { name: 'Sign in', exact: true }))
    await user.type(screen.getByLabelText('Email'), 'avery@example.com')
    await user.type(screen.getByLabelText('Password', { exact: true }), 'StagePass!47Bright')
    await user.click(screen.getByRole('button', { name: 'Sign in', exact: true }))
    expect(await screen.findByRole('heading', { name: event.name })).toBeVisible()
    expect(fetchMock).toHaveBeenCalledWith('/api/events', expect.objectContaining({ headers: expect.objectContaining({ Authorization: `Bearer ${token}` }) }))
    expect(screen.queryByRole('button', { name: 'Manage events' })).not.toBeInTheDocument()
  })

  it('submits combined search filters and confirms a ticket quantity', async () => {
    session()
    const user = userEvent.setup()
    fetchMock.mockImplementation(async (url: string) => json(url.endsWith('/book') ? booking : [event], url.endsWith('/book') ? 201 : 200))
    render(<BookingApp />)
    await screen.findByRole('heading', { name: event.name })
    await user.type(screen.getByLabelText('Event name'), 'Music')
    await user.type(screen.getByLabelText('Maximum price'), '1000')
    await user.click(screen.getByRole('button', { name: 'Search events' }))
    await waitFor(() => expect(fetchMock).toHaveBeenCalledWith('/api/events/search?name=Music&max_price=1000', expect.anything()))
    await user.click(await screen.findByRole('button', { name: `Book ${event.name}` }))
    const dialog = screen.getByRole('dialog', { name: 'Confirm booking' })
    await user.clear(within(dialog).getByLabelText('Tickets'))
    await user.type(within(dialog).getByLabelText('Tickets'), '2')
    await user.click(within(dialog).getByRole('button', { name: 'Confirm booking' }))
    await waitFor(() => expect(fetchMock).toHaveBeenCalledWith('/api/events/1/book', expect.objectContaining({ method: 'POST', body: '{"tickets":2}' })))
    expect(await screen.findByText('Booking confirmed. View your tickets in My bookings.')).toBeVisible()
  })

  it('lists and cancels own bookings through the real API contract', async () => {
    session()
    const user = userEvent.setup()
    fetchMock.mockImplementation(async (url: string) => json(url.endsWith('/cancel') ? { ...booking, status: 'cancelled' } : url.endsWith('/me') ? [booking] : [event]))
    render(<BookingApp />)
    await user.click(screen.getByRole('button', { name: 'My bookings', exact: true }))
    expect(await screen.findByText(/1,998/)).toBeVisible()
    await user.click(screen.getByRole('button', { name: 'Cancel booking', exact: true }))
    await user.click(within(screen.getByRole('dialog')).getByRole('button', { name: 'Confirm cancellation' }))
    await waitFor(() => expect(fetchMock).toHaveBeenCalledWith('/api/bookings/5/cancel', expect.objectContaining({ method: 'POST' })))
    expect(await screen.findByText('Booking cancelled. Your seats have been returned.')).toBeVisible()
  })

  it('allows an admin to create an event with actual API field names', async () => {
    session('admin')
    const user = userEvent.setup()
    fetchMock.mockImplementation(async (_url: string, init: RequestInit) => json(init.method === 'POST' ? event : [], init.method === 'POST' ? 201 : 200))
    render(<BookingApp />)
    await user.click(screen.getByRole('button', { name: 'Manage events' }))
    await user.type(screen.getByLabelText('Event code'), 'GMS001')
    await user.type(screen.getByLabelText('Event name'), event.name)
    await user.type(screen.getByLabelText('Venue'), 'Ahmedabad')
    await user.type(screen.getByLabelText('Category'), 'Concert')
    await user.type(screen.getByLabelText('Date and time'), '2099-12-25T19:00')
    await user.type(screen.getByLabelText('Ticket price'), '999')
    await user.type(screen.getByLabelText('Available seats'), '100')
    await user.click(screen.getByRole('button', { name: 'Create event', exact: true }))
    await waitFor(() => expect(fetchMock).toHaveBeenCalledWith('/api/events', expect.objectContaining({ method: 'POST', body: expect.stringContaining('"available_seats":100') })))
    expect(await screen.findByText('Event created.')).toBeVisible()
  })

  it('clears expired authentication and asks for sign in', async () => {
    session()
    fetchMock.mockResolvedValue(json({ detail: 'Token is invalid or expired' }, 401))
    render(<BookingApp />)
    expect(await screen.findByText('Your session expired. Sign in again.')).toBeVisible()
    expect(sessionStorage.getItem('getmyshow-session')).toBeNull()
    expect(screen.getByLabelText('Email')).toBeVisible()
  })

  it('shows loading, API errors and a retry action', async () => {
    session()
    let resolve!: (value: unknown) => void
    fetchMock.mockImplementation(() => new Promise(done => { resolve = done }))
    render(<BookingApp />)
    expect(screen.getByRole('status')).toHaveTextContent('Loading events')
    resolve(json({ detail: 'Service unavailable' }, 503))
    expect(await screen.findByRole('alert')).toHaveTextContent('Service unavailable')
    expect(screen.getByRole('button', { name: 'Try again' })).toBeVisible()
  })

  it('disables booking sold-out events', async () => {
    session()
    fetchMock.mockResolvedValue(json([{ ...event, available_seats: 0 }]))
    render(<BookingApp />)
    expect(await screen.findByRole('button', { name: 'Sold out' })).toBeDisabled()
  })
})
