import { useEffect, useState } from 'react'
import { errorText } from './api'
import type { Request } from './api'

export function useNow() {
  const [now, setNow] = useState(Date.now)
  useEffect(() => {
    const timer = window.setInterval(() => setNow(Date.now()), 1000)
    return () => window.clearInterval(timer)
  }, [])
  return now
}

export function useCollection<T>(path: string, request: Request) {
  const [version, setVersion] = useState(0)
  const [result, setResult] = useState<{
    path: string; version: number; request: Request; items: T[]; error: string
  } | null>(null)
  useEffect(() => {
    let active = true
    request<T[]>(path).then(items => {
      if (active) setResult({ path, version, request, items, error: '' })
    }).catch(reason => {
      if (active) setResult({ path, version, request, items: [], error: errorText(reason) })
    })
    return () => { active = false }
  }, [path, request, version])
  const current = result?.path === path && result.version === version && result.request === request ? result : null
  return { items: current?.items ?? [], loading: !current, error: current?.error ?? '', reload: () => setVersion(v => v + 1) }
}
