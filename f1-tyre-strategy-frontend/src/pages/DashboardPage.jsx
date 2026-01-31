import { useState } from 'react'
import PredictionForm from '../components/PredictionForm'
import PredictionResults from '../components/PredictionResults'

export default function DashboardPage() {
  const [result, setResult] = useState(null)

  return (
    <div className="page-content">
      <header className="page-header">
        <h1 className="page-title">Dashboard</h1>
        <p className="page-subtitle">
          Enter race and weather conditions to get tyre degradation and strategy predictions.
        </p>
      </header>

      <main className="page-main">
        <PredictionForm onResult={setResult} />
        <PredictionResults result={result} />
      </main>
    </div>
  )
}
