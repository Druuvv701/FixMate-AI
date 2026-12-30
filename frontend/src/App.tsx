
import { lazy, Suspense, useEffect, useState } from 'react'
import type { ReactNode } from 'react'
import { BrowserRouter, NavLink, Route, Routes, useLocation } from 'react-router-dom'
import {
  Activity,
  Cpu,
  MemoryStick,
  HardDrive,
  Battery,
  RefreshCw,
  ShieldCheck,
  LayoutDashboard,
  AlertTriangle,
  Monitor,
  Wifi,
  ScrollText,
  Menu,
  X
} from 'lucide-react'


import { Bot } from 'lucide-react'
import { BrainCircuit } from 'lucide-react'
import './App.css'

const EventLogs = lazy(() => import('./components/EventLogs'))
const BatteryHealth = lazy(() => import('./components/BatteryHealth'))
const AnomalyDetection = lazy(() => import('./components/AnomalyDetection'))
const AIAssistant = lazy(() => import('./components/AIAssistant'))
const StorageAnalyzer = lazy(() => import('./components/StorageAnalyzer'))
const ProcessManager = lazy(() => import('./components/ProcessManager'))
const PerformanceChart = lazy(() => import('./components/PerformanceChart'))


interface Diagnostic {
  component: string
  severity: string
  issue: string
  evidence: string
  recommendation: string
}


interface DashboardData {
  health_score: number | null
  status: string
  total_records: number
  diagnostics: Diagnostic[]

  metrics: {
    system: {
      os: string
      processor: string
      logical_cores: number
    }

    cpu: {
      usage_percent: number
      frequency_mhz: number | null
    }

    memory: {
      usage_percent: number
      total_gb: number
      available_gb: number
    }

    disk: {
      usage_percent: number
      total_gb: number
      free_gb: number
    }

    battery: {
      percentage?: number
      charging?: boolean
    }
  }
}


interface Reading {
  time: string
  cpu: number
  ram: number
}


