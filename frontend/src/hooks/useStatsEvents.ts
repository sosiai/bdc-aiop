/**
 * SSE Hook for subscribing to statistics panel updates
 */
import { useEffect, useRef, useCallback } from "react"

export interface StatsUpdateEvent {
  event_type: "stats_update"
  queue_backlog: { high: number; normal: number; low: number }
  today_processed: number
  today_total: number
  today_success_rate: number
  timestamp: string
}

interface UseStatsEventsOptions {
  onMessage?: (event: StatsUpdateEvent) => void
  onError?: (error: Event) => void
}

const RECONNECT_DELAY_MS = 5_000

export function useStatsEvents({ onMessage, onError }: UseStatsEventsOptions) {
  const eventSourceRef = useRef<EventSource | null>(null)
  const reconnectTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null)
  const isMountedRef = useRef(true)

  const connect = useCallback(() => {
    if (!isMountedRef.current) return

    const baseUrl = import.meta.env.VITE_API_BASE_URL || "/api"
    const url = `${baseUrl}/v1/events/stats`

    try {
      const eventSource = new EventSource(url)
      eventSourceRef.current = eventSource

      eventSource.onmessage = (event: MessageEvent) => {
        if (!isMountedRef.current) return
        try {
          const data: StatsUpdateEvent = JSON.parse(event.data)
          if (data.event_type === "stats_update") {
            onMessage?.(data)
          }
        } catch {
          // Ignore parse errors
        }
      }

      eventSource.onerror = (error: Event) => {
        if (!isMountedRef.current) return
        eventSource.close()
        onError?.(error)
        // Auto-reconnect after delay
        reconnectTimeoutRef.current = setTimeout(() => {
          if (isMountedRef.current) {
            connect()
          }
        }, RECONNECT_DELAY_MS)
      }
    } catch {
      // Connection failed, schedule reconnect
      reconnectTimeoutRef.current = setTimeout(() => {
        if (isMountedRef.current) {
          connect()
        }
      }, RECONNECT_DELAY_MS)
    }
  }, [onMessage, onError])

  useEffect(() => {
    isMountedRef.current = true
    connect()

    return () => {
      isMountedRef.current = false
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current)
      }
      if (eventSourceRef.current) {
        eventSourceRef.current.close()
        eventSourceRef.current = null
      }
    }
  }, [connect])

  const disconnect = useCallback(() => {
    isMountedRef.current = false
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current)
    }
    if (eventSourceRef.current) {
      eventSourceRef.current.close()
      eventSourceRef.current = null
    }
  }, [])

  return { disconnect }
}
