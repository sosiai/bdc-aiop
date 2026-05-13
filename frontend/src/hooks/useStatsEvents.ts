/**
 * SSE Hook for subscribing to statistics panel updates
 */
import { useCallback, useEffect, useRef } from "react"
import { useDistrictStore } from "@/hooks/useDistrictStore"

export interface StatsUpdateEvent {
  event?: "stats_update"
  event_type?: "stats_update"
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

function parseStatsUpdateEvent(event: MessageEvent): StatsUpdateEvent | null {
  try {
    const data: StatsUpdateEvent = JSON.parse(event.data)
    if (data.event === "stats_update" || data.event_type === "stats_update") {
      return data
    }
  } catch {
    // Ignore parse errors
  }
  return null
}

export function useStatsEvents({ onMessage, onError }: UseStatsEventsOptions) {
  const eventSourceRef = useRef<EventSource | null>(null)
  const reconnectTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null)
  const isMountedRef = useRef(true)

  const connect = useCallback(() => {
    if (!isMountedRef.current) return

    const baseUrl = import.meta.env.VITE_API_BASE_URL || "/api"
    const divisionId = useDistrictStore.getState().selectedDivisionId
    const url = divisionId
      ? `${baseUrl}/v1/dg/events/stream?division_id=${divisionId}`
      : `${baseUrl}/v1/dg/events/stream`

    try {
      const eventSource = new EventSource(url)
      eventSourceRef.current = eventSource

      const handleMessage = (event: MessageEvent) => {
        if (!isMountedRef.current) return
        const data = parseStatsUpdateEvent(event)
        if (data) onMessage?.(data)
      }

      eventSource.addEventListener("stats_update", handleMessage)
      eventSource.onmessage = handleMessage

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
