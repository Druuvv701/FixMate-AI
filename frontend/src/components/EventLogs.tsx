
import { useEffect, useState } from 'react'
import {
  ScrollText,
  Search,
  RefreshCw,
  AlertTriangle
} from 'lucide-react'

interface WindowsEvent {
  timestamp: string
  event_id: number
  severity: string
  source: string
  log_name: string
}

interface EventSummary {
  total_events: number
  critical: number
  errors: number
  warnings: number
  events: WindowsEvent[]
}

export default function EventLogs() {

  const [data, setData] = useState<EventSummary | null>(null)
  const [search, setSearch] = useState('')
  const [severity, setSeverity] = useState('ALL')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [refresh, setRefresh] = useState(0)

  useEffect(() => {

    const controller = new AbortController()
    let active = true

    setLoading(true)
    setError('')
    setData(null)

    const timeout = setTimeout(() => {
      controller.abort()
    }, 35000)

    async function loadEvents() {

      try {

        const response = await fetch(
          'http://127.0.0.1:8000/api/event-logs',
          { signal: controller.signal }
        )

        if (!response.ok) {
          throw new Error('Event log API unavailable')
        }

        const result = await response.json()

        if (active) {
          setData(result)
        }

      } catch {

        if (active) {
          setError(
            'Unable to retrieve Windows event logs. Check the backend connection and permissions.'
          )
        }

      } finally {

        clearTimeout(timeout)

        if (active) {
          setLoading(false)
        }

      }
    }

    loadEvents()

    return () => {
      active = false
      controller.abort()
      clearTimeout(timeout)
    }

  }, [refresh])

  const filteredEvents = (data?.events ?? []).filter(event => {

    const query = search.toLowerCase().trim()

    const matchesSearch =
      String(event.event_id).includes(query) ||
      event.source.toLowerCase().includes(query) ||
      event.log_name.toLowerCase().includes(query)

    const matchesSeverity =
      severity === 'ALL' ||
      event.severity === severity

    return matchesSearch && matchesSeverity

  })

  return (
    <section className="panel event-logs" id="event-logs">

      <div className="event-header">

        <div>
          <h2>
            <ScrollText size={20} />
            Windows event logs
          </h2>

          <p className="muted small">
            Up to 50 recent system and application events
            from the past seven days.
          </p>
        </div>

        <button
          disabled={loading}
          onClick={() => setRefresh(previous => previous + 1)}
        >
          <RefreshCw size={16} />
          {loading ? 'Scanning...' : 'Refresh logs'}
        </button>

      </div>

      {error && (
        <div className="error-banner" role="alert">
          <AlertTriangle size={19} />
          {error}
        </div>
      )}

      {loading && (
        <p className="muted">
          Retrieving Windows event logs...
        </p>
      )}

      {data && (
        <>

          <div className="event-stats">

            <div className="event-stat">
              <span>Total retrieved</span>
              <strong>{data.total_events}</strong>
            </div>

            <div className="event-stat">
              <span>Critical</span>
              <strong className="event-critical">
                {data.critical}
              </strong>
            </div>

            <div className="event-stat">
              <span>Errors</span>
              <strong className="event-error">
                {data.errors}
              </strong>
            </div>

            <div className="event-stat">
              <span>Warnings</span>
              <strong className="event-warning">
                {data.warnings}
              </strong>
            </div>

          </div>

          <div className="event-toolbar">

            <div className="event-search">
              <Search size={17} />

              <input
                aria-label="Search event logs"
                placeholder="Search event ID or source"
                value={search}
                onChange={event => setSearch(event.target.value)}
              />
            </div>

            <select
              aria-label="Filter by severity"
              value={severity}
              onChange={event => setSeverity(event.target.value)}
            >
              <option value="ALL">All severities</option>
              <option value="CRITICAL">Critical</option>
              <option value="ERROR">Error</option>
              <option value="WARNING">Warning</option>
            </select>

          </div>

          <div className="event-table-container">

            <table className="event-table">

              <thead>
                <tr>
                  <th>Severity</th>
                  <th>Event ID</th>
                  <th>Source</th>
                  <th>Log</th>
                  <th>Timestamp</th>
                </tr>
              </thead>

              <tbody>

                {filteredEvents.map((event, index) => (

                  <tr
                    key={`${event.timestamp}-${event.event_id}-${index}`}
                  >

                    <td>
                      <span className={
                        `event-level event-${event.severity.toLowerCase()}`
                      }>
                        {event.severity}
                      </span>
                    </td>

                    <td>{event.event_id}</td>
                    <td>{event.source}</td>
                    <td>{event.log_name}</td>

                    <td>
                      {new Date(event.timestamp).toLocaleString()}
                    </td>

                  </tr>

                ))}

              </tbody>

            </table>

            {filteredEvents.length === 0 && (
              <div className="event-empty">
                No matching events found.
              </div>
            )}

          </div>

          <div className="event-footer">

            Showing {filteredEvents.length} of {data.total_events}
            {' '}retrieved events.

          </div>

        </>
      )}

    </section>
  )
}
