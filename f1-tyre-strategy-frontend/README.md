# F1 Strategy Predictor - Multi-Page React Application

A beginner-friendly multi-page React application for **Formula 1 Tyre Performance Degradation & Race Strategy Prediction** using React Router.

## Features

- **Dashboard Page** (`/`) - Manual prediction with form inputs
- **Real-Time Monitor** (`/realtime`) - Auto-updating live predictions every 5 seconds
- **Persistent Navigation** - Navbar across all pages
- **Dark F1 Theme** - Modern, responsive UI

## Project Structure

```
src/
 ├── pages/
 │    ├── DashboardPage.jsx      # Manual prediction dashboard
 │    ├── RealTimePage.jsx        # Real-time monitoring page
 ├── components/
 │    ├── PredictionForm.jsx      # Form for race inputs
 │    ├── PredictionResults.jsx   # Results display
 │    ├── LiveMetricsCard.jsx     # Live metrics display
 │    ├── Navbar.jsx              # Navigation bar
 ├── App.jsx                      # Main app with routing
 ├── main.jsx                     # Entry point
 ├── styles.css                   # Dark theme styles
```

## Installation & Running

```bash
cd f1-tyre-strategy-frontend
npm install
npm run dev
```

Vite will print the local URL (typically `http://localhost:5173`).

## Pages

### Dashboard (`/`)
- Enter race and weather conditions manually
- Click "Predict Strategy" to get predictions
- Displays tyre degradation, lap time, and strategy recommendation

### Real-Time Monitor (`/realtime`)
- Automatically fetches predictions every 5 seconds
- Shows live metrics with status indicators (green/yellow/red)
- Toggle auto-update on/off
- Calls backend endpoint: `POST http://localhost:8000/realtime-predict`

## Backend API Endpoints

### Manual Prediction
- **Endpoint**: `POST http://localhost:8000/predict`
- **Request body**:
```json
{
  "lap_number": 10,
  "stint_lap": 4,
  "tyre_compound": "soft",
  "track_temp": 38,
  "air_temp": 27,
  "humidity": 45,
  "rain_intensity": 0.0
}
```
- **Response body**:
```json
{
  "predicted_degradation": 0.27,
  "expected_lap_time": 92.531
}
```

### Real-Time Prediction
- **Endpoint**: `POST http://localhost:8000/realtime-predict`
- **Request body**: (Optional - backend may use internal state)
```json
{}
```
- **Response body**:
```json
{
  "predicted_degradation": 0.25,
  "expected_lap_time": 91.845,
  "current_lap": 15,
  "tyre_compound": "medium"
}
```

## Strategy Logic

- **If degradation > 0.3** → **"Pit Stop Recommended"**
- **Else** → **"Continue Current Stint"**

## Status Indicators (Real-Time Page)

- **Green** (Good): Degradation < 0.2
- **Yellow** (Warning): Degradation 0.2 - 0.3
- **Red** (Critical): Degradation > 0.3

## Notes

- If you see a **CORS** error, configure FastAPI to allow requests from `http://localhost:5173`
- Real-time page auto-updates every 5 seconds when enabled
- All components use functional React hooks (useState, useEffect)
- No external UI frameworks - pure CSS styling

## Tech Stack

- React 19 (functional components)
- React Router DOM v6
- JavaScript (no TypeScript)
- Fetch API
- Vite build tool
- Basic CSS (dark theme)
