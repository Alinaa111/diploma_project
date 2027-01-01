# QolJet backend | QOL-20

This local Capstone prototype finds visual cues in a private entrance photograph.
Detections cannot establish compliance, slope, clear width or safe passage.
An empty list leaves accessibility unknown.

## Run on Windows

From the repository root, use PowerShell. Skip environment creation if a
compatible backend/.venv exists.

```powershell
Set-Location backend
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Before startup, copy the trusted Colab artifact
`content/results/accessibility_yolo11_fixed/weights/best.pt` to
`backend/models/best.pt`. Never load untrusted weights or commit them.
Optional settings can be copied from .env.example to .env. Restart after
changes. CPU is the default. DEVICE=cuda requires a compatible PyTorch
installation and GPU. The startup check falls back to CPU if CUDA is unavailable.
IMAGE_SIZE=640 controls inference preprocessing. CONFIDENCE=0.20 is a demo
threshold separate from research evaluation. CORS_ORIGINS lists allowed
Flutter origins on port 3000, separated by commas.

## Design

- app/main.py starts one detector per Uvicorn worker and defines both routes.
  Synchronous handlers run in FastAPI's thread pool to keep the event loop free.
- app/config.py reads environment settings. app/image_validation.py checks
  actual bytes with Pillow, verifies and decodes the image, applies EXIF
  orientation and converts to RGB.
- app/detection.py uses Ultralytics YOLO11n and PyTorch. It checks the five
  labels against model.names and uses those IDs for inference. A lock protects
  mutable prediction state. Discarding the predictor after each request releases
  cached images at the cost of repeated setup. Pydantic describes the output.
- tests/test_api.py uses pytest and FastAPI TestClient with synthetic inputs.
  smoke.py uses HTTPX and the live server. See TEST_RESULTS.md and AI_LOG.md.

## HTTP API

Open http://localhost:8000/docs on the server computer. GET /health returns
`{"status":"ok","model_loaded":true}` when loaded or
`{"status":"degraded","model_loaded":false}` on startup failure.

For POST /api/v1/analyze select **Try it out**, choose a JPEG or PNG for
**file** and click **Execute**. Alternatively, from backend in a second terminal
run the following with an approved sample.

```powershell
curl.exe -F "file=@reference/test_images/building32_001.jpg" http://localhost:8000/api/v1/analyze
.\.venv\Scripts\python.exe smoke.py
```

Use python-multipart with the client-generated multipart/form-data boundary.
Illustrative HTTP 200 schema from the shared agreement

```json
{"width":1280,"height":720,"model_version":"YOLO11n-fixed","detections":[
  {"class_name":"ramp","confidence":0.87,"xyxy":[100,120,400,350]}
]}
```

Labels are door, handrail, obstacle, ramp and stairs. Confidence ranges from
0 to 1. Coordinates are left, top, right, bottom in oriented original pixels.
Scale to the displayed image and add any padding. An empty successful result
has the same fields with `"detections":[]`. Server-Timing reports milliseconds
including lock wait, predictor setup, prediction and result checks.

## Validation and limits

Errors have a detail string, e.g. `{"detail":"The uploaded file is empty."}`.

| HTTP | Meaning |
| --- | --- |
| 400 | Empty, unrecognizable or corrupt data |
| 413 | Over 10 MiB (10,485,760 bytes) or 24 million pixels |
| 415 | Recognized unsupported format |
| 422 | Missing field or oriented dimensions below 640 by 480 |
| 503 | Model unavailable or analysis failed |

No photo database, publishing, external image service or saved predictions.
Multipart parsing can spool large files to temporary storage until request
cleanup. The file limit is checked after parsing. Keep this single-worker demo
on loopback. Public deployment would need request limits before parsing and
concurrency controls. Swagger UI assets may require internet access.
Flutter rendering and accessibility checks are separate integration work.
