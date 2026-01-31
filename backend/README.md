# F1 Tyre Degradation & Strategy Predictor - Backend API

FastAPI backend for predicting Formula 1 tyre degradation and race strategy decisions using machine learning.

## Features

- **POST /predict** - Manual prediction endpoint
- **POST /realtime-predict** - Real-time monitoring endpoint
- **OpenF1 API Integration** - Fetches historical F1 data
- **ML Model** - Simple Linear Regression for degradation prediction
- **CORS Enabled** - Configured for React frontend at `http://localhost:5173`

## Installation

1. **Create a virtual environment (recommended):**
```bash
cd backend
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

## Running the Server

### Development Mode
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Production Mode
```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

The API will be available at: `http://localhost:8000`

## API Documentation

Once the server is running, visit:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## API Endpoints

### POST /predict

Predict tyre degradation and strategy based on race conditions.

**Request Body:**
```json
{
  "lap_number": 15,
  "stint_lap": 5,
  "tyre_compound": "medium",
  "track_temp": 35.0,
  "air_temp": 25.0,
  "humidity": 45.0,
  "rain_intensity": 0.0
}
```

**Response:**
```json
{
  "predicted_degradation": 0.25,
  "expected_lap_time": 92.5,
  "strategy": "Continue Current Stint"
}
```

### POST /realtime-predict

Real-time prediction endpoint for live monitoring. Accepts the same request format as `/predict`, or uses default values if no body is provided.

**Response includes additional fields:**
```json
{
  "predicted_degradation": 0.25,
  "expected_lap_time": 92.5,
  "strategy": "Continue Current Stint",
  "current_lap": 15,
  "tyre_compound": "medium"
}
```

## Project Structure

```
backend/
 ├── main.py           # FastAPI app and routes
 ├── model.py          # ML prediction logic
 ├── openf1.py         # OpenF1 API integration
 ├── requirements.txt  # Python dependencies
 └── README.md         # This file
```

## How It Works

1. **Data Fetching**: The backend fetches historical F1 stint data from OpenF1 API
2. **Model Training**: A Linear Regression model is trained on synthetic data based on historical statistics
3. **Prediction**: The model predicts:
   - Tyre degradation (0-1 scale)
   - Expected lap time (seconds)
4. **Strategy Decision**: 
   - If degradation > 0.3 → "Pit Stop Recommended"
   - Else → "Continue Current Stint"

## Tyre Compound Encoding

- `soft` = 1
- `medium` = 2
- `hard` = 3
- `inter` = 4
- `wet` = 5

## Error Handling

The backend includes graceful error handling:
- API failures fall back to default statistics
- Invalid inputs return validation errors
- All errors are logged for debugging

## Testing

Test the API using curl:

```bash
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{
    "lap_number": 15,
    "stint_lap": 5,
    "tyre_compound": "medium",
    "track_temp": 35.0,
    "air_temp": 25.0,
    "humidity": 45.0,
    "rain_intensity": 0.0
  }'
```

## Notes

- The model uses synthetic training data based on OpenF1 statistics
- No database required - all processing is in-memory
- CORS is configured for `http://localhost:5173` (Vite default port)
- The backend works seamlessly with the existing React frontend
