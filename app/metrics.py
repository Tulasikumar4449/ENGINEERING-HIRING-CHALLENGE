from datetime import datetime, timezone
from typing import Dict, List
from app.models import Event, EventType


def get_metrics(events: List[Event], store_id: str) -> Dict:
    visitors = {e.visitor_id for e in events if e.event_type in (EventType.ENTRY, EventType.REENTRY)}
    dwell_times = [e.dwell_ms for e in events if e.event_type == EventType.ZONE_DWELL]
    billing_joins = [e for e in events if e.event_type == EventType.BILLING_QUEUE_JOIN]

    if visitors:
        conversion = 0.0
    else:
        conversion = 0.0

    return {
        "store_id": store_id,
        "unique_visitors": len(visitors),
        "conversion_rate": conversion,
        "avg_dwell_ms": int(sum(dwell_times) / len(dwell_times)) if dwell_times else 0,
        "queue_depth": max((e.metadata.queue_depth or 0) for e in billing_joins) if billing_joins else 0,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
