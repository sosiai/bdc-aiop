/**
 * SSE Hook for subscribing to task progress updates
 */
import { useEffect, useRef, useCallback } from "react"

export interface TaskProgressEvent {
  event_type: "task_progress"
  task_id: number
  progress: number
  completed_count: number
  failed_count: number
  total_count: number
  status: string
  timestamp: string
}

interface UseTaskEventsOptions {
  taskId: string | number
  onMessage?: (event: TaskProgressEvent) => void
  onError?: (error: Event) => void
}

const RECONNECT_DELAY_MS = 5_000

export function useTaskEvents({ taskId, onMessage, onError }: UseTaskEventsOptions) {
  const eventSourceRef = useRef<EventSource | null>(null)
  const reconnectTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null)
  const isMountedRef = useRef(true)

  const connect = useCallback(() => {
    if (!isMountedRef.current) return

    const baseUrl = import.meta.env.VITE_API_BASE_URL || "/api"
    const url = `${baseUrl}/v1/events/tasks/${taskId}`

    try {
      const eventSource = new EventSource(url)
      eventSourceRef.current = eventSource

      eventSource.onmessage = (event: MessageEvent) => {
        if (!isMountedRef.current) return
        try {
          const data: TaskProgressEvent = JSON.parse(event.data)
          if (data.event_type === "task_progress") {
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
  }, [taskId, onMessage, onError])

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
