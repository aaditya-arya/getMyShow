import { act, render, screen } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import BookingApp from './BookingApp'

afterEach(() => { vi.useRealTimers(); vi.unstubAllGlobals(); sessionStorage.clear() })

it('disables booking when an event starts while the discovery page stays open', async () => {
  vi.useFakeTimers()
  vi.setSystemTime(new Date('2030-01-01T10:00:00Z'))
  sessionStorage.setItem('getmyshow-session', JSON.stringify({
    access: `header.${btoa(JSON.stringify({ exp: Math.floor(Date.now() / 1000) + 3600 }))}.signature`,
    user: { id: 1, full_name: 'Avery Morgan', email: 'avery@example.com', role: 'customer' },
  }))
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: true, status: 200, json: async () => [{
    id: 1, event_code: 'SOON', name: 'Starting Soon', venue: 'Ahmedabad', category: 'Concert',
    date_time: '2030-01-01T10:00:01Z', ticket_price: '999.00', available_seats: 5,
  }] }))
  render(<BookingApp />)
  await act(async () => {})
  expect(screen.getByRole('button', { name: 'Book Starting Soon' })).toBeEnabled()
  await act(async () => { vi.advanceTimersByTime(16000) })
  expect(screen.getByRole('button', { name: 'Event started' })).toBeDisabled()
})
