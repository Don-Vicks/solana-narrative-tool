export default function Methodology({ metadata }) {
  const dataSources = metadata?.data_sources || {}
  const methodology = metadata?.methodology || {}

  return (
    <div className='methodology' id='methodology'>
      <div
        className='section-header'
        style={{ borderBottom: 'none', marginBottom: '24px' }}
      >
        <h2 className='section-title'>🔬 Methodology & Data Sources</h2>
      </div>

      <div className='methodology-grid'>
        {/* Data Sources */}
        {Object.entries(dataSources).map(([key, source]) => (
          <div key={key} className='methodology-item'>
            <h3>
              {key === 'onchain' ? '🔗' : key === 'github' ? '💻' : '📢'}{' '}
              {source.name}
            </h3>
            <p>{source.description}</p>
            {source.apis && (
              <ul>
                {source.apis.map((api, i) => (
                  <li key={i}>{api}</li>
                ))}
              </ul>
            )}
          </div>
        ))}

        {/* Signal Scoring */}
        {methodology.signal_scoring && (
          <div className='methodology-item'>
            <h3>📊 Signal Scoring</h3>
            <p>{methodology.signal_scoring}</p>
          </div>
        )}

        {/* Narrative Detection */}
        {methodology.narrative_detection && (
          <div className='methodology-item'>
            <h3>🧠 Narrative Detection</h3>
            <p>{methodology.narrative_detection}</p>
          </div>
        )}

        {/* Refresh Frequency */}
        {methodology.refresh_frequency && (
          <div className='methodology-item'>
            <h3>🔄 Refresh Frequency</h3>
            <p>{methodology.refresh_frequency}</p>
          </div>
        )}
      </div>
    </div>
  )
}
