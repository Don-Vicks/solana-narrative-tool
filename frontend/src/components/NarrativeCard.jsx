import { useState } from 'react'
import IdeaCard from './IdeaCard'

export default function NarrativeCard({ narrative, index }) {
  const [showIdeas, setShowIdeas] = useState(false)

  const ideas = narrative.ideas || []
  const strength = narrative.strength || 5
  const strengthPercent = (strength / 10) * 100

  return (
    <div className='narrative-card' id={`narrative-${narrative.id || index}`}>
      <div className='narrative-card-header'>
        <span className='narrative-index'>
          #{String(index + 1).padStart(2, '0')}
        </span>
        <span
          className='narrative-category'
          data-category={narrative.category || 'Other'}
        >
          {narrative.category || 'Other'}
        </span>
      </div>

      <h3 className='narrative-title'>{narrative.title}</h3>
      <p className='narrative-explanation'>{narrative.explanation}</p>

      <div className='narrative-meta'>
        <div className='strength-bar'>
          <span>Strength</span>
          <div className='strength-bar-track'>
            <div
              className='strength-bar-fill'
              style={{ width: `${strengthPercent}%` }}
            />
          </div>
          <span>{strength}/10</span>
        </div>

        {narrative.momentum && (
          <span className='momentum-badge' data-momentum={narrative.momentum}>
            {narrative.momentum === 'accelerating'
              ? '🚀'
              : narrative.momentum === 'emerging'
                ? '🌱'
                : narrative.momentum === 'steady'
                  ? '📊'
                  : '📉'}{' '}
            {narrative.momentum}
          </span>
        )}
      </div>

      {narrative.evidence && narrative.evidence.length > 0 && (
        <div className='narrative-evidence'>
          <div className='evidence-label'>Key Evidence</div>
          <ul className='evidence-list'>
            {narrative.evidence.slice(0, 4).map((ev, i) => (
              <li key={i} className='evidence-item'>
                {ev}
              </li>
            ))}
          </ul>
        </div>
      )}

      {ideas.length > 0 && (
        <>
          <button
            className='ideas-toggle'
            onClick={(e) => {
              e.stopPropagation()
              setShowIdeas(!showIdeas)
            }}
          >
            <span className={`chevron ${showIdeas ? 'open' : ''}`}>▼</span>
            {showIdeas ? 'Hide' : 'Show'} {ideas.length} Build Ideas
          </button>

          {showIdeas && (
            <div className='ideas-container'>
              {ideas.map((idea, i) => (
                <IdeaCard key={i} idea={idea} />
              ))}
            </div>
          )}
        </>
      )}
    </div>
  )
}
