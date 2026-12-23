"""Shared definitions from questions.md and the cost sheet.

Night is 00:00–04:00 IST, so hours 0, 1, 2, and 3. Hour 4 is day.
Launch is 28 September 2026, 00:00 IST.
"""

from datetime import datetime
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")
UTC = ZoneInfo("UTC")

LAUNCH_AT_IST = datetime(2026, 9, 28, 0, 0, tzinfo=IST)
NIGHT_HOURS = (0, 1, 2, 3)

# Spellings seen in orders.csv, folded to the four cities on stores.csv.
CITY_CANONICAL = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad",
}
