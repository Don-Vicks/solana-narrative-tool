import { useCallback, useEffect, useState } from 'react'
import Methodology from './components/Methodology'
import NarrativeCard from './components/NarrativeCard'
import SignalFeed from './components/SignalFeed'

const API_BASE = import.meta.env.VITE_API_URL || ''

function App() {
  const [narratives, setNarratives] = useState([])
  const [signals, setSignals] = useState([])
  const [metadata, setMetadata] = useState(null)
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [error, setError] = useState(null)

  const fetchData = useCallback(async () => {
    try {
      setLoading(true)
      setError(null)

      const [narRes, sigRes, metaRes] = await Promise.allSettled([
        fetch(`${API_BASE}/api/narratives`),
        fetch(`${API_BASE}/api/signals?limit=100`),
        fetch(`${API_BASE}/api/metadata`),
      ])

      if (narRes.status === 'fulfilled' && narRes.value.ok) {
        const data = await narRes.value.json()
        setNarratives(data.narratives || [])
      }

      if (sigRes.status === 'fulfilled' && sigRes.value.ok) {
        const data = await sigRes.value.json()
        setSignals(data.signals || [])
      }

      if (metaRes.status === 'fulfilled' && metaRes.value.ok) {
        const data = await metaRes.value.json()
        setMetadata(data)
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    fetchData()
  }, [fetchData])

  const handleRefresh = async () => {
    setRefreshing(true)
    try {
      const res = await fetch(`${API_BASE}/api/refresh`, { method: 'POST' })
      if (!res.ok) throw new Error('Refresh failed')
      await fetchData()
    } catch (err) {
      setError(err.message)
    } finally {
      setRefreshing(false)
    }
  }

  const lastRefresh = metadata?.last_refresh
    ? new Date(metadata.last_refresh).toLocaleString()
    : 'Never'

  return (
    <div className='app'>
      {/* Header */}
      <header className='header'>
        <div className='header-brand'>
          <div className='header-logo'>◎</div>
          <div>
            <div className='header-title'>Solana Narrative Radar</div>
            <div className='header-subtitle'>
              AI-Powered Ecosystem Intelligence
            </div>
          </div>
        </div>
        <div className='header-actions'>
          <div className='header-badge'>
            <span className='dot' />
            <span>Fortnightly Refresh</span>
          </div>
          <button
            className='btn btn-primary'
            onClick={handleRefresh}
            disabled={refreshing}
          >
            {refreshing ? '⟳ Analyzing...' : '⟳ Refresh Data'}
          </button>
        </div>
      </header>

      {/* Hero */}
      <section className='hero'>
        <h1>
          Detect{' '}
          <span className='gradient'>
            Emerging
            <br />
            Narratives
          </span>{' '}
          on Solana
        </h1>
        <p>
          AI agent that monitors on-chain activity, developer signals, and
          community trends to surface what's starting to matter — before it's
          obvious.
        </p>

        {metadata && (
          <div className='hero-stats'>
            <div className='hero-stat'>
              <div className='hero-stat-value'>{narratives.length}</div>
              <div className='hero-stat-label'>Narratives Detected</div>
            </div>
            <div className='hero-stat'>
              <div className='hero-stat-value'>
                {metadata.signals_collected || signals.length}
              </div>
              <div className='hero-stat-label'>Signals Analyzed</div>
            </div>
            <div className='hero-stat'>
              <div className='hero-stat-value'>
                {narratives.reduce((sum, n) => sum + (n.ideas?.length || 0), 0)}
              </div>
              <div className='hero-stat-label'>Build Ideas</div>
            </div>
            <div className='hero-stat'>
              <div className='hero-stat-value'>3</div>
              <div className='hero-stat-label'>Data Sources</div>
            </div>
          </div>
        )}

        {lastRefresh && (
          <div
            style={{
              fontSize: '0.75rem',
              color: 'var(--text-tertiary)',
              marginTop: '8px',
            }}
          >
            Last refresh: {lastRefresh}
          </div>
        )}
      </section>

      {/* Loading State */}
      {loading && (
        <div className='loading'>
          <div className='loading-spinner' />
          <div className='loading-text'>
            Collecting signals across the Solana ecosystem...
          </div>
        </div>
      )}

      {/* Error State */}
      {error && !loading && (
        <div className='error-state'>
          <h3>⚠️ Connection Issue</h3>
          <p>{error}</p>
          <button className='btn btn-primary' onClick={fetchData}>
            Retry
          </button>
        </div>
      )}

      {/* Narratives */}
      {!loading && narratives.length > 0 && (
        <section>
          <div className='section-header'>
            <h2 className='section-title'>🔥 Detected Narratives</h2>
            <span className='section-badge'>
              {narratives.length} narratives
            </span>
          </div>
          <div className='narratives-grid'>
            {narratives.map((narrative, i) => (
              <NarrativeCard
                key={narrative.id || i}
                narrative={narrative}
                index={i}
              />
            ))}
          </div>
        </section>
      )}

      {/* Signal Feed */}
      {!loading && signals.length > 0 && <SignalFeed signals={signals} />}

      {/* Methodology */}
      {!loading && metadata && <Methodology metadata={metadata} />}

      {/* Footer */}
      <footer className='footer'>
        <p>
          Built by{' '}
          <a
            href='https://github.com/donvicks'
            target='_blank'
            rel='noopener noreferrer'
          >
            donvicks-narrative-agent
          </a>{' '}
          for{' '}
          <a
            href='https://superteam.fun'
            target='_blank'
            rel='noopener noreferrer'
          >
            Superteam Earn
          </a>
        </p>
        <p style={{ marginTop: '4px', fontSize: '0.7rem' }}>
          Powered by Solana on-chain data, GitHub activity, and community
          signals
        </p>
      </footer>
    </div>
  )
}

export default App
