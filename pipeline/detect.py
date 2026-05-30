import json
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np

try:
    from ultralytics import YOLO
except ImportError:
    YOLO = None

from pipeline.tracker import CentroidTracker

class DetectionPipeline:
    def __init__(self, store_layout_path: Path):
        self.layout = self._load_layout(store_layout_path)
        self.tracker = CentroidTracker(max_disappeared=12, max_distance=80)
        self.track_states: Dict[int, Dict] = {}
        self.model = self._load_model()

    def _load_layout(self, path: Path) -> Dict:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def _load_model(self):
        if YOLO is not None:
            return YOLO("yolov8n.pt")
        return None

    def detect_people(self, frame: np.ndarray) -> List[Tuple[int, int, int, int, float]]:
        if self.model is not None:
            results = self.model(frame)[0]
            detections = []
            for box, cls, conf in zip(results.boxes.xyxy, results.boxes.cls, results.boxes.conf):
                if int(cls.item()) == 0:
                    x1, y1, x2, y2 = box.tolist()
                    detections.append((int(x1), int(y1), int(x2 - x1), int(y2 - y1), float(conf.item())))
            return detections

        return self._detect_people_hog(frame)

    def _detect_people_hog(self, frame: np.ndarray) -> List[Tuple[int, int, int, int, float]]:
        hog = cv2.HOGDescriptor()
        hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
        rects, weights = hog.detectMultiScale(frame, winStride=(8, 8), padding=(16, 16), scale=1.05)
        return [(int(x), int(y), int(w), int(h), float(wt)) for (x, y, w, h), wt in zip(rects, weights)]

    def _camera_zones(self, store_id: str, camera_id: str) -> List[Dict]:
        store = self.layout.get(store_id, {})
        cameras = store.get("cameras", {})
        return cameras.get(camera_id, {}).get("zones", [])

    def _zone_for_point(self, zones: List[Dict], point: Tuple[int, int]) -> Optional[str]:
        x, y = point
        for zone in zones:
            rect = zone.get("rect")
            if rect is None:
                continue
            x1, y1, x2, y2 = rect
            if x1 <= x <= x2 and y1 <= y <= y2:
                return zone.get("zone_id")
        return None

    def process_clip(self, video_path: Path, store_id: str, camera_id: str, output_path: Path) -> None:
        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            raise RuntimeError(f"Unable to open video: {video_path}")

        fps = cap.get(cv2.CAP_PROP_FPS) or 15.0
        frame_delta = 1.0 / fps
        zones = self._camera_zones(store_id, camera_id)
        events: List[Dict] = []
        frame_index = 0
        capture_start = datetime.now(timezone.utc)

        while True:
            has_frame, frame = cap.read()
            if not has_frame:
                break
            frame_index += 1
            height, width = frame.shape[:2]
            detections = self.detect_people(frame)
            track_objects = self.tracker.update([(x, y, w, h) for x, y, w, h, _ in detections])
            event_time = capture_start + timedelta(seconds=frame_index * frame_delta)
            event_timestamp = event_time.isoformat()

            for track_id, bbox in track_objects.items():
                x, y, w, h = bbox
                center = (x + w // 2, y + h // 2)
                prev = self.track_states.get(track_id, {})
                zone_id = self._zone_for_point(zones, center)
                if "first_seen" not in prev:
                    prev["first_seen"] = event_time
                    prev["last_seen"] = event_time
                    prev["zone_id"] = zone_id
                    prev["visitor_id"] = f"VIS_{track_id:04d}"
                    prev["entry_count"] = 1
                    prev["event_seq"] = 1
                    prev["session_seq"] = 1
                    self.track_states[track_id] = prev
                    events.append(self._make_event(store_id, camera_id, prev["visitor_id"], "ENTRY", event_timestamp, None, 0, False, 1.0, {"session_seq": prev["session_seq"]}))
                    if zone_id:
                        events.append(self._make_event(store_id, camera_id, prev["visitor_id"], "ZONE_ENTER", event_timestamp, zone_id, 0, False, 0.95, {"session_seq": prev["session_seq"]}))
                else:
                    prev["last_seen"] = event_time
                if zone_id != prev.get("zone_id"):
                    if prev.get("zone_id"):
                        events.append(self._make_event(store_id, camera_id, prev["visitor_id"], "ZONE_EXIT", event_timestamp, prev["zone_id"], 0, False, 0.9, {"session_seq": prev["session_seq"]}))
                    if zone_id:
                        prev["session_seq"] += 1
                        events.append(self._make_event(store_id, camera_id, prev["visitor_id"], "ZONE_ENTER", event_timestamp, zone_id, 0, False, 0.95, {"session_seq": prev["session_seq"]}))
                    prev["zone_id"] = zone_id
                dwell_ms = int((event_time - prev["first_seen"]).total_seconds() * 1000)
                if zone_id and dwell_ms >= 30000 and dwell_ms % 30000 < frame_delta * 1000:
                    events.append(self._make_event(store_id, camera_id, prev["visitor_id"], "ZONE_DWELL", event_timestamp, zone_id, 30000, False, 0.9, {"session_seq": prev["session_seq"]}))

        cap.release()
        with output_path.open("w", encoding="utf-8") as f:
            for event in events:
                f.write(json.dumps(event) + "\n")

    def _make_event(
        self,
        store_id: str,
        camera_id: str,
        visitor_id: str,
        event_type: str,
        timestamp: str,
        zone_id: Optional[str],
        dwell_ms: int,
        is_staff: bool,
        confidence: float,
        metadata: Dict,
    ) -> Dict:
        return {
            "event_id": str(uuid.uuid4()),
            "store_id": store_id,
            "camera_id": camera_id,
            "visitor_id": visitor_id,
            "event_type": event_type,
            "timestamp": timestamp,
            "zone_id": zone_id,
            "dwell_ms": dwell_ms,
            "is_staff": is_staff,
            "confidence": confidence,
            "metadata": metadata,
        }
