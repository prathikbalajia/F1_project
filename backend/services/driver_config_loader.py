"""
Driver behaviour layer: load driver-style multipliers from config and apply to predictions.
Does not alter model training logic — applied only when building strategy/outputs.
"""
import json
import logging
from pathlib import Path
from typing import Dict, Any

logger = logging.getLogger(__name__)

_CONFIG_PATH = Path(__file__).resolve().parent.parent / "config" / "driver_style_config.json"
_DEFAULT_MULTIPLIERS = {
    "degradation_multiplier": 1.0,
    "lap_time_multiplier": 1.0,
    "aggression": 1.0,
}


def load_driver_config() -> Dict[str, Any]:
    """Load driver style config from JSON. Returns defaults if file missing."""
    if not _CONFIG_PATH.exists():
        logger.warning(f"Driver config not found at {_CONFIG_PATH}, using defaults")
        return {"default": _DEFAULT_MULTIPLIERS, "drivers": {}}
    try:
        with open(_CONFIG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError) as e:
        logger.warning(f"Failed to load driver config: {e}, using defaults")
        return {"default": _DEFAULT_MULTIPLIERS, "drivers": {}}


def get_driver_multipliers(driver_style: str | None) -> Dict[str, float]:
    """Resolve multipliers for a driver style (e.g. 'conservative', 'aggressive')."""
    config = load_driver_config()
    default = config.get("default") or _DEFAULT_MULTIPLIERS
    drivers = config.get("drivers") or {}
    if not driver_style or driver_style not in drivers:
        return dict(default) if isinstance(default, dict) else dict(_DEFAULT_MULTIPLIERS)
    base = dict(default) if isinstance(default, dict) else dict(_DEFAULT_MULTIPLIERS)
    for k, v in drivers[driver_style].items():
        if isinstance(v, (int, float)):
            base[k] = float(v)
    return base


def apply_driver_multipliers(
    degradation: float,
    lap_time: float,
    driver_style: str | None,
) -> tuple[float, float]:
    """Apply driver-style multipliers to degradation and lap time (post-model, no training change)."""
    mult = get_driver_multipliers(driver_style)
    deg_mult = mult.get("degradation_multiplier", 1.0)
    lt_mult = mult.get("lap_time_multiplier", 1.0)
    new_deg = min(1.0, max(0.0, degradation * deg_mult))
    new_lt = lap_time * lt_mult
    return new_deg, new_lt
