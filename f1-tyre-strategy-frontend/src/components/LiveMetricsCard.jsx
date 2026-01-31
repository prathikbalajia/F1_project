
export default function LiveMetricsCard({ data, loading }) {
  const hasData =
    data &&
    typeof data.predicted_degradation === 'number' &&
    typeof data.expected_lap_time === 'number'
  if (!hasData && !loading) {
    return (
      <section className="card cardMuted">
        <div className="cardHeader">
          <h2 className="cardTitle">Live Metrics</h2>
          <p className="cardHint">Waiting for real-time data...</p>
        </div>
      </section>
    )
  }

  if (loading && !hasData) {
    return (
      <section className="card">
        <div className="cardHeader">
          <h2 className="cardTitle">Live Metrics</h2>
          <p className="cardHint">Fetching latest prediction...</p>
        </div>
      </section>
    )
  }

  const degradation = data.predicted_degradation
  const lapTime = data.expected_lap_time
  const currentLap = data.current_lap || 'N/A'
  const tyreCompound = data.tyre_compound || 'N/A'

  const degradationPct = `${(degradation * 100).toFixed(1)}%`
  const lapTimeSeconds = `${lapTime.toFixed(3)} s`
  let statusColor = 'status-green'
  let statusText = 'Good'
  if (degradation > 0.3) {
    statusColor = 'status-red'
    statusText = 'Critical'
  } else if (degradation > 0.2) {
    statusColor = 'status-yellow'
    statusText = 'Warning'
  }

  return (
    <section className="card">
      <div className="cardHeader">
        <h2 className="cardTitle">Live Metrics</h2>
        <p className="cardHint">Real-time prediction data</p>
      </div>
      <div className={`status-indicator ${statusColor}`}>
        <div className="status-dot"></div>
        <span className="status-text">{statusText}</span>
      </div>
            <div className="live-metrics-grid">
        <div className="live-metric">
          <div className="live-metric-label">Current Lap</div>
          <div className="live-metric-value">{currentLap}</div>
        </div>

        <div className="live-metric">
          <div className="live-metric-label">Tyre Compound</div>
          <div className="live-metric-value">{tyreCompound}</div>
        </div>

        <div className="live-metric">
          <div className="live-metric-label">Tyre Degradation</div>
          <div className="live-metric-value">{degradationPct}</div>
        </div>

        <div className="live-metric">
          <div className="live-metric-label">Expected Lap Time</div>
          <div className="live-metric-value">{lapTimeSeconds}</div>
        </div>
      </div>
      <div className={degradation > 0.3 ? 'strategy strategyWarn' : 'strategy strategyOk'}>
        <div className="strategyTitle">Strategy</div>
        <div className="strategyMessage">
          {degradation > 0.3 ? 'Pit Stop Recommended' : 'Continue Current Stint'}
        </div>
      </div>
    </section>
  )
}
