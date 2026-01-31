"""
New FastAPI routes only: /forecast (multi-lap) and /strategy/advanced.
Existing /predict and /realtime-predict remain in main.py unchanged.
"""
import logging
from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from services.advanced_strategy import advanced_strategy, forecast_laps

logger = logging.getLogger(__name__)

router = APIRouter(prefix="", tags=["forecast", "advanced-strategy"])

class ForecastRequest(BaseModel):
    """Request for multi-lap forecast."""
    start_lap: int = Field(..., ge=1, description="Lap number to start forecast from")
    stint_lap_start: int = Field(..., ge=1, description="Stint lap at start_lap")
    num_laps: int = Field(..., ge=1, le=30, description="Number of laps to forecast (1–30)")
    tyre_compound: Literal["soft", "medium", "hard", "inter", "wet"] = Field(..., description="Tyre compound")
    track_temp: float = Field(..., description="Track temperature in Celsius")
    air_temp: float = Field(..., description="Air temperature in Celsius")
    humidity: float = Field(..., ge=0, le=100, description="Humidity percentage")
    rain_intensity: float = Field(..., ge=0.0, le=1.0, description="Rain intensity (0–1)")
    total_race_laps: int = Field(50, ge=1, le=100, description="Total race laps")
    driver_style: str | None = Field(None, description="Driver style: conservative, balanced, aggressive")


class AdvancedStrategyRequest(BaseModel):
    """Request for advanced strategy (uses predict_strategy output as input)."""
    lap_number: int = Field(..., ge=1, description="Current lap number")
    stint_lap: int = Field(..., ge=1, description="Current lap in stint")
    tyre_compound: Literal["soft", "medium", "hard", "inter", "wet"] = Field(..., description="Tyre compound")
    track_temp: float = Field(..., description="Track temperature in Celsius")
    air_temp: float = Field(..., description="Air temperature in Celsius")
    humidity: float = Field(..., ge=0, le=100, description="Humidity percentage")
    rain_intensity: float = Field(..., ge=0.0, le=1.0, description="Rain intensity (0–1)")
    total_race_laps: int = Field(50, ge=1, le=100, description="Total race laps")
    driver_style: str | None = Field(None, description="Driver style: conservative, balanced, aggressive")
    pit_safety_car: bool = Field(False, description="Whether pit is under safety car (reduced loss)")


@router.post("/forecast")
async def forecast(request: ForecastRequest):
    """
    Multi-lap forecast: predict degradation and lap times for the next N laps
    using the existing model (no model training changes).
    """
    try:
        laps = forecast_laps(
            start_lap=request.start_lap,
            stint_lap_start=request.stint_lap_start,
            num_laps=request.num_laps,
            tyre_compound=request.tyre_compound,
            track_temp=request.track_temp,
            air_temp=request.air_temp,
            humidity=request.humidity,
            rain_intensity=request.rain_intensity,
            total_race_laps=request.total_race_laps,
            driver_style=request.driver_style,
        )
        return {"forecast_laps": laps, "num_laps": len(laps)}
    except Exception as e:
        logger.error(f"Forecast error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Forecast error: {str(e)}")


@router.post("/strategy/advanced")
async def strategy_advanced(request: AdvancedStrategyRequest):
    """
    Advanced strategy: uses predict_strategy() output as input; adds fuel load,
    tyre health (Fresh/Optimal/Worn/Critical), pit simulation, alternative
    recommendation, and human-readable explanation.
    """
    try:
        result = advanced_strategy(
            lap_number=request.lap_number,
            stint_lap=request.stint_lap,
            tyre_compound=request.tyre_compound,
            track_temp=request.track_temp,
            air_temp=request.air_temp,
            humidity=request.humidity,
            rain_intensity=request.rain_intensity,
            total_race_laps=request.total_race_laps,
            driver_style=request.driver_style,
            pit_safety_car=request.pit_safety_car,
        )
        return result
    except Exception as e:
        logger.error(f"Advanced strategy error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Advanced strategy error: {str(e)}")
