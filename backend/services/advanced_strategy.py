"""
Extended strategy module: uses outputs from predict_strategy() as inputs.
Includes fuel load modelling, tyre health classification, pit stop simulation,
and human-readable explanations. Does not modify the original ML model.
"""
import logging
from typing import Dict, Any, List, Literal

from model import predict_strategy
from services.driver_config_loader import apply_driver_multipliers

logger = logging.getLogger(__name__)

# Tyre health bands (degradation 0–1)
TYRE_FRESH = (0.0, 0.15)
TYRE_OPTIMAL = (0.15, 0.35)
TYRE_WORN = (0.35, 0.60)
TYRE_CRITICAL = (0.60, 1.0)

# Pit stop simulation (seconds lost)
DEFAULT_PIT_LOSS_STATIC = 22.0
DEFAULT_PIT_LOSS_SAFETY_CAR = 15.0


def estimate_fuel_load_ratio(lap_number: int, total_race_laps: int) -> float:
    """Estimate fuel load as ratio of remaining fuel (1.0 = full, 0.0 = empty)."""
    if total_race_laps <= 0:
        return 1.0
    remaining = max(0, total_race_laps - lap_number)
    return min(1.0, max(0.0, remaining / total_race_laps))


def fuel_adjusted_lap_time(
    base_lap_time: float,
    lap_number: int,
    total_race_laps: int,
    fuel_effect_per_lap_sec: float = 0.03,
) -> float:
    """
    Adjust lap time for fuel load without changing the original model.
    Heavier car (early laps) = slower; lighter (late laps) = faster.
    """
    fuel_ratio = estimate_fuel_load_ratio(lap_number, total_race_laps)
    # More fuel (higher ratio) -> add time; less fuel -> subtract
    fuel_penalty = fuel_ratio * (total_race_laps or 50) * fuel_effect_per_lap_sec
    return base_lap_time + fuel_penalty


def degradation_to_tyre_health(degradation: float) -> Literal["Fresh", "Optimal", "Worn", "Critical"]:
    """Map predicted degradation (0–1) to tyre health classification."""
    degradation = max(0.0, min(1.0, degradation))
    if degradation <= TYRE_FRESH[1]:
        return "Fresh"
    if degradation <= TYRE_OPTIMAL[1]:
        return "Optimal"
    if degradation <= TYRE_WORN[1]:
        return "Worn"
    return "Critical"


def pit_loss_seconds(static: bool = True, safety_car: bool = False) -> float:
    """Pit stop time loss in seconds (static or condition-based)."""
    if safety_car:
        return DEFAULT_PIT_LOSS_SAFETY_CAR
    return DEFAULT_PIT_LOSS_STATIC


def run_pit_simulation(
    current_lap_time: float,
    laps_remaining_after_pit: int,
    static: bool = True,
    safety_car: bool = False,
) -> Dict[str, Any]:
    """Simulate pit stop: total time lost and implied stint cost."""
    loss = pit_loss_seconds(static=static, safety_car=safety_car)
    implied_stint_cost = loss + (current_lap_time * 0.0)  # optional: add out-lap penalty
    return {
        "pit_loss_seconds": loss,
        "safety_car": safety_car,
        "implied_stint_cost_seconds": implied_stint_cost,
    }


def get_original_strategy(degradation: float) -> str:
    """Original strategy rule (threshold 0.3)."""
    return "Pit Stop Recommended" if degradation > 0.3 else "Continue Current Stint"


def get_alternative_strategy(
    degradation: float,
    tyre_health: str,
    pit_loss_sec: float,
    laps_remaining: int,
) -> str:
    """Alternative recommendation (e.g. extend if Worn but not Critical; pit if Critical)."""
    if degradation >= TYRE_CRITICAL[0]:
        return "Pit Stop Recommended (tyre critical)"
    if degradation >= TYRE_WORN[0] and laps_remaining > 10:
        return "Consider pitting soon; alternative: extend 3–5 laps and reassess"
    if degradation >= TYRE_OPTIMAL[1]:
        return "Continue Current Stint; monitor degradation next laps"
    return "Continue Current Stint (tyres in good shape)"


