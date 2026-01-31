import { useEffect, useState } from 'react'
import LiveMetricsCard from '../components/LiveMetricsCard'
export default function RealTimePage() {
  const [liveData, setLiveData] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [isAutoUpdating, setIsAutoUpdating] = useState(true)
  async function fetchRealtimePrediction() {
    setLoading(true)
    setError('')

    try {
      const res = await fetch('http://localhost:8000/realtime-predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
        }),
      })

      if (!res.ok) {
        let details = ''
        try {
          const maybeJson = await res.json()
          details = maybeJson?.detail ? String(maybeJson.detail) : JSON.stringify(maybeJson)
        } catch {
          details = await res.text()
        }
        throw new Error(details || `API error: ${res.status} ${res.statusText}`)
      }

      const data = await res.json()
      if (
        typeof data?.predicted_degradation !== 'number' ||
        typeof data?.expected_lap_time !== 'number'
      ) {
        throw new Error('Unexpected API response format.')
      }
      setLiveData(data)
    } catch (err) {
  if (typeof err === 'object') {
    try {
      setError(JSON.stringify(err.message || err))
    } catch {
      setError('Unexpected error occurred.')
    }
  } else {
    setError(String(err))
  }
  setLiveData(null)
}
 finally {
      setLoading(false)
    }
  }

 
  useEffect(() => {
    if (isAutoUpdating) {
      fetchRealtimePrediction()
    }

  
    let intervalId = null
    if (isAutoUpdating) {
      intervalId = setInterval(() => {
        fetchRealtimePrediction()
      }, 5000) 
    }

    return () => {
      if (intervalId) {
        clearInterval(intervalId)
      }
    }
  }, [isAutoUpdating]) 
  return (
    <div className="page-content">
      <header className="page-header">
        <h1 className="page-title">Real-Time Monitor</h1>
        <p className="page-subtitle">
          Live tyre degradation and lap time predictions updated every 5 seconds.
        </p>
      </header>

      <main className="page-main">
        <div className="card">
          <div className="cardHeader">
            <h2 className="cardTitle">Monitor Controls</h2>
            <p className="cardHint">Enable or disable automatic updates.</p>
          </div>
          <div className="toggle-control">
            <label className="toggle-label">
              <input
                type="checkbox"
                checked={isAutoUpdating}
                onChange={(e) => setIsAutoUpdating(e.target.checked)}
                className="toggle-input"
              />
              <span className="toggle-text">
                {isAutoUpdating ? 'Live Updating...' : 'Updates Paused'}
              </span>
            </label>
            {isAutoUpdating && loading && (
              <span className="loading-indicator">Fetching...</span>
            )}
          </div>
        </div>
        {error && (
          <div className="alert" role="alert">
            <strong>Error:</strong> {error}
            <br />
            <small>
              Make sure your backend is running and the endpoint{' '}
              <code className="inlineCode">/realtime-predict</code> is available.
            </small>
          </div>
        )}

        <LiveMetricsCard data={liveData} loading={loading} />
      </main>
    </div>
  )
}
