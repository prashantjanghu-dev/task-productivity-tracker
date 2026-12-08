"""Central configuration: allowed values, limits, and priority rules."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "tasks.csv"
CHART_DIR = BASE_DIR / "outputs" / "charts"
DATE_FMT = "%Y-%m-%d"

CATEGORIES = ["Work", "Study", "Personal", "Health", "Finance", "Other"]
PRIORITIES = ["High", "Medium", "Low"]
STATUSES = ["Pending", "In Progress", "Completed"]

TITLE_MAX = 100
DESC_MAX = 300
MINUTES_MIN = 1
MINUTES_MAX = 1440  # one day

# Priority rule (used when the user does not choose a priority):
#   due within 1 day  -> High, within 3 days -> Medium, otherwise Low
PRIORITY_RULES = [(1, "High"), (3, "Medium")]
DEFAULT_PRIORITY = "Low"
PRIORITY_WEIGHT = {"High": 3, "Medium": 2, "Low": 1}
