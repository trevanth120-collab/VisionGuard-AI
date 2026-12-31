
import { useEffect, useState, useRef } from 'react'
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer
} from 'recharts'
import './App.css'

// LOCAL API: Camera and live video
const LOCAL_API_URL = 'http://127.0.0.1:8000'

// CLOUD API: TiDB analytics and event history
const CLOUD_API_URL = '/api'

function App() {

  // =====================================
  // AUTHENTICATION STATES
  // =====================================

  const [authChecked, setAuthChecked] = useState(false)
  const [isAuthenticated, setIsAuthenticated] = useState(false)
  const [loginUsername, setLoginUsername] = useState('')
  const [loginPassword, setLoginPassword] = useState('')
  const [loginError, setLoginError] = useState('')
  const [loginLoading, setLoginLoading] = useState(false)

  // =====================================
  // DASHBOARD STATES
  // =====================================

  const [analytics, setAnalytics] = useState(null)
  const [events, setEvents] = useState([])
  const [isOnline, setIsOnline] = useState(false)
  const [error, setError] = useState('')

  // Navigation
  const [activeSection, setActiveSection] = useState('overview')

  // Pagination
  const [currentPage, setCurrentPage] = useState(1)
  const [totalPages, setTotalPages] = useState(1)

  // Filters
  const [trackingFilter, setTrackingFilter] = useState('')
  const [eventTypeFilter, setEventTypeFilter] = useState('')

  const [appliedFilters, setAppliedFilters] = useState({
    tracking_id: '',
    event_type: ''
  })

  // Camera states
  const [selectedCamera, setSelectedCamera] = useState('0')
  const [cameraStatus, setCameraStatus] = useState('stopped')
  const [cameraStream, setCameraStream] = useState(false)
  const [cameraLoading, setCameraLoading] = useState(false)

  // Settings
  const [autoRefresh, setAutoRefresh] = useState(
    () => JSON.parse(localStorage.getItem('autoRefresh') ?? 'true')
  )

  const [refreshInterval, setRefreshInterval] = useState(
    () => Number(localStorage.getItem('refreshInterval') ?? 10000)
  )

  const [alertDuration, setAlertDuration] = useState(
    () => Number(localStorage.getItem('alertDuration') ?? 5000)
  )

  const [soundEnabled, setSoundEnabled] = useState(
    () => JSON.parse(localStorage.getItem('soundEnabled') ?? 'true')
  )

  // Intrusion alerts
  const [activeAlert, setActiveAlert] = useState(null)
  const latestEventIdRef = useRef(null)
  const audioContextRef = useRef(null)

  // =====================================
  // CHECK EXISTING LOGIN SESSION
  // =====================================

  useEffect(() => {
    let isMounted = true

    async function checkSession() {
      try {
        const response = await fetch('/api/me', {
          credentials: 'same-origin'
        })

        if (isMounted) {
          setIsAuthenticated(response.ok)
        }

      } catch (error) {
        if (isMounted) {
          setIsAuthenticated(false)
        }

      } finally {
        if (isMounted) {
          setAuthChecked(true)
        }
      }
    }

    checkSession()

    return () => {
      isMounted = false
    }
  }, [])

  // =====================================
  // LOGIN
  // =====================================

  async function handleLogin(e) {
    e.preventDefault()

    if (loginLoading) return

    setLoginLoading(true)
    setLoginError('')

    try {
      const response = await fetch('/api/login', {
        method: 'POST',
        credentials: 'same-origin',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          username: loginUsername,
          password: loginPassword
        })
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.error || 'Invalid username or password')
      }

      setIsAuthenticated(true)
      setLoginPassword('')
      setLoginError('')

    } catch (err) {
      setLoginError(err.message || 'Login failed. Please try again.')

    } finally {
      setLoginLoading(false)
    }
  }

  // =====================================
  // LOGOUT
  // =====================================

  async function handleLogout() {
    try {
      const response = await fetch('/api/logout', {
        method: 'POST',
        credentials: 'same-origin'
      })

      if (!response.ok) {
        throw new Error('Logout failed')
      }

      // Stop local camera if it is running
      if (cameraStream) {
        try {
          await fetch(`${LOCAL_API_URL}/stop_camera`, {
            method: 'POST'
          })
        } catch (error) {
          console.error('Camera stop error:', error)
        }
      }

      setIsAuthenticated(false)
      setAnalytics(null)
      setEvents([])
      setIsOnline(false)
      setError('')
      setCameraStream(false)
      setCameraStatus('stopped')
      setActiveAlert(null)
      setLoginUsername('')
      setLoginPassword('')
      setLoginError('')

    } catch (err) {
      alert(err.message)
    }
  }

  // =====================================
  // NAVIGATION
  // =====================================

  function navigateTo(section) {
    setActiveSection(section)

    document.getElementById(section)?.scrollIntoView({
      behavior: 'smooth'
    })
  }

  // =====================================
  // PLAY INTRUSION NOTIFICATION SOUND
  // =====================================

  function playNotificationSound() {
    try {
      const AudioContext =
        window.AudioContext || window.webkitAudioContext

      if (!AudioContext) {
        console.log('Web Audio API is not supported.')
        return
      }

      if (!audioContextRef.current) {
        audioContextRef.current = new AudioContext()
      }

      const audioContext = audioContextRef.current

      if (audioContext.state === 'suspended') {
        audioContext.resume()
      }

      const oscillator = audioContext.createOscillator()
      const gain = audioContext.createGain()

      oscillator.connect(gain)
      gain.connect(audioContext.destination)

      oscillator.type = 'sine'
      oscillator.frequency.value = 880

      gain.gain.setValueAtTime(
        0.3,
        audioContext.currentTime
      )

      gain.gain.exponentialRampToValueAtTime(
        0.001,
        audioContext.currentTime + 0.5
      )

      oscillator.start()
      oscillator.stop(audioContext.currentTime + 0.5)

    } catch (error) {
      console.log('Sound notification error:', error)
    }
  }

  // =====================================
  // ENABLE / DISABLE SOUND
  // =====================================

  function handleSoundToggle(enabled) {
    setSoundEnabled(enabled)

    if (enabled) {
      const AudioContext =
        window.AudioContext || window.webkitAudioContext

      if (AudioContext && !audioContextRef.current) {
        audioContextRef.current = new AudioContext()
      }

      if (audioContextRef.current?.state === 'suspended') {
        audioContextRef.current.resume()
      }
    }
  }

  // =====================================
  // START CAMERA - LOCAL API
  // =====================================

  async function startCamera() {
    if (cameraLoading) return

    setCameraLoading(true)
    setCameraStatus('connecting')

    try {
      const response = await fetch(
        `${LOCAL_API_URL}/start_camera/${selectedCamera}`,
        { method: 'POST' }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Camera failed to start')
      }

      setCameraStream(true)
      setCameraStatus('running')

    } catch (err) {
      setCameraStatus('error')
      setCameraStream(false)
      alert(err.message)

    } finally {
      setCameraLoading(false)
    }
  }

  // =====================================
  // STOP CAMERA - LOCAL API
  // =====================================

  async function stopCamera() {
    if (cameraLoading) return

    setCameraLoading(true)

    try {
      setCameraStream(false)

      const response = await fetch(
        `${LOCAL_API_URL}/stop_camera`,
        { method: 'POST' }
      )

      if (!response.ok) {
        throw new Error('Could not stop camera')
      }

      setCameraStatus('stopped')

    } catch (err) {
      setCameraStatus('error')
      alert(err.message)

    } finally {
      setCameraLoading(false)
    }
  }

  // =====================================
  // SAVE SETTINGS IN BROWSER
  // =====================================

  useEffect(() => {
    localStorage.setItem('autoRefresh', JSON.stringify(autoRefresh))
    localStorage.setItem('refreshInterval', String(refreshInterval))
    localStorage.setItem('alertDuration', String(alertDuration))
    localStorage.setItem('soundEnabled', JSON.stringify(soundEnabled))
  }, [
    autoRefresh,
    refreshInterval,
    alertDuration,
    soundEnabled
  ])

  // =====================================
  // FETCH DASHBOARD DATA - CLOUD API
  // =====================================

  useEffect(() => {

    // Do not fetch dashboard data before login
    if (!isAuthenticated) {
      return
    }

    let isMounted = true

    async function fetchDashboardData() {
      try {
        const params = new URLSearchParams({
          page: String(currentPage),
          limit: '5'
        })

        if (appliedFilters.tracking_id) {
          params.append(
            'tracking_id',
            appliedFilters.tracking_id
          )
        }

        if (appliedFilters.event_type) {
          params.append(
            'event_type',
            appliedFilters.event_type
          )
        }

        const [
          analyticsResponse,
          eventsResponse
        ] = await Promise.all([
          fetch(`${CLOUD_API_URL}/analytics`, {
            credentials: 'same-origin'
          }),
          fetch(`${CLOUD_API_URL}/events?${params.toString()}`, {
            credentials: 'same-origin'
          })
        ])

        if (!analyticsResponse.ok || !eventsResponse.ok) {
          throw new Error('Failed to fetch cloud dashboard data')
        }

        const [
          analyticsData,
          eventsData
        ] = await Promise.all([
          analyticsResponse.json(),
          eventsResponse.json()
        ])

        if (!isMounted) return

        setAnalytics(analyticsData)
        setEvents(eventsData.events || [])
        setTotalPages(eventsData.total_pages || 1)

        // DETECT NEW INTRUSION EVENTS
        if (eventsData.events?.length > 0) {
          const latestEvent = eventsData.events[0]

          if (latestEventIdRef.current === null) {
            latestEventIdRef.current = latestEvent.id

          } else if (latestEvent.id > latestEventIdRef.current) {
            latestEventIdRef.current = latestEvent.id

            setActiveAlert(latestEvent)

            if (soundEnabled) {
              playNotificationSound()
            }

            setTimeout(() => {
              if (isMounted) {
                setActiveAlert(null)
              }
            }, alertDuration)
          }
        }

        setIsOnline(true)
        setError('')

      } catch (err) {
        if (!isMounted) return

        setIsOnline(false)
        setError(err.message)
      }
    }

    fetchDashboardData()

    let interval

    if (autoRefresh) {
      interval = setInterval(
        fetchDashboardData,
        refreshInterval
      )
    }

    return () => {
      isMounted = false

      if (interval) {
        clearInterval(interval)
      }
    }

  }, [
    isAuthenticated,
    currentPage,
    appliedFilters,
    autoRefresh,
    refreshInterval,
    alertDuration,
    soundEnabled
  ])

  // =====================================
  // ANALYTICS
  // =====================================

  const today = new Date().toLocaleDateString('en-CA')

  const chartData = Object.entries(
    analytics?.daily_statistics ?? {}
  ).map(([date, count]) => ({
    date,
    intrusions: count
  }))

  const todayIntrusions =
    analytics?.daily_statistics?.[today] ?? 0

  // =====================================
  // AUTHENTICATION LOADING SCREEN
  // =====================================

  if (!authChecked) {
    return (
      <div style={loginStyles.page}>
        <div style={loginStyles.card}>
          <div style={loginStyles.logo}>🛡️</div>
          <h1 style={loginStyles.title}>VisionGuard AI</h1>
          <p style={loginStyles.subtitle}>
            Verifying secure session...
          </p>
          <div style={loginStyles.loader}></div>
        </div>
      </div>
    )
  }

  // =====================================
  // LOGIN SCREEN
  // =====================================

  if (!isAuthenticated) {
    return (
      <div style={loginStyles.page}>
        <div style={loginStyles.card}>

          <div style={loginStyles.logo}>🛡️</div>

          <h1 style={loginStyles.title}>
            VisionGuard AI
          </h1>

          <p style={loginStyles.subtitle}>
            Smart Surveillance & Security Monitoring
          </p>

          <div style={loginStyles.divider}></div>

          <h2 style={loginStyles.heading}>
            Secure Dashboard Login
          </h2>

          <p style={loginStyles.description}>
            Sign in to access your surveillance dashboard.
          </p>

          <form onSubmit={handleLogin}>

            <label style={loginStyles.label}>
              Username
            </label>

            <input
              type="text"
              value={loginUsername}
              onChange={(e) => setLoginUsername(e.target.value)}
              placeholder="Enter username"
              autoComplete="username"
              required
              style={loginStyles.input}
            />

            <label style={loginStyles.label}>
              Password
            </label>

            <input
              type="password"
              value={loginPassword}
              onChange={(e) => setLoginPassword(e.target.value)}
              placeholder="Enter password"
              autoComplete="current-password"
              required
              style={loginStyles.input}
            />

            {loginError && (
              <p style={loginStyles.error}>
                {loginError}
              </p>
            )}

            <button
              type="submit"
              disabled={loginLoading}
              style={{
                ...loginStyles.loginButton,
                opacity: loginLoading ? 0.7 : 1,
                cursor: loginLoading ? 'wait' : 'pointer'
              }}
            >
              {loginLoading ? 'Authenticating...' : 'Sign In Securely'}
            </button>

          </form>

          <p style={loginStyles.security}>
            🔒 Protected access · Secure session authentication
          </p>

        </div>
      </div>
    )
  }

  // =====================================
  // DASHBOARD UI
  // =====================================

  return (
    <div className="app">

      {/* SIDEBAR */}
      <aside className="sidebar">
        <h2>🛡️ VisionGuard AI</h2>

        <nav>
          <button
            className={activeSection === 'overview' ? 'active' : ''}
            onClick={() => navigateTo('overview')}
          >
            Dashboard
          </button>

          <button
            className={activeSection === 'events' ? 'active' : ''}
            onClick={() => navigateTo('events')}
          >
            Intrusion Events
          </button>

          <button
            className={activeSection === 'analytics' ? 'active' : ''}
            onClick={() => navigateTo('analytics')}
          >
            Analytics
          </button>

          <button
            className={activeSection === 'camera' ? 'active' : ''}
            onClick={() => navigateTo('camera')}
          >
            Camera Monitoring
          </button>

          <button
            className={activeSection === 'settings' ? 'active' : ''}
            onClick={() => navigateTo('settings')}
          >
            Settings
          </button>
        </nav>

        <button
          type="button"
          onClick={handleLogout}
          style={loginStyles.logoutButton}
        >
          Sign Out
        </button>

        <div className="sidebar-footer">
          AI Surveillance System
        </div>
      </aside>

      {/* MAIN CONTENT */}
      <main className="main-content">

        {/* HEADER */}
        <header className="topbar">
          <div>
            <h1>Security Dashboard</h1>
            <p>Welcome to VisionGuard AI monitoring system</p>
          </div>

          <div className="status">
            <span className="status-dot"></span>
            {isOnline ? 'System Online' : 'System Offline'}
          </div>
        </header>

        {error && (
          <p style={{
            color: '#fb7185',
            marginBottom: '20px'
          }}>
            Cloud API Error: {error}
          </p>
        )}

        {/* LIVE INTRUSION ALERT */}
        {activeAlert && (
          <div className="intrusion-alert">
            <div className="alert-icon">🚨</div>

            <div>
              <h3>INTRUSION DETECTED!</h3>
              <p>Tracking ID: {activeAlert.Tracking_ID}</p>
              <p>Event: {activeAlert.Event_Type}</p>
              <p>Time: {activeAlert.Time}</p>
            </div>
          </div>
        )}

        {/* OVERVIEW */}
        <section className="overview" id="overview">
          <h2>Overview</h2>

          <div className="stats-grid">
            <div className="stat-card">
              <p>Total Intrusion Events</p>
              <h2>{analytics?.total_events ?? '...'}</h2>
              <span>Recorded events</span>
            </div>

            <div className="stat-card">
              <p>Unique Tracking IDs</p>
              <h2>{analytics?.unique_tracking_ids ?? '...'}</h2>
              <span>Distinct tracking IDs</span>
            </div>

            <div className="stat-card">
              <p>Today's Intrusions</p>
              <h2>{analytics ? todayIntrusions : '...'}</h2>
              <span>Events recorded today</span>
            </div>

            <div className="stat-card">
              <p>System Status</p>
              <h2 className={isOnline ? 'online' : ''}>
                {isOnline ? 'Online' : 'Offline'}
              </h2>
              <span>Cloud API connection status</span>
            </div>
          </div>
        </section>

        {/* CAMERA MONITORING */}
        <section className="camera-section" id="camera">
          <div className="section-heading">
            <h2>Live Camera Monitoring</h2>

            <span className={
              cameraStatus === 'running' ? 'online' : ''
            }>
              {cameraStatus.toUpperCase()}
            </span>
          </div>

          <div className="filter-controls">
            <select
              value={selectedCamera}
              onChange={(e) => setSelectedCamera(e.target.value)}
              disabled={
                cameraStatus === 'running' ||
                cameraLoading
              }
            >
              <option value="0">Laptop Camera</option>
              <option value="1">Android Camera (DroidCam)</option>
            </select>

            <button
              onClick={startCamera}
              disabled={
                cameraStatus === 'running' ||
                cameraLoading
              }
            >
              {cameraLoading && cameraStatus === 'connecting'
                ? 'Connecting...'
                : 'Start Camera'}
            </button>

            <button
              className="reset-button"
              onClick={stopCamera}
              disabled={
                cameraStatus !== 'running' ||
                cameraLoading
              }
            >
              Stop Camera
            </button>
          </div>

          <div className="camera-container">
            {cameraStream ? (
              <img
                src={`${LOCAL_API_URL}/video_feed`}
                alt="Live YOLO camera feed"
              />
            ) : (
              <p>
                {cameraStatus === 'connecting'
                  ? 'Connecting to camera...'
                  : cameraStatus === 'error'
                    ? 'Camera connection failed.'
                    : 'Camera is stopped. Select a camera and click Start Camera.'}
              </p>
            )}
          </div>
        </section>

        {/* DAILY ANALYTICS */}
        <section className="chart-section" id="analytics">
          <div className="section-heading">
            <h2>Daily Intrusion Analytics</h2>
            <span>TiDB Cloud activity</span>
          </div>

          <div className="chart-container">
            {chartData.length > 0 ? (
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={chartData}>
                  <CartesianGrid
                    strokeDasharray="3 3"
                    stroke="#263244"
                  />

                  <XAxis
                    dataKey="date"
                    stroke="#94a3b8"
                  />

                  <YAxis
                    stroke="#94a3b8"
                    allowDecimals={false}
                  />

                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#151f30',
                      border: '1px solid #263244',
                      borderRadius: '8px',
                      color: '#ffffff'
                    }}
                  />

                  <Bar
                    dataKey="intrusions"
                    fill="#38bdf8"
                    radius={[6, 6, 0, 0]}
                  />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <p>No daily intrusion data available.</p>
            )}
          </div>
        </section>

        {/* EVENT HISTORY */}
        <section className="events-section" id="events">
          <div className="section-heading">
            <h2>Recent Intrusion Events</h2>
            <span>Latest cloud activity</span>
          </div>

          {/* FILTERS */}
          <div className="filter-controls">
            <input
              type="number"
              placeholder="Enter Tracking ID"
              value={trackingFilter}
              onChange={(e) => setTrackingFilter(e.target.value)}
              min="1"
            />

            <select
              value={eventTypeFilter}
              onChange={(e) => setEventTypeFilter(e.target.value)}
            >
              <option value="">All Event Types</option>
              <option value="INTRUSION">INTRUSION</option>
            </select>

            <button
              onClick={() => {
                setCurrentPage(1)

                setAppliedFilters({
                  tracking_id: trackingFilter,
                  event_type: eventTypeFilter
                })
              }}
            >
              Apply Filters
            </button>

            <button
              className="reset-button"
              onClick={() => {
                setTrackingFilter('')
                setEventTypeFilter('')
                setCurrentPage(1)

                setAppliedFilters({
                  tracking_id: '',
                  event_type: ''
                })
              }}
            >
              Reset
            </button>
          </div>

          {/* EVENTS TABLE WITH CLOUDINARY SNAPSHOTS */}
          <div className="table-container">
            <table>
              <thead>
                <tr>
                  <th>Event ID</th>
                  <th>Date</th>
                  <th>Time</th>
                  <th>Tracking ID</th>
                  <th>Event Type</th>
                  <th>Snapshot</th>
                </tr>
              </thead>

              <tbody>
                {events.length > 0 ? (
                  events.map((event) => (
                    <tr key={event.id}>
                      <td>#{event.id}</td>
                      <td>{event.Date}</td>
                      <td>{event.Time}</td>
                      <td>{event.Tracking_ID}</td>

                      <td>
                        <span className="event-badge">
                          {event.Event_Type}
                        </span>
                      </td>

                      <td>
                        {event.Snapshot_URL ? (
                          <a
                            href={event.Snapshot_URL}
                            target="_blank"
                            rel="noreferrer"
                            title="Open full-size Cloudinary snapshot"
                          >
                            <img
                              src={event.Snapshot_URL}
                              alt={`Intrusion snapshot for tracking ID ${event.Tracking_ID}`}
                              className="snapshot-thumbnail"
                            />
                          </a>
                        ) : (
                          <span className="no-snapshot">
                            No snapshot
                          </span>
                        )}
                      </td>
                    </tr>
                  ))
                ) : (
                  <tr>
                    <td colSpan="6">
                      {analytics
                        ? 'No intrusion events found.'
                        : 'Loading events...'}
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>

          {/* PAGINATION */}
          <div className="pagination">
            <button
              disabled={currentPage <= 1}
              onClick={() => setCurrentPage(currentPage - 1)}
            >
              Previous
            </button>

            <span>
              Page {currentPage} of {totalPages}
            </span>

            <button
              disabled={currentPage >= totalPages}
              onClick={() => setCurrentPage(currentPage + 1)}
            >
              Next
            </button>
          </div>
        </section>

        {/* SETTINGS */}
        <section className="settings-section" id="settings">
          <div className="section-heading">
            <h2>System Settings</h2>
            <span>Configure your dashboard</span>
          </div>

          <div className="settings-container">

            {/* AUTO REFRESH */}
            <div className="setting-card">
              <div>
                <h3>Automatic Dashboard Refresh</h3>
                <p>Automatically update analytics and intrusion events.</p>
              </div>

              <label className="setting-control">
                <input
                  type="checkbox"
                  checked={autoRefresh}
                  onChange={(e) => setAutoRefresh(e.target.checked)}
                />
                <span>{autoRefresh ? 'Enabled' : 'Disabled'}</span>
              </label>
            </div>

            {/* REFRESH INTERVAL */}
            <div className="setting-card">
              <div>
                <h3>Refresh Interval</h3>
                <p>Choose how frequently dashboard data is updated.</p>
              </div>

              <select
                value={refreshInterval}
                onChange={(e) => setRefreshInterval(Number(e.target.value))}
                disabled={!autoRefresh}
              >
                <option value={5000}>5 seconds</option>
                <option value={10000}>10 seconds</option>
                <option value={30000}>30 seconds</option>
              </select>
            </div>

            {/* ALERT DURATION */}
            <div className="setting-card">
              <div>
                <h3>Intrusion Alert Duration</h3>
                <p>Choose how long an intrusion alert remains visible.</p>
              </div>

              <select
                value={alertDuration}
                onChange={(e) => setAlertDuration(Number(e.target.value))}
              >
                <option value={3000}>3 seconds</option>
                <option value={5000}>5 seconds</option>
                <option value={10000}>10 seconds</option>
              </select>
            </div>

            {/* SOUND SETTINGS */}
            <div className="setting-card">
              <div>
                <h3>Intrusion Sound Notifications</h3>
                <p>Play an alert sound when a new intrusion is detected.</p>
              </div>

              <label className="setting-control">
                <input
                  type="checkbox"
                  checked={soundEnabled}
                  onChange={(e) => handleSoundToggle(e.target.checked)}
                />
                <span>{soundEnabled ? 'Enabled' : 'Disabled'}</span>
              </label>

              <button
                type="button"
                onClick={playNotificationSound}
                disabled={!soundEnabled}
              >
                Test Sound
              </button>
            </div>

            {/* BACKEND STATUS */}
            <div className="setting-card">
              <div>
                <h3>Cloud Backend Connection</h3>
                <p>FastAPI cloud server connection status.</p>
              </div>

              <span className={isOnline ? 'online' : ''}>
                {isOnline ? 'Connected' : 'Disconnected'}
              </span>
            </div>

            {/* CAMERA STATUS */}
            <div className="setting-card">
              <div>
                <h3>Camera Status</h3>
                <p>Current local camera monitoring status.</p>
              </div>

              <span className={cameraStatus === 'running' ? 'online' : ''}>
                {cameraStatus.toUpperCase()}
              </span>
            </div>

          </div>
        </section>

        <footer>
          VisionGuard AI © 2026 | Smart Surveillance System
        </footer>

      </main>
    </div>
  )
}

