from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional
from app.models import Event, EventType

_event_store: List[Event] = []
_event_ids: set = set()


def get_store_events(store_id: Optional[str]) -> List[Event]:
    if store_id is None:
        return [e for e in _event_store if not e.is_staff]
    return [e for e in _event_store if e.store_id == store_id and not e.is_staff]

def ingest_events(events: List[Event]) -> Dict[str, int]:
    ingested = 0
    duplicates = 0
    for event in events:
        if event.event_id in _event_ids:
            duplicates += 1
            continue
        _event_store.append(event)
        _event_ids.add(event.event_id)
        ingested += 1
    return {"ingested": ingested, "duplicates": duplicates, "total_stored": len(_event_store)}

def _store_events(store_id: str) -> List[Event]:
    return [e for e in _event_store if e.store_id == store_id and not e.is_staff]

def get_metrics(store_id: str) -> Dict:
    events = _store_events(store_id)
    visitors = {e.visitor_id for e in events if e.event_type in (EventType.ENTRY, EventType.REENTRY)}
    dwell_times = [e.dwell_ms for e in events if e.event_type == EventType.ZONE_DWELL]
    billing_joins = [e for e in events if e.event_type == EventType.BILLING_QUEUE_JOIN]
    purchases = 0
    if visitors:
        conversion = round(purchases / len(visitors), 4)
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

def get_funnel(store_id: str) -> Dict:
    events = _store_events(store_id)
    visitors = {e.visitor_id for e in events if e.event_type in (EventType.ENTRY, EventType.REENTRY)}
    zone_visits = {e.visitor_id for e in events if e.event_type == EventType.ZONE_ENTER}
    queue_visitors = {e.visitor_id for e in events if e.event_type == EventType.BILLING_QUEUE_JOIN}
    purchase_visitors = set()  # placeholder; requires POS correlation
    def pct(part, whole):
        return round((len(part) / max(len(whole), 1)) * 100, 2)
    return {
        "store_id": store_id,
        "entry": len(visitors),
        "zone_visit": len(zone_visits),
        "billing_queue": len(queue_visitors),
        "purchase": len(purchase_visitors),
        "drop_off": {
            "entry_to_zone": pct(visitors - zone_visits, visitors),
            "zone_to_queue": pct(zone_visits - queue_visitors, zone_visits),
            "queue_to_purchase": pct(queue_visitors - purchase_visitors, queue_visitors),
        },
    }

def get_heatmap(store_id: str) -> Dict:
    events = _store_events(store_id)
    zone_counts = {}
    zone_dwell = {}
    for event in events:
        if event.zone_id:
            zone_counts[event.zone_id] = zone_counts.get(event.zone_id, 0) + 1
            if event.event_type == EventType.ZONE_DWELL:
                zone_dwell[event.zone_id] = zone_dwell.get(event.zone_id, 0) + event.dwell_ms
    heatmap = []
    for zone, count in zone_counts.items():
        avg_dwell = int(zone_dwell.get(zone, 0) / count) if count else 0
        heatmap.append({"zone_id": zone, "count": count, "avg_dwell_ms": avg_dwell})
    return {"store_id": store_id, "heatmap": heatmap, "data_confidence": len(events) >= 20}

def get_anomalies(store_id: str) -> Dict:
    events = _store_events(store_id)
    queue_depths = [e.metadata.queue_depth or 0 for e in events if e.event_type == EventType.BILLING_QUEUE_JOIN]
    anomalies = []
    if queue_depths and max(queue_depths) > 8:
        anomalies.append({"type": "BILLING_QUEUE_SPIKE", "severity": "WARN", "suggested_action": "Open another billing counter."})
    return {"store_id": store_id, "anomalies": anomalies}

def get_health() -> Dict:
    if not _event_store:
        return {"status": "ok", "last_event_timestamp": None, "stale_feed": False}
    latest = max(e.timestamp for e in _event_store)
    stale = datetime.now(timezone.utc) - latest > timedelta(minutes=10)
    return {"status": "ok", "last_event_timestamp": latest.isoformat(), "stale_feed": stale}
