from typing import Dict, List
from app.models import Event, EventType


def get_funnel(events: List[Event], store_id: str) -> Dict:
    visitors = {e.visitor_id for e in events if e.event_type in (EventType.ENTRY, EventType.REENTRY)}
    zone_visits = {e.visitor_id for e in events if e.event_type == EventType.ZONE_ENTER}
    queue_visitors = {e.visitor_id for e in events if e.event_type == EventType.BILLING_QUEUE_JOIN}
    purchase_visitors = set()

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
