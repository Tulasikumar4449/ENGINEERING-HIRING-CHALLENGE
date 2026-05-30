from datetime import datetime, timedelta, timezone
from typing import Dict, List
from app.models import Event


def get_health(events: List[Event]) -> Dict:
    if not events:
        return {"status": "ok", "last_event_timestamp": None, "stale_feed": False}
    latest = max(e.timestamp for e in events)
    stale = datetime.now(timezone.utc) - latest > timedelta(minutes=10)
    return {"status": "ok", "last_event_timestamp": latest.isoformat(), "stale_feed": stale}
