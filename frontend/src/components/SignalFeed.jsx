import { useState } from 'react'

const SOURCE_LABELS = {
  solana_onchain: '🔗 On-Chain',
  github: '💻 GitHub',
  social: '📢 Social',
}

export default function SignalFeed({ signals }) {
  const [activeSource, setActiveSource] = useState('all')
  const [limit, setLimit] = useState(15)

  const sources = ['all', ...new Set(signals.map((s) => s.source))]

  const filtered =
    activeSource === 'all'
      ? signals
      : signals.filter((s) => s.source === activeSource)

  const visible = filtered.slice(0, limit)

  return (
    <div className='signal-feed' id='signal-feed'>
      <div className='section-header'>
        <h2 className='section-title'>📡 Signal Feed</h2>
        <span className='section-badge'>
          {signals.length} signals collected
        </span>
      </div>

      <div className='signal-tabs'>
        {sources.map((src) => (
          <button
            key={src}
            className={`signal-tab ${activeSource === src ? 'active' : ''}`}
            onClick={() => {
              setActiveSource(src)
              setLimit(15)
            }}
          >
            {src === 'all' ? '🌐 All' : SOURCE_LABELS[src] || src}
          </button>
        ))}
      </div>

      <div className='signals-list'>
        {visible.map((signal, i) => (
          <div key={i} className='signal-item'>
            <div className='signal-score'>
              {signal.computed_score?.toFixed(1) || '—'}
            </div>
            <div className='signal-content'>
              <div className='signal-title'>{signal.title}</div>
              <div className='signal-desc'>{signal.description}</div>
            </div>
            <div className='signal-source'>
              {SOURCE_LABELS[signal.source] || signal.source}
            </div>
          </div>
        ))}
      </div>

      {filtered.length > limit && (
        <div style={{ textAlign: 'center', marginTop: '16px' }}>
          <button
            className='btn btn-secondary'
            onClick={() => setLimit((l) => l + 15)}
          >
            Show More ({filtered.length - limit} remaining)
          </button>
        </div>
      )}
    </div>
  )
}
