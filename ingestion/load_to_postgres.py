import json
import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from config import get_database_url

# 5 colonnes choisies pour raw_transport :
# - line_name          : numero de ligne affiche (ex: 124, M4)
# - direction          : sens du trajet (Aller / Retour)
# - stop_ref           : identifiant de l'arret
# - expected_departure : heure de passage estimee
# - status             : statut (ON_TIME, DELAYED, cancelled...)

JSON_PATH = PROJECT_ROOT / "data" / "raw" / "response.json"

# Limite pour apprendre sans surcharger PostgreSQL (enleve plus tard)
MAX_JOURNEYS = 50


def get_value(field):
    if isinstance(field, dict):
        return field.get("value")
    if isinstance(field, list) and field:
        first = field[0]
        if isinstance(first, dict):
            return first.get("value")
    return field


def extract_rows(data, max_journeys=MAX_JOURNEYS):
    rows = []
    journey_count = 0

    deliveries = data["Siri"]["ServiceDelivery"]["EstimatedTimetableDelivery"]

    for delivery in deliveries:
        for frame in delivery.get("EstimatedJourneyVersionFrame", []):
            for journey in frame.get("EstimatedVehicleJourney", []):
                if journey_count >= max_journeys:
                    return rows

                line_name = get_value(journey.get("PublishedLineName"))
                direction = get_value(journey.get("DirectionRef"))

                estimated_calls = journey.get("EstimatedCalls", [])
                if isinstance(estimated_calls, dict):
                    estimated_calls = estimated_calls.get("EstimatedCall", [])

                for call in estimated_calls:
                    rows.append(
                        {
                            "line_name": line_name,
                            "direction": direction,
                            "stop_ref": get_value(call.get("StopPointRef")),
                            "expected_departure": call.get("ExpectedDepartureTime"),
                            "status": call.get("DepartureStatus"),
                        }
                    )

                journey_count += 1

    return rows


# Etape 1 : connexion PostgreSQL
engine = create_engine(get_database_url())

# Etape 2 : lire le JSON et creer le DataFrame
with open(JSON_PATH, encoding="utf-8") as f:
    data = json.load(f)

rows = extract_rows(data)
df = pd.DataFrame(rows)

print(f"{len(df)} lignes extraites")

# Etape 3 : charger dans PostgreSQL
df.to_sql(
    "raw_transport",
    engine,
    if_exists="replace",
    index=False,
)

print("Table raw_transport mise a jour")