def build_explanation(
    degradation: float,
    lap_time: float,
    tyre_health: str,
    strategy: str,
    alternative: str,
    fuel_note: str = "",
    driver_note: str = "",
) -> List[str]:
    """Generate human-readable explanation lines for recommendations."""
    lines = [
        f"Predicted tyre degradation is {degradation:.2%}, classified as **{tyre_health}**.",
        f"Expected lap time: {lap_time:.2f} s.",
        f"Recommendation: {strategy}.",
        f"Alternative: {alternative}.",
    ]
    if fuel_note:
        lines.append(fuel_note)
    if driver_note:
        lines.append(driver_note)
    return lines


def advanced_strategy(
    lap_number: int,
    stint_lap: int,
    tyre_compound: str,
    track_temp: float,
    air_temp: float,
    humidity: float,
    rain_intensity: float,
    total_race_laps: int = 50,
    driver_style: str | None = None,
    pit_safety_car: bool = False,
) -> Dict[str, Any]:
    """
    Extended strategy using predict_strategy() output as input.
    Adds fuel adjustment, tyre health, pit simulation, driver multipliers, and explanations.
    """
    raw = predict_strategy(
        lap_number=lap_number,
        stint_lap=stint_lap,
        tyre_compound=tyre_compound,
        track_temp=track_temp,
        air_temp=air_temp,
        humidity=humidity,
        rain_intensity=rain_intensity,
    )
    degradation = raw["predicted_degradation"]
    lap_time = raw["expected_lap_time"]

    # Driver layer (no model change)
    if driver_style:
        degradation, lap_time = apply_driver_multipliers(degradation, lap_time, driver_style)
        driver_note = f"Driver style '{driver_style}' applied (multipliers only)."
    else:
        driver_note = ""

    # Fuel adjustment (add-on; does not change original model)
    lap_time_fuel = fuel_adjusted_lap_time(lap_time, lap_number, total_race_laps)
    fuel_ratio = estimate_fuel_load_ratio(lap_number, total_race_laps)
    fuel_note = f"Fuel load factor: {fuel_ratio:.2%} remaining; fuel-adjusted lap time: {lap_time_fuel:.2f} s."

    # Tyre health
    tyre_health = degradation_to_tyre_health(degradation)

    # Pit simulation
    pit_result = run_pit_simulation(lap_time_fuel, max(0, total_race_laps - lap_number), safety_car=pit_safety_car)
    pit_loss = pit_result["pit_loss_seconds"]

    # Strategies
    strategy = get_original_strategy(degradation)
    alternative = get_alternative_strategy(
        degradation, tyre_health, pit_loss, max(0, total_race_laps - lap_number)
    )

    # Explanation
    explanation = build_explanation(
        degradation, lap_time_fuel, tyre_health, strategy, alternative,
        fuel_note=fuel_note, driver_note=driver_note,
    )

    return {
        "predicted_degradation": degradation,
        "expected_lap_time": lap_time,
        "fuel_adjusted_lap_time": lap_time_fuel,
        "fuel_load_ratio": fuel_ratio,
        "tyre_health": tyre_health,
        "strategy": strategy,
        "alternative_strategy": alternative,
        "pit_simulation": pit_result,
        "explanation": explanation,
    }


def forecast_laps(
    start_lap: int,
    stint_lap_start: int,
    num_laps: int,
    tyre_compound: str,
    track_temp: float,
    air_temp: float,
    humidity: float,
    rain_intensity: float,
    total_race_laps: int = 50,
    driver_style: str | None = None,
) -> List[Dict[str, Any]]:
    """
    Multi-lap forecast: predict degradation and lap times for the next N laps
    using the existing model (each lap called separately).
    """
    result = []
    for i in range(num_laps):
        lap_number = start_lap + i
        stint_lap = stint_lap_start + i
        raw = predict_strategy(
            lap_number=lap_number,
            stint_lap=stint_lap,
            tyre_compound=tyre_compound,
            track_temp=track_temp,
            air_temp=air_temp,
            humidity=humidity,
            rain_intensity=rain_intensity,
        )
        deg = raw["predicted_degradation"]
        lt = raw["expected_lap_time"]
        if driver_style:
            deg, lt = apply_driver_multipliers(deg, lt, driver_style)
        lt_fuel = fuel_adjusted_lap_time(lt, lap_number, total_race_laps)
        result.append({
            "lap_number": lap_number,
            "stint_lap": stint_lap,
            "predicted_degradation": deg,
            "expected_lap_time": lt,
            "fuel_adjusted_lap_time": lt_fuel,
            "tyre_health": degradation_to_tyre_health(deg),
        })
    return result