function Workspace() {

  const [data, setData] =
    useState<DashboardData | null>(null)

  const [history, setHistory] =
    useState<Reading[]>([])

  const [error, setError] = useState('')

  const [updated, setUpdated] = useState('')

  const [refreshKey, setRefreshKey] = useState(0)

  const [loading, setLoading] = useState(true)


  // FETCH LIVE SYSTEM DATA

  useEffect(() => {

    let active = true
    let timer: ReturnType<typeof setTimeout>

    const controller = new AbortController()

    async function fetchDashboard() {

      try {

        const response = await fetch(
          'http://127.0.0.1:8000/api/dashboard',
          {
            signal: controller.signal
          }
        )

        if (!response.ok) {
          throw new Error('Backend request failed')
        }

        const result: DashboardData =
          await response.json()

        if (!active) return

        const now = new Date().toLocaleTimeString()

        setData(result)
        setUpdated(now)
        setError('')

        setHistory(previous => [
          ...previous.slice(-29),
          {
            time: now,
            cpu: result.metrics.cpu.usage_percent,
            ram: result.metrics.memory.usage_percent
          }
        ])

      } catch {

        if (active) {

          setError(
            'Cannot connect to FixMate backend. Check that FastAPI is running on port 8000.'
          )

        }

      } finally {

        if (active) {

          setLoading(false)

          timer = setTimeout(fetchDashboard, 5000)

        }

      }

    }

    fetchDashboard()

    return () => {

      active = false

      controller.abort()

      clearTimeout(timer)

    }

  }, [refreshKey])


  // SYSTEM METRIC CARDS

  const metrics = data ? [

    {
      title: 'CPU utilization',
      value: data.metrics.cpu.usage_percent,
      icon: Cpu,
      detail:
        `${data.metrics.system.logical_cores} logical cores`
    },

    {
      title: 'Memory utilization',
      value: data.metrics.memory.usage_percent,
      icon: MemoryStick,
      detail:
        `${data.metrics.memory.available_gb} GB available`
    },

    {
      title: 'Storage utilization',
      value: data.metrics.disk.usage_percent,
      icon: HardDrive,
      detail:
        `${data.metrics.disk.free_gb} GB free`
    },

    {
      title: 'Battery charge',
      value:
        data.metrics.battery.percentage ?? null,
      icon: Battery,
      detail:
        data.metrics.battery.charging === undefined
          ? 'Status unavailable'
          : data.metrics.battery.charging
            ? 'Connected to power'
            : 'Running on battery'
    }

  ] : []


  // SYSTEM STATUS COLOR

  function getStatusClass(status: string) {

    if (status === 'GOOD') {
      return 'status-good'
    }

    if (status === 'NEEDS ATTENTION') {
      return 'status-warning'
    }

    if (
      status === 'POOR' ||
      status === 'CRITICAL'
    ) {
      return 'status-critical'
    }

    return 'status-unknown'

  }


  // METRIC SEVERITY COLOR

  function getMetricClass(
    title: string,
    value: number | null
  ) {

    if (value === null) return ''

    if (title === 'Battery charge') {
      return ''
    }

    if (value >= 95) {
      return 'fill-critical'
    }

    const warningThreshold =
      title === 'Storage utilization' ? 85 : 80

    if (value >= warningThreshold) {
      return 'fill-warning'
    }

    return ''

  }



  const location = useLocation()
  const [menuOpen, setMenuOpen] = useState(false)
  const items = [
    { to: '/', label: 'Overview', icon: LayoutDashboard },
    { to: '/performance', label: 'Performance', icon: Activity },
    { to: '/diagnostics', label: 'Diagnostics', icon: ShieldCheck },
    { to: '/processes', label: 'Process manager', icon: Cpu },
    { to: '/storage', label: 'Storage analyzer', icon: HardDrive },
    { to: '/battery', label: 'Battery health', icon: Battery },
    { to: '/event-logs', label: 'Event logs', icon: ScrollText },
    { to: '/anomaly', label: 'Anomaly detection', icon: BrainCircuit },
    { to: '/assistant', label: 'AI assistant', icon: Bot },
    { to: '/device', label: 'Device information', icon: Monitor },
  ]
  const pageTitles: Record<string, string> = {
    '/': 'System overview',
    '/performance': 'Performance',
    '/diagnostics': 'Diagnostics',
    '/processes': 'Process manager',
    '/storage': 'Storage analyzer',
    '/battery': 'Battery health',
    '/event-logs': 'Windows event logs',
    '/anomaly': 'ML anomaly detection',
    '/assistant': 'AI assistant',
    '/device': 'Device information',
    '/privacy': 'Privacy policy',
    '/terms': 'Terms and conditions',
  }
  const path = location.pathname.replace(/\/+$/, '') || '/'
  const title = pageTitles[path] ?? 'Page not found'
  const dashboardPage = ['/', '/performance', '/diagnostics', '/device'].includes(path)

  useEffect(() => {
    document.title = `${title} | FixMate AI`
    window.scrollTo(0, 0)
  }, [location.pathname, title])

  const healthPanel = data ? (
    <section className="health-panel panel">
      <div>
        <span className="muted">
          System condition score
        </span>
        <div className="health-value">
          {data.health_score === null
            ? 'Unavailable'
            : `${data.health_score}/100`
          }
        </div>
        <div
          className={
            `status ${getStatusClass(data.status)}`
          }
        >
          {data.status}
        </div>
        <p className="muted small">
          Based on resource utilization
          and diagnostic rules.
        </p>
      </div>
      <div className="scan-details">
        <span>Last successful scan</span>
        <strong>{updated}</strong>
        <span>Stored telemetry records</span>
        <strong>
          {data.total_records.toLocaleString()}
        </strong>
      </div>
    </section>
  ) : null

  const metricCards = data ? (
    <section className="metrics-grid">
      {metrics.map(item => {
        const Icon = item.icon
        return (
          <article
            className="panel metric-card"
            key={item.title}
          >
            <div className="metric-heading">
              <Icon size={20} />
              <span>{item.title}</span>
            </div>
            <h2>
              {item.value === null
                ? 'Unavailable'
                : `${item.value}%`
              }
            </h2>
            {item.value !== null && (
              <div className="progress-track">
                <div
                  className={
                    `progress-fill ${
                      getMetricClass(
                        item.title,
                        item.value
                      )
                    }`
                  }
                  style={{
                    width:
                      `${Math.min(
                        100,
                        Math.max(0, item.value)
                      )}%`
                  }}
                />
              </div>
            )}
            <p className="muted small">
              {item.detail}
            </p>
          </article>
        )
      })}
    </section>
  ) : null

  const performanceChart = (
    <Suspense fallback={<section className="panel" role="status">Loading chart...</section>}>
      <PerformanceChart history={history} />
    </Suspense>
  )

  const diagnosticPanel = data ? (
    <section className="panel">
      <h2>Diagnostic results</h2>
      <div className="diagnostics-list">
        {data.diagnostics.length === 0 && <p className="muted small">No diagnostic results returned.</p>}
        {data.diagnostics.map(item => (
          <article
            className="diagnostic-row"
            key={`${item.component}-${item.issue}`}
          >
            <div className="diagnostic-text">
              <h3>{item.issue}</h3>
              <p>{item.evidence}</p>
              <p>{item.recommendation}</p>
            </div>
            <span
              className={
                `severity ${item.severity.toLowerCase()}`
              }
            >
              {item.severity}
            </span>
          </article>
        ))}
      </div>
    </section>
  ) : null

  const devicePanel = data ? (
    <section className="panel">
      <h2>Device information</h2>
      <div className="device-details">
        <span>Operating system</span>
        <strong>
          {data.metrics.system.os}
        </strong>
        <span>Processor</span>
        <strong>
          {data.metrics.system.processor ||
            'Unavailable'
          }
        </strong>
        <span>Logical CPU cores</span>
        <strong>
          {data.metrics.system.logical_cores}
        </strong>
        <span>Total memory</span>
        <strong>
          {data.metrics.memory.total_gb} GB
        </strong>
        <span>Total system drive storage</span>
        <strong>
          {data.metrics.disk.total_gb} GB
        </strong>
      </div>
    </section>
  ) : null

  function refresh() {
    setLoading(true)
    setRefreshKey(previous => previous + 1)
  }

  const dashboardContent = (content: ReactNode) => (
    <>
      {error && (
        <div role="alert" className="error-banner">
          <AlertTriangle size={19} />
          <span>{error}{data && ' Displaying last available readings.'}</span>
        </div>
      )}
      {!data && !error && (
        <div className="panel" role="status">Collecting system information...</div>
      )}
      {data && content}
    </>
  )

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="sidebar-top">
          <NavLink to="/" className="brand" onClick={() => setMenuOpen(false)}>
            <div className="brand-icon"><Activity size={23} /></div>
            <div>
              <strong>FixMate AI</strong>
              <span>System Diagnostics</span>
            </div>
          </NavLink>
          <button
            className="mobile-menu"
            type="button"
            aria-label={menuOpen ? 'Close navigation' : 'Open navigation'}
            aria-expanded={menuOpen}
            aria-controls="workspace-navigation"
            onClick={() => setMenuOpen(open => !open)}
          >
            {menuOpen ? <X size={20} /> : <Menu size={20} />}
          </button>
        </div>
        <div className={`sidebar-navigation ${menuOpen ? 'is-open' : ''}`} id="workspace-navigation">
          <div className="nav-label">WORKSPACE</div>
          <nav aria-label="Main navigation">
            {items.map(({ to, label, icon: Icon }) => (
              <NavLink
                key={to}
                to={to}
                end
                className={({ isActive }) => isActive ? 'nav-active' : undefined}
                onClick={() => setMenuOpen(false)}
              >
                <Icon size={19} aria-hidden="true" />
                {label}
              </NavLink>
            ))}
          </nav>
        </div>
        <div className={`sidebar-footer ${error ? 'offline' : ''}`} role="status">
          <Wifi size={17} aria-hidden="true" />
          <span>{loading ? 'Connecting' : error ? 'Disconnected' : 'Local connection'}</span>
        </div>
      </aside>

      <main className="main-content">
        {dashboardPage ? (
          <header className="page-header">
            <div>
              <h1>{title}</h1>
              <p>{path === '/' ? 'Monitor your device and investigate performance issues.'
                : path === '/performance' ? 'Track CPU and memory usage during this session.'
                : path === '/diagnostics' ? 'Review findings from the system diagnostic rules.'
                : 'View hardware and operating system information.'}</p>
            </div>
            <button type="button" disabled={loading} onClick={refresh}>
              <RefreshCw size={17} aria-hidden="true" />
              {loading ? 'Scanning...' : 'Refresh scan'}
            </button>
          </header>
        ) : (
          <h1 className="visually-hidden">{title}</h1>
        )}

        <Suspense fallback={<div className="panel" role="status">Loading page...</div>}>
        <Routes>
          <Route path="/" element={dashboardContent(
            <>
              {healthPanel}
              {metricCards}
              {performanceChart}
              <div className="overview-actions">
                <NavLink to="/diagnostics">View diagnostic results</NavLink>
                <NavLink to="/performance">View performance</NavLink>
              </div>
            </>
          )} />
          <Route path="/performance" element={dashboardContent(
            <>{metricCards}{performanceChart}</>
          )} />
          <Route path="/diagnostics" element={dashboardContent(diagnosticPanel)} />
          <Route path="/device" element={dashboardContent(devicePanel)} />
          <Route path="/event-logs" element={<EventLogs />} />
          <Route path="/battery" element={<BatteryHealth />} />
          <Route path="/anomaly" element={<AnomalyDetection />} />
          <Route path="/assistant" element={<AIAssistant />} />
          <Route path="/storage" element={<StorageAnalyzer />} />
          <Route path="/processes" element={<ProcessManager />} />
          <Route path="/privacy" element={<PrivacyPage />} />
          <Route path="/terms" element={<TermsPage />} />
          <Route path="*" element={
            <section className="panel legal-page">
              <h2>Page not found</h2>
              <p>This page does not exist.</p>
              <NavLink to="/">Return to overview</NavLink>
            </section>
          } />
        </Routes>
        </Suspense>

        <footer className="main-footer">
          <span>FixMate AI · Local development</span>
          <div className="footer-links">
            <NavLink to="/privacy">Privacy policy</NavLink>
            <NavLink to="/terms">Terms and conditions</NavLink>
          </div>
        </footer>
      </main>
    </div>
  )
}

