from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from app.ingestion import ingest_events, get_store_events
from app.models import IngestRequest, Event
from app.metrics import get_metrics
from app.funnel import get_funnel
from app.heatmap import get_heatmap
from app.anomalies import get_anomalies
from app.health import get_health
import json

app = FastAPI(title="Store Intelligence API")

@app.post("/events/ingest")
async def events_ingest(request: Request):
    raw_body = await request.body()
    if not raw_body:
        raise HTTPException(status_code=400, detail="Request body must not be empty")

    content_type = request.headers.get("content-type", "")
    events = []

    if "jsonl" in content_type.lower():
        payload_text = raw_body.decode("utf-8")
        for idx, line in enumerate(payload_text.splitlines(), start=1):
            if not line.strip():
                continue
            try:
                events.append(Event.parse_raw(line))
            except Exception as exc:
                raise HTTPException(status_code=400, detail=f"Invalid JSONL event on line {idx}: {exc}")
    else:
        try:
            parsed = json.loads(raw_body)
        except json.JSONDecodeError as exc:
            raise HTTPException(status_code=400, detail=f"Invalid JSON: {exc}")

        if isinstance(parsed, dict) and "events" in parsed:
            try:
                events = IngestRequest(**parsed).events
            except Exception as exc:
                raise HTTPException(status_code=400, detail=str(exc))
        elif isinstance(parsed, list):
            try:
                events = [Event.parse_obj(item) for item in parsed]
            except Exception as exc:
                raise HTTPException(status_code=400, detail=str(exc))
        else:
            raise HTTPException(status_code=400, detail="Request body must be JSON with an 'events' array, a list of events, or JSONL lines.")

    result = ingest_events(events)
    return JSONResponse(status_code=200, content=result)

@app.get("/stores/{store_id}/metrics")
async def store_metrics(store_id: str):
    events = get_store_events(store_id)
    return get_metrics(events, store_id)

@app.get("/stores/{store_id}/funnel")
async def store_funnel(store_id: str):
    events = get_store_events(store_id)
    return get_funnel(events, store_id)

@app.get("/stores/{store_id}/heatmap")
async def store_heatmap(store_id: str):
    events = get_store_events(store_id)
    return get_heatmap(events, store_id)

@app.get("/stores/{store_id}/anomalies")
async def store_anomalies(store_id: str):
    events = get_store_events(store_id)
    return get_anomalies(events, store_id)

@app.get("/health")
async def health():
    events = get_store_events(None)
    return get_health(events)
