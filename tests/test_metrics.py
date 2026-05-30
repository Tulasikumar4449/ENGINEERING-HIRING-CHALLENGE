# PROMPT:
# Generate a metrics unit test that validates aggregated visitor and dwell behavior.
# CHANGES MADE: added a minimal sample event list and asserted average dwell output.
from datetime import datetime
from app.metrics import get_metrics
from app.models import Event, EventMetadata, EventType


def test_get_metrics_returns_expected_keys():
    events = [
        Event(
            event_id="1",
            store_id="STORE_BLR_002",
            camera_id="CAM_1",
            visitor_id="VIS_0001",
            event_type=EventType.ENTRY,
            timestamp=datetime.now().isoformat(),
            zone_id=None,
            dwell_ms=0,
            is_staff=False,
            confidence=0.8,
            metadata=EventMetadata(session_seq=1),
        ),
        Event(
            event_id="2",
            store_id="STORE_BLR_002",
            camera_id="CAM_1",
            visitor_id="VIS_0001",
            event_type=EventType.ZONE_DWELL,
            timestamp=datetime.now().isoformat(),
            zone_id="SKINCARE",
            dwell_ms=30000,
            is_staff=False,
            confidence=0.9,
            metadata=EventMetadata(session_seq=2),
        ),
    ]
    metrics = get_metrics(events, "STORE_BLR_002")
    assert metrics["store_id"] == "STORE_BLR_002"
    assert metrics["unique_visitors"] == 1
    assert metrics["avg_dwell_ms"] == 30000

