export default function IdeaCard({ idea }) {
  return (
    <div className='idea-card'>
      <div className='idea-card-header'>
        <span className='idea-name'>💡 {idea.name}</span>
        {idea.complexity && (
          <span className='idea-complexity' data-complexity={idea.complexity}>
            {idea.complexity}
          </span>
        )}
      </div>
      <div className='idea-pitch'>&ldquo;{idea.pitch}&rdquo;</div>
      <p className='idea-description'>{idea.description}</p>
      {idea.target_audience && (
        <div className='idea-audience'>
          <strong>Target:</strong> {idea.target_audience}
        </div>
      )}
    </div>
  )
}
