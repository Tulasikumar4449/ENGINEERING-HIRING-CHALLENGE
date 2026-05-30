from typing import Dict, List
from app.models import Event, EventType


def get_heatmap(events: List[Event], store_id: str) -> Dict:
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
