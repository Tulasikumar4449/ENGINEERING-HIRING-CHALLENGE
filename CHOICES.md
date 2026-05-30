# CHOICES

## 1. Detection model

Options considered:
- YOLOv8 / YOLOv9
- OpenCV HOG person detector
- MediaPipe / RT-DETR

AI suggestion:
- Use YOLOv8 as a strong baseline for people detection with minimal setup.

Choice:
- YOLOv8 if available, with OpenCV HOG fallback.

Why:
- YOLOv8 provides robust detection for retail CCTV imagery.
- Fallback support ensures the pipeline can still run in environments without the model package.

## 2. Event schema rationale

Options considered:
- Minimal event schema with only timestamps and object IDs
- Full schema matching the challenge expectations

AI suggestion:
- Keep the schema close to the challenge required fields and support metadata for queue depth and session position.

Choice:
- Emit events with `event_id`, `store_id`, `camera_id`, `visitor_id`, `event_type`, `timestamp`, `zone_id`, `dwell_ms`, `is_staff`, `confidence`, and `metadata`.

Why:
- This schema is compatible with the challenge and supports downstream analytics for metrics, funnels, and heatmaps.

## 3. API architecture choice

Options considered:
- In-memory event store
- SQLite-backed persistent store
- PostgreSQL / external database

AI suggestion:
- Start with in-memory storage for fast iteration, then add persistence as needed.

Choice:
- In-memory event ingestion for the starter solution.

Why:
- It allows the API to be fully functional immediately.
- The design is isolated so persistence can be added later without changing endpoint behavior.
