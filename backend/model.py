import numpy as np
from typing import Dict, Tuple
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
import logging

from openf1 import get_tyre_compound_stats

logger = logging.getLogger(__name__)


def encode_tyre_compound(compound: str) -> int:
    compound = compound.lower()
    return {
        "soft": 1,
        "medium": 2,
        "hard": 3,
        "inter": 4,
        "wet": 5
    }.get(compound, 2)


def create_training_data() -> Tuple[np.ndarray, np.ndarray]:
    compound_stats = get_tyre_compound_stats()

    training_examples = []
    degradation_values = []

    for compound, stats in compound_stats.items():
        if not stats:
            continue

        degradation_rate = stats.get("degradation_rate", 0.02)
        avg_stint_length = stats.get("avg_stint_length", 20)

        if avg_stint_length <= 0:
            continue

        compound_encoded = encode_tyre_compound(compound)

        for stint_lap in range(1, int(avg_stint_length * 1.5) + 1):
            for track_temp in range(20, 50, 5):
                for air_temp in range(15, 35, 5):
                    for humidity in range(30, 80, 10):
                        for rain_intensity in [0.0, 0.2, 0.5, 0.8, 1.0]:

                            age_factor = stint_lap / avg_stint_length
                            temp_factor = 1 + (track_temp - 25) / 100

                            if rain_intensity > 0:
                                rain_factor = 1.2 if compound in ["inter", "wet"] else 1.5
                            else:
                                rain_factor = 1.0

                            degradation = degradation_rate * age_factor * temp_factor * rain_factor * 10
                            degradation = min(1.0, max(0.0, degradation))

                            training_examples.append([
                                compound_encoded,
                                stint_lap,
                                track_temp,
                                air_temp,
                                humidity,
                                rain_intensity
                            ])

                            degradation_values.append(degradation)

    return np.array(training_examples), np.array(degradation_values)


class TyreDegradationModel:
    def __init__(self):
        self.model = LinearRegression()
        self.scaler = StandardScaler()
        self.is_trained = False

    def train(self):
        X, y = create_training_data()
        X_scaled = self.scaler.fit_transform(X)
        self.model.fit(X_scaled, y)
        self.is_trained = True

    def predict_degradation(
        self,
        tyre_compound: str,
        stint_lap: int,
        track_temp: float,
        air_temp: float,
        humidity: float,
        rain_intensity: float
    ) -> float:
        if not self.is_trained:
            self.train()

        features = np.array([[
            encode_tyre_compound(tyre_compound),
            stint_lap,
            track_temp,
            air_temp,
            humidity,
            rain_intensity
        ]])

        features_scaled = self.scaler.transform(features)
        value = self.model.predict(features_scaled)[0]
        return float(min(1.0, max(0.0, value)))

    def predict_lap_time(
        self,
        base_lap_time: float,
        degradation: float,
        track_temp: float,
        rain_intensity: float
    ) -> float:
        return float(
            base_lap_time
            + degradation * 5.0
            + (track_temp - 25) * 0.05
            + rain_intensity * 10.0
        )


_model_instance = None


def get_model() -> TyreDegradationModel:
    global _model_instance
    if _model_instance is None:
        _model_instance = TyreDegradationModel()
        _model_instance.train()
    return _model_instance


def predict_strategy(
    lap_number: int,
    stint_lap: int,
    tyre_compound: str,
    track_temp: float,
    air_temp: float,
    humidity: float,
    rain_intensity: float
) -> Dict[str, float]:

    model = get_model()

    degradation = model.predict_degradation(
        tyre_compound,
        stint_lap,
        track_temp,
        air_temp,
        humidity,
        rain_intensity
    )

    lap_time = model.predict_lap_time(
        90.0,
        degradation,
        track_temp,
        rain_intensity
    )

    return {
        "predicted_degradation": degradation,
        "expected_lap_time": lap_time
    }
