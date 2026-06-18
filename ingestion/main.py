import json
from pathlib import Path

import requests

url = "https://prim.iledefrance-mobilites.fr/marketplace/estimated-timetable"

headers = {
    "apikey": "NiuD7zAuOVVQuTzcKX9mswVpd8JGe0s5",
    "Accept": "application/json",
}

params = {
    "LineRef": "ALL",
}

response = requests.get(url, headers=headers, params=params)
data = response.json()

PROJECT_ROOT = Path(__file__).resolve().parent.parent
output_path = PROJECT_ROOT / "data" / "raw" / "response.json"
output_path.parent.mkdir(parents=True, exist_ok=True)

with open(output_path, "w", encoding="utf-8") as f:
    json.dump(data, f)
print(response.status_code)