function PrivacyPage() {
  return (
    <article className="panel legal-page">
      <h2>Privacy policy</h2>
      <p className="legal-draft">Local development draft. Review and update before public release.</p>
      <h3>Device information</h3>
      <p>FixMate AI requests device information from the Python backend running on the local computer. This can include CPU, memory, storage, battery, process information and Windows event records. Storage scans can expose filenames and paths in the interface.</p>
      <h3>Local storage</h3>
      <p>The telemetry collector stores system measurements locally for monitoring and model training. These records are not automatically removed by closing the browser.</p>
      <h3>AI assistant</h3>
      <p>Assistant questions and diagnostic context are processed through the configured local Ollama model when available. Do not include passwords, access tokens or other sensitive information in questions.</p>
      <h3>Sharing and deployment</h3>
      <p>Avoid sharing diagnostic output that contains private device information or filenames. This notice describes the intended local development setup, not a public hosted service. Public hosting, external services, data retention and contact details must be reviewed and documented before launch.</p>
    </article>
  )
}

function TermsPage() {
  return (
    <article className="panel legal-page">
      <h2>Terms and conditions</h2>
      <p className="legal-draft">Local development draft. Review and update before public release.</p>
      <h3>Purpose</h3>
      <p>FixMate AI is a system diagnostics prototype that provides monitoring, diagnostic suggestions and machine learning analysis.</p>
      <h3>Limitations</h3>
      <p>System condition scores are rule-based estimates. Battery health depends on reported capacity data. Anomaly predictions describe differences from learned patterns and do not prove hardware failure or malware. AI responses can be incomplete or incorrect.</p>
      <h3>Responsible use</h3>
      <p>Use FixMate AI only on devices you own or are authorized to monitor. Review recommendations before taking action. Back up important files and avoid changing system settings or deleting files based solely on a suggestion.</p>
      <h3>Development status</h3>
      <p>This prototype is intended for local development and demonstration. Public release requires a deployment review and finalized terms appropriate to the actual service.</p>
    </article>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <Workspace />
    </BrowserRouter>
  )
}
