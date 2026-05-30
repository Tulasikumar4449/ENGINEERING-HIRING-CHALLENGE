# PROMPT:
# Generate an anomaly detection unit test for billing queue spike logic.
# CHANGES MADE: created a sample billing queue event and asserted the spike anomaly output.
from app.anomalies import get_anomalies
from app.models import Event, EventMetadata, EventType
from datetime import datetime


def test_get_anomalies_reports_queue_spike():
    events = [
        Event(
            event_id="1",
            store_id="STORE_BLR_002",
            camera_id="CAM_1",
            visitor_id="VIS_0001",
            event_type=EventType.BILLING_QUEUE_JOIN,
            timestamp=datetime.now().isoformat(),
            zone_id="BILLING",
            dwell_ms=0,
            is_staff=False,
            confidence=0.8,
            metadata=EventMetadata(queue_depth=10, session_seq=1),
        )
    ]
    anomalies = get_anomalies(events, "STORE_BLR_002")
    assert any(a["type"] == "BILLING_QUEUE_SPIKE" for a in anomalies["anomalies"])
