
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Literal
import logging

from model import predict_strategy
from api.routes import router as api_router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="F1 Tyre Degradation & Strategy Predictor API",
    description="API for predicting F1 tyre degradation and race strategy decisions",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(api_router)


class PredictionRequest(BaseModel):
    """Request model for tyre degradation prediction."""
    lap_number: int = Field(..., ge=1, description="Current lap number in the race")
    stint_lap: int = Field(..., ge=1, description="Current lap in the current tyre stint")
    tyre_compound: Literal["soft", "medium", "hard", "inter", "wet"] = Field(
        ..., 
        description="Tyre compound type"
    )
    track_temp: float = Field(..., description="Track temperature in Celsius")
    air_temp: float = Field(..., description="Air temperature in Celsius")
    humidity: float = Field(..., ge=0, le=100, description="Humidity percentage (0-100)")
    rain_intensity: float = Field(..., ge=0.0, le=1.0, description="Rain intensity (0.0-1.0)")


class PredictionResponse(BaseModel):
    """Response model for tyre degradation prediction."""
    predicted_degradation: float = Field(..., ge=0.0, le=1.0, description="Predicted tyre degradation (0-1)")
    expected_lap_time: float = Field(..., ge=0.0, description="Expected lap time in seconds")
    strategy: str = Field(..., description="Strategy recommendation")



@app.get("/")
async def root():
    """Root endpoint - API health check."""
    return {
        "message": "F1 Tyre Degradation & Strategy Predictor API",
        "status": "running",
        "endpoints": {
            "predict": "/predict",
            "realtime-predict": "/realtime-predict",
            "forecast": "/forecast",
            "strategy-advanced": "/strategy/advanced",
            "docs": "/docs"
        }
    }


@app.post("/predict", response_model=PredictionResponse)
async def predict(prediction_request: PredictionRequest):
    """
    Predict tyre degradation and race strategy.
    
    This endpoint:
    1. Receives race and weather conditions from frontend
    2. Uses ML model to predict degradation and lap time
    3. Determines strategy recommendation based on degradation threshold
    
    Args:
        prediction_request: PredictionRequest model with race conditions
    
    Returns:
        PredictionResponse with degradation, lap time, and strategy
    """
    try:
        logger.info(f"Received prediction request: {prediction_request}")
        
        # Extract request parameters
        lap_number = prediction_request.lap_number
        stint_lap = prediction_request.stint_lap
        tyre_compound = prediction_request.tyre_compound
        track_temp = prediction_request.track_temp
        air_temp = prediction_request.air_temp
        humidity = prediction_request.humidity
        rain_intensity = prediction_request.rain_intensity
        
        # Get prediction from ML model
        prediction = predict_strategy(
            lap_number=lap_number,
            stint_lap=stint_lap,
            tyre_compound=tyre_compound,
            track_temp=track_temp,
            air_temp=air_temp,
            humidity=humidity,
            rain_intensity=rain_intensity
        )
        
       
        degradation = prediction["predicted_degradation"]
        if degradation > 0.3:
            strategy = "Pit Stop Recommended"
        else:
            strategy = "Continue Current Stint"
        
        
        response = PredictionResponse(
            predicted_degradation=prediction["predicted_degradation"],
            expected_lap_time=prediction["expected_lap_time"],
            strategy=strategy
        )
        
        logger.info(f"Prediction completed: degradation={degradation:.3f}, strategy={strategy}")
        return response
        
    except Exception as e:
        logger.error(f"Error in prediction: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")


@app.post("/realtime-predict", response_model=PredictionResponse)
async def realtime_predict(prediction_request: PredictionRequest = None):
    """
    Real-time prediction endpoint for live monitoring.
    
    This endpoint is used by the Real-Time Monitor page.
    It can accept the same request format as /predict, or use default values
    if no request body is provided (for simplicity in real-time scenarios).
    
    Args:
        prediction_request: Optional PredictionRequest model.
                          If None, uses default race conditions.
    
    Returns:
        PredictionResponse with degradation, lap time, and strategy
    """
    try:
       
        if prediction_request is None:
            logger.info("Realtime prediction with default values")
            prediction_request = PredictionRequest(
                lap_number=15,
                stint_lap=5,
                tyre_compound="medium",
                track_temp=35.0,
                air_temp=25.0,
                humidity=45.0,
                rain_intensity=0.0
            )
        
        logger.info(f"Realtime prediction request: {prediction_request}")
        prediction = predict_strategy(
            lap_number=prediction_request.lap_number,
            stint_lap=prediction_request.stint_lap,
            tyre_compound=prediction_request.tyre_compound,
            track_temp=prediction_request.track_temp,
            air_temp=prediction_request.air_temp,
            humidity=prediction_request.humidity,
            rain_intensity=prediction_request.rain_intensity
        )
        
        
        degradation = prediction["predicted_degradation"]
        if degradation > 0.3:
            strategy = "Pit Stop Recommended"
        else:
            strategy = "Continue Current Stint"
        
        
        response = PredictionResponse(
            predicted_degradation=prediction["predicted_degradation"],
            expected_lap_time=prediction["expected_lap_time"],
            strategy=strategy
        )
        
        response_dict = response.model_dump()
        response_dict["current_lap"] = prediction_request.lap_number
        response_dict["tyre_compound"] = prediction_request.tyre_compound
        
        logger.info(f"Realtime prediction completed: degradation={degradation:.3f}")
        return response_dict
        
    except Exception as e:
        logger.error(f"Error in realtime prediction: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Realtime prediction error: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
