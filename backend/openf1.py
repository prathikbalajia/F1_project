import requests
import logging
from collections import defaultdict

logger = logging.getLogger(__name__)
OPENF1_STINTS_URL = "https://api.openf1.org/v1/stints"
def get_tyre_compound_stats():
    logger.info(f"Fetching stint data from OpenF1 API: {OPENF1_STINTS_URL}")

    response = requests.get(OPENF1_STINTS_URL, timeout=15)
    response.raise_for_status()
    stints = response.json()

    compound_data = defaultdict(list)

    for stint in stints:
        compound = stint.get("compound")
        lap_start = stint.get("lap_start")
        lap_end = stint.get("lap_end")

        if compound is None or lap_start is None or lap_end is None:
            continue

        try:
            stint_length = lap_end - lap_start
        except TypeError:
            continue

        if stint_length <= 0:
            continue

        compound_data[compound.lower()].append(stint_length)

    defaults = {
        "soft": {"avg_stint_length": 12, "degradation_rate": 0.08},
        "medium": {"avg_stint_length": 20, "degradation_rate": 0.05},
        "hard": {"avg_stint_length": 30, "degradation_rate": 0.03},
        "inter": {"avg_stint_length": 15, "degradation_rate": 0.06},
        "wet": {"avg_stint_length": 18, "degradation_rate": 0.07},
    }

    stats = {}

    for compound, lengths in compound_data.items():
        avg = sum(lengths) / len(lengths)
        stats[compound] = {
            "avg_stint_length": avg,
            "degradation_rate": min(0.1, 1 / avg),
        }


    for compound, fallback in defaults.items():
        stats.setdefault(compound, fallback)

    logger.info("Tyre compound statistics generated")
    return stats
