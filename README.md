# Store Intelligence

A starter repository for the Purplle Tech Challenge 2026 Round 2.

## What this includes

- `pipeline/` – CCTV detection and event generation
- `app/` – FastAPI intelligence layer
- `docs/` – DESIGN.md and CHOICES.md
- `docker-compose.yml` – containerised API runtime

## Quick start

1. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```
2. Run the API locally
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```
3. Run the pipeline against a video clip
   ```bash
   python pipeline/run.py --video clips/STORE_BLR_002_ENTRY.mp4 --store STORE_BLR_002 --camera CAM_ENTRY_01 --output events.jsonl
   ```
   Or use the helper script:
   ```bash
   ./pipeline/run.sh "path/to/clip.mp4" STORE_BLR_002 CAM_ENTRY_01 events.jsonl
   ```
4. Ingest generated events
   ```bash
   curl -X POST "http://localhost:8000/events/ingest" -H "Content-Type: application/json" -d @events.jsonl
   ```
5. Query metrics
   ```bash
   curl "http://localhost:8000/stores/STORE_BLR_002/metrics"
   ```

## Notes

- The detection pipeline uses YOLOv8 if available, otherwise OpenCV HOG person detection.
- `pipeline/run.py` produces structured events in a JSONL file.
- The API stores events in memory for this starter version; it is easy to replace with SQLite.