// =====================================
// LOGIN SCREEN STYLES
// =====================================

const loginStyles = {
  page: {
    minHeight: '100vh',
    display: 'flex',
    justifyContent: 'center',
    alignItems: 'center',
    background: 'linear-gradient(135deg, #07111f, #101d32, #07111f)',
    padding: '20px',
    fontFamily: 'Arial, sans-serif'
  },

  card: {
    width: '100%',
    maxWidth: '420px',
    padding: '38px 32px',
    background: '#111d2e',
    border: '1px solid #263b55',
    borderRadius: '18px',
    boxShadow: '0 20px 60px rgba(0,0,0,0.4)',
    color: '#ffffff',
    textAlign: 'center'
  },

  logo: {
    fontSize: '48px',
    marginBottom: '12px'
  },

  title: {
    fontSize: '28px',
    margin: '0 0 10px',
    color: '#f1f5f9'
  },

  subtitle: {
    color: '#94a3b8',
    fontSize: '13px',
    lineHeight: 1.6
  },

  divider: {
    height: '1px',
    background: '#263b55',
    margin: '25px 0'
  },

  heading: {
    fontSize: '20px',
    marginBottom: '8px'
  },

  description: {
    color: '#94a3b8',
    fontSize: '13px',
    marginBottom: '25px'
  },

  label: {
    display: 'block',
    textAlign: 'left',
    color: '#cbd5e1',
    fontSize: '13px',
    marginBottom: '8px',
    marginTop: '16px'
  },

  input: {
    width: '100%',
    boxSizing: 'border-box',
    padding: '13px',
    borderRadius: '8px',
    border: '1px solid #34465f',
    background: '#0b1524',
    color: '#ffffff',
    fontSize: '14px',
    outline: 'none'
  },

  error: {
    color: '#fb7185',
    background: 'rgba(251,113,133,0.1)',
    padding: '10px',
    borderRadius: '7px',
    fontSize: '13px',
    marginTop: '16px'
  },

  loginButton: {
    width: '100%',
    marginTop: '25px',
    padding: '14px',
    background: '#0284c7',
    color: '#ffffff',
    border: 'none',
    borderRadius: '8px',
    fontSize: '15px',
    fontWeight: 'bold'
  },

  security: {
    color: '#64748b',
    fontSize: '11px',
    marginTop: '25px'
  },

  logoutButton: {
    margin: '20px 15px',
    padding: '11px',
    width: 'calc(100% - 30px)',
    background: '#7f1d1d',
    color: '#ffffff',
    border: 'none',
    borderRadius: '7px',
    cursor: 'pointer'
  },

  loader: {
    width: '24px',
    height: '24px',
    border: '3px solid #334155',
    borderTop: '3px solid #38bdf8',
    borderRadius: '50%',
    margin: '25px auto 0',
    animation: 'vg-spin 1s linear infinite'
  }
}

export default App
