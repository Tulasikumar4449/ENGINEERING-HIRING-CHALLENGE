# PROMPT:
# Generate tests for the event schema and JSON serialization logic.
# CHANGES MADE: converted the schema test into Pydantic validation checks.
import json
from datetime import datetime
from pathlib import Path

from app.models import Event, EventMetadata, EventType


def test_event_schema_parses():
    payload = {
        "event_id": "123e4567-e89b-12d3-a456-426655440000",
        "store_id": "STORE_BLR_002",
        "camera_id": "CAM_ENTRY_01",
        "visitor_id": "VIS_0001",
        "event_type": "ENTRY",
        "timestamp": datetime.now().isoformat(),
        "zone_id": None,
        "dwell_ms": 0,
        "is_staff": False,
        "confidence": 0.74,
        "metadata": {"session_seq": 1},
    }
    event = Event(**payload)
    assert event.event_type == EventType.ENTRY
    assert event.metadata.session_seq == 1


def test_event_metadata_serialization(tmp_path: Path):
    event = Event(
        event_id="123e4567-e89b-12d3-a456-426655440001",
        store_id="STORE_BLR_002",
        camera_id="CAM_ENTRY_01",
        visitor_id="VIS_0002",
        event_type=EventType.ZONE_ENTER,
        timestamp=datetime.now().isoformat(),
        zone_id="SKINCARE",
        dwell_ms=0,
        is_staff=False,
        confidence=0.9,
        metadata=EventMetadata(session_seq=2),
    )
    path = tmp_path / "event.json"
    path.write_text(event.json(), encoding="utf-8")
    loaded = Event.parse_raw(path.read_text(encoding="utf-8"))
    assert loaded.zone_id == "SKINCARE"
