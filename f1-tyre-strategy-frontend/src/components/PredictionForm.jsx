import { useMemo, useState } from 'react'


export default function PredictionForm({ onResult }) {
  const [lapNumber, setLapNumber] = useState('1')
  const [stintLap, setStintLap] = useState('1')
  const [tyreCompound, setTyreCompound] = useState('soft')
  const [trackTemp, setTrackTemp] = useState('35')
  const [airTemp, setAirTemp] = useState('25')
  const [humidity, setHumidity] = useState('45')
  const [rainIntensity, setRainIntensity] = useState('0')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const tyreOptions = useMemo(
    () => [
      { value: 'soft', label: 'Soft' },
      { value: 'medium', label: 'Medium' },
      { value: 'hard', label: 'Hard' },
      { value: 'inter', label: 'Intermediate' },
      { value: 'wet', label: 'Wet' },
    ],
    [],
  )

  function isFiniteNumber(value) {
    return Number.isFinite(value)
  }

  function buildPayloadOrThrow() {

    const payload = {
      lap_number: Number(lapNumber),
      stint_lap: Number(stintLap),
      tyre_compound: tyreCompound,
      track_temp: Number(trackTemp),
      air_temp: Number(airTemp),
      humidity: Number(humidity),
      rain_intensity: Number(rainIntensity),
    }

    if (!isFiniteNumber(payload.lap_number) || payload.lap_number <= 0) {
      throw new Error('Lap Number must be a positive number.')
    }
    if (!isFiniteNumber(payload.stint_lap) || payload.stint_lap <= 0) {
      throw new Error('Stint Lap must be a positive number.')
    }
    if (!payload.tyre_compound) {
      throw new Error('Please select a Tyre Compound.')
    }
    if (!isFiniteNumber(payload.track_temp)) {
      throw new Error('Track Temperature must be a valid number.')
    }
    if (!isFiniteNumber(payload.air_temp)) {
      throw new Error('Air Temperature must be a valid number.')
    }
    if (!isFiniteNumber(payload.humidity) || payload.humidity < 0 || payload.humidity > 100) {
      throw new Error('Humidity must be between 0 and 100.')
    }
    if (
      !isFiniteNumber(payload.rain_intensity) ||
      payload.rain_intensity < 0 ||
      payload.rain_intensity > 1
    ) {
      throw new Error('Rain Intensity must be between 0.0 and 1.0.')
    }

    return payload
  }

  async function handleSubmit(e) {
    e.preventDefault()
    setError('')

    let payload
    try {
      payload = buildPayloadOrThrow()
    } catch (err) {
      setError(err.message || 'Please check your inputs.')
      return
    }

    setLoading(true)

    try {
      const res = await fetch('http://localhost:8000/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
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
        throw new Error('Unexpected API response format. Check the backend output.')
      }

      onResult?.({
        ...data,
       
        input: payload,
      })
    } catch (err) {
      setError(err.message || 'Something went wrong while calling the API.')
      onResult?.(null)
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="card">
      <div className="cardHeader">
        <h2 className="cardTitle">Race Inputs</h2>
        <p className="cardHint">Fill in conditions, then click "Predict Strategy".</p>
      </div>

      <form onSubmit={handleSubmit} className="form" noValidate>
        <div className="grid">
          <Field label="Lap Number">
            <input
              className="input"
              type="number"
              min="1"
              step="1"
              value={lapNumber}
              onChange={(e) => setLapNumber(e.target.value)}
              placeholder="e.g., 12"
              required
            />
          </Field>

          <Field label="Stint Lap">
            <input
              className="input"
              type="number"
              min="1"
              step="1"
              value={stintLap}
              onChange={(e) => setStintLap(e.target.value)}
              placeholder="e.g., 5"
              required
            />
          </Field>

          <Field label="Tyre Compound">
            <select
              className="input"
              value={tyreCompound}
              onChange={(e) => setTyreCompound(e.target.value)}
              required
            >
              {tyreOptions.map((opt) => (
                <option key={opt.value} value={opt.value}>
                  {opt.label}
                </option>
              ))}
            </select>
          </Field>

          <Field label="Track Temperature (°C)">
            <input
              className="input"
              type="number"
              step="0.1"
              value={trackTemp}
              onChange={(e) => setTrackTemp(e.target.value)}
              placeholder="e.g., 40"
              required
            />
          </Field>

          <Field label="Air Temperature (°C)">
            <input
              className="input"
              type="number"
              step="0.1"
              value={airTemp}
              onChange={(e) => setAirTemp(e.target.value)}
              placeholder="e.g., 28"
              required
            />
          </Field>

          <Field label="Humidity (%)">
            <input
              className="input"
              type="number"
              min="0"
              max="100"
              step="1"
              value={humidity}
              onChange={(e) => setHumidity(e.target.value)}
              placeholder="0 - 100"
              required
            />
          </Field>

          <Field
            label={
              <>
                Rain Intensity <span className="muted">(0.0 to 1.0)</span>
              </>
            }
          >
            <div className="rangeRow">
              <input
                className="range"
                type="range"
                min="0"
                max="1"
                step="0.01"
                value={rainIntensity}
                onChange={(e) => setRainIntensity(e.target.value)}
                aria-label="Rain intensity"
              />
              <input
                className="input rangeNumber"
                type="number"
                min="0"
                max="1"
                step="0.01"
                value={rainIntensity}
                onChange={(e) => setRainIntensity(e.target.value)}
              />
            </div>
          </Field>
        </div>

        {error ? (
          <div className="alert" role="alert">
            <strong>Fix this:</strong> {error}
          </div>
        ) : null}

        <button className="button" type="submit" disabled={loading}>
          {loading ? 'Predicting…' : 'Predict Strategy'}
        </button>

        <p className="formNote">
          Tip: If you see a CORS error, make sure your FastAPI backend allows requests from{' '}
          <code className="inlineCode">http://localhost:5173</code>.
        </p>
      </form>
    </section>
  )
}

function Field({ label, children }) {
  return (
    <label className="field">
      <span className="label">{label}</span>
      {children}
    </label>
  )
}
