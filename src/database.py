import json
from pathlib import Path
from datetime import datetime, timezone

DB_FILE = Path("database.json")

def load_database():
    if not DB_FILE.exists():
        return {"active": [], "last_check": None}

    try:
        return json.loads(DB_FILE.read_text(encoding="utf-8-sig"))
    except (json.JSONDecodeError, OSError):
        return {"active": [], "last_check": None}


def save_database(data):
    data["last_check"] = datetime.now(timezone.utc).isoformat()
    DB_FILE.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )
