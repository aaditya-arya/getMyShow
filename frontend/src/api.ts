export interface ShowEvent {
  id: number; event_code: string; name: string; venue: string; category: string
  date_time: string; ticket_price: string; available_seats: number
}
export interface Booking {
  id: number; user: number; event: ShowEvent; tickets: number
  total_price: string; booked_at: string; status: 'confirmed' | 'cancelled'
}
export interface Session {
  access: string
  user: { id: number; full_name: string; email: string; role: 'admin' | 'customer' }
}
export type Request = <T>(path: string, method?: string, body?: unknown) => Promise<T>
export const SESSION_KEY = 'getmyshow-session'

export class ApiError extends Error {
  status: number
  constructor(message: string, status: number) { super(message); this.status = status }
}

function describe(data: unknown): string {
  if (typeof data === 'string') return data
  if (Array.isArray(data)) return data.map(describe).join(' ')
  if (data && typeof data === 'object') return Object.entries(data).map(([key, value]) =>
    `${key === 'detail' || key === 'non_field_errors' ? '' : `${key.replaceAll('_', ' ')}: `}${describe(value)}`,
  ).join(' ')
  return 'The request could not be completed.'
}

export async function api<T>(path: string, method = 'GET', body?: unknown, token?: string): Promise<T> {
  let response: Response
  try {
    const origin = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/+$/, '')
    response = await fetch(`${origin}${path}`, {
      method,
      headers: { ...(body === undefined ? {} : { 'Content-Type': 'application/json' }), ...(token ? { Authorization: `Bearer ${token}` } : {}) },
      ...(body === undefined ? {} : { body: JSON.stringify(body) }),
    })
  } catch {
    throw new Error('Cannot reach getMyShow. Check your connection and try again.')
  }
  if (response.status === 204) return undefined as T
  const data: unknown = await response.json().catch(() => ({ detail: 'The server returned an unexpected response. Try again.' }))
  if (!response.ok) throw new ApiError(describe(data), response.status)
  return data as T
}

export function readSession(): Session | null {
  try {
    const session = JSON.parse(sessionStorage.getItem(SESSION_KEY) || 'null')
    return session?.access && session?.user?.email && ['admin', 'customer'].includes(session.user.role) ? session : null
  } catch { return null }
}
export function expiresAt(token: string): number | null {
  try {
    const payload = JSON.parse(atob(token.split('.')[1].replaceAll('-', '+').replaceAll('_', '/')))
    return typeof payload.exp === 'number' ? payload.exp * 1000 : null
  } catch { return null }
}
export const money = (value: string | number) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 2 }).format(Number(value))
export const showDate = (value: string) => new Date(value).toLocaleString('en-IN', { dateStyle: 'medium', timeStyle: 'short', timeZone: 'Asia/Kolkata' })
export const errorText = (error: unknown) => error instanceof Error ? error.message : 'Something went wrong. Please try again.'
