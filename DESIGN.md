# DESIGN

This repository is structured to support an end-to-end retail intelligence pipeline.

## Architecture overview

- `pipeline/` reads raw CCTV clips, detects people, tracks visitors, and emits structured events.
- `app/` ingests events, computes real-time metrics, and exposes REST endpoints for analytics.
- `docker-compose.yml` and `Dockerfile` containerise the API for production-style deployment.

## AI-Assisted Decisions

1. Detection model selection
   - Initial plan: use Ultralytics YOLOv8 for person detection because it provides good accuracy and a simple Python API.
   - Fallback: OpenCV HOG person detector when the YOLO model is unavailable.
2. Tracking and visitor session assignment
   - Used a centroid tracker to assign stable visitor IDs between frames.
   - Chose this approach because it is lightweight and suitable for a first-pass implementation.
3. Zone and event generation
   - Designed a simple zone-mapping strategy based on bounding-box center locations and configuration in `store_layout.json`.
   - This keeps the detection pipeline modular and easy to adapt to real layout definitions.
