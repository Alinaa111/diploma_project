from contextlib import asynccontextmanager
from time import perf_counter
from typing import AsyncIterator

from fastapi import FastAPI, HTTPException, Request, Response, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import MAX_BYTES, ORIGINS
from .detection import Analysis, Detector, load_detector
from .image_validation import decode_image


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    app.state.detector = load_detector()
    yield
    app.state.detector = None


app = FastAPI(title="QolJet", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware, allow_origins=ORIGINS, allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"], expose_headers=["Server-Timing"],
)


@app.exception_handler(RequestValidationError)
async def invalid_upload(request: Request, error: RequestValidationError) -> JSONResponse:
    return JSONResponse({"detail": "Provide an image in multipart field 'file'."}, 422)


@app.get("/health")
def health(request: Request) -> dict[str, str | bool]:
    ready = request.app.state.detector is not None
    return {"status": "ok" if ready else "degraded", "model_loaded": ready}


@app.post("/api/v1/analyze")
def analyze(request: Request, file: UploadFile, response: Response) -> Analysis:
    # FastAPI runs normal def endpoints in a worker thread.
    detector: Detector | None = request.app.state.detector
    if detector is None:
        raise HTTPException(503, "Detection model unavailable.")
    with decode_image(file.file.read(MAX_BYTES + 1)) as image:
        start = perf_counter()
        try:
            detections = detector.predict(image)
            for detection in detections:
                left, top, right, bottom = detection.xyxy
                if not (0 <= left < right <= image.width and 0 <= top < bottom <= image.height):
                    raise ValueError("Invalid box.")
            result = Analysis(width=image.width, height=image.height, detections=detections)
        except Exception:
            raise HTTPException(503, "Image analysis failed. Please retry.") from None
        response.headers["Server-Timing"] = f"inference;dur={(perf_counter()-start)*1000:.2f}"
        response.headers["Cache-Control"] = "no-store"
        return result
