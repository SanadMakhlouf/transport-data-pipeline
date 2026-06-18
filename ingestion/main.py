import json
import sys
from pathlib import Path

import requests

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from config import get_api_key

URL = "https://prim.iledefrance-mobilites.fr/marketplace/estimated-timetable"

headers = {
    "apikey": get_api_key(),
    "Accept": "application/json",
}

params = {
    "LineRef": "ALL",
}

response = requests.get(URL, headers=headers, params=params)
response.raise_for_status()
data = response.json()

output_path = PROJECT_ROOT / "data" / "raw" / "response.json"
output_path.parent.mkdir(parents=True, exist_ok=True)

with open(output_path, "w", encoding="utf-8") as f:
    json.dump(data, f)

print(response.status_code)
