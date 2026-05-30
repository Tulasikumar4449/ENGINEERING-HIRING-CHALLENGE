from typing import Dict, List
from app.models import Event, EventType


def get_anomalies(events: List[Event], store_id: str) -> Dict:
    queue_depths = [e.metadata.queue_depth or 0 for e in events if e.event_type == EventType.BILLING_QUEUE_JOIN]
    anomalies = []
    if queue_depths and max(queue_depths) > 8:
        anomalies.append({
            "type": "BILLING_QUEUE_SPIKE",
            "severity": "WARN",
            "suggested_action": "Open another billing counter.",
        })
    return {"store_id": store_id, "anomalies": anomalies}
