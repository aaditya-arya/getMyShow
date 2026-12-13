import { afterEach, expect, it, vi } from 'vitest'
import { api } from './api'

afterEach(() => { vi.unstubAllGlobals(); vi.unstubAllEnvs() })

it('uses the configured API origin for separately hosted frontend deployments', async () => {
  vi.stubEnv('VITE_API_BASE_URL', 'https://api.getmyshow.example/')
  const fetchMock = vi.fn().mockResolvedValue({ ok: true, status: 200, json: async () => [] })
  vi.stubGlobal('fetch', fetchMock)
  await api('/api/events', 'GET', undefined, 'signed-access-token')
  expect(fetchMock).toHaveBeenCalledWith('https://api.getmyshow.example/api/events', expect.objectContaining({
    headers: { Authorization: 'Bearer signed-access-token' },
  }))
})

it('keeps relative API requests for the existing local Vite proxy', async () => {
  vi.stubEnv('VITE_API_BASE_URL', '')
  const fetchMock = vi.fn().mockResolvedValue({ ok: true, status: 200, json: async () => [] })
  vi.stubGlobal('fetch', fetchMock)
  await api('/api/events')
  expect(fetchMock).toHaveBeenCalledWith('/api/events', expect.anything())
})
