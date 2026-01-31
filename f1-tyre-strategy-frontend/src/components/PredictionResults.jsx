
export default function PredictionResults({ result }) {
  const hasResult =
    result &&
    typeof result.predicted_degradation === 'number' &&
    typeof result.expected_lap_time === 'number'

  if (!hasResult) {
    return (
      <section className="card cardMuted">
        <div className="cardHeader">
          <h2 className="cardTitle">Prediction Results</h2>
          <p className="cardHint">Submit the form to see predictions here.</p>
        </div>
      </section>
    )
  }
  const degradation = result.predicted_degradation
  const lapTime = result.expected_lap_time


  const degradationPct = `${(degradation * 100).toFixed(1)}%`
  const lapTimeSeconds = `${lapTime.toFixed(3)} s`

  const pitRecommended = degradation > 0.3

  return (
    <section className="card">
      <div className="cardHeader">
        <h2 className="cardTitle">Prediction Results</h2>
        <p className="cardHint">Model output from the backend.</p>
      </div>

      <div className="resultGrid">
        <div className="metric">
          <div className="metricLabel">Tyre Degradation</div>
          <div className="metricValue">{degradationPct}</div>
        </div>

        <div className="metric">
          <div className="metricLabel">Expected Lap Time</div>
          <div className="metricValue">{lapTimeSeconds}</div>
        </div>
      </div>

      <div className={pitRecommended ? 'strategy strategyWarn' : 'strategy strategyOk'}>
        <div className="strategyTitle">Strategy</div>
        <div className="strategyMessage">
          {pitRecommended ? 'Pit Stop Recommended' : 'Continue Current Stint'}
        </div>
        <div className="strategyRule">
          Rule: if <code className="inlineCode">degradation &gt; 0.3</code> then pit.
        </div>
      </div>
    </section>
  )
}
