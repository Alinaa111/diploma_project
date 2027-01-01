"""Run against a local Uvicorn instance with approved private samples."""
from pathlib import Path

import httpx
from PIL import Image, ImageOps

from app.detection import Analysis

photos = sorted(Path("reference/test_images").glob("*"))
photos = [p for p in photos if p.suffix.lower() in {".jpg", ".jpeg", ".png"}]
assert photos, "No local samples"
with httpx.Client(base_url="http://localhost:8000", trust_env=False, timeout=180) as api:
    assert "SwaggerUIBundle" in api.get("/docs").raise_for_status().text
    assert "/api/v1/analyze" in api.get("/openapi.json").json()["paths"]
    health = api.get("/health").raise_for_status().json()
    print(health)
    assert health["model_loaded"]
    for index, path in enumerate(photos, 1):
        with path.open("rb") as photo:
            response = api.post("/api/v1/analyze", files={"file": ("sample", photo)})
        result = Analysis.model_validate(response.raise_for_status().json())
        with Image.open(path) as image:
            assert ImageOps.exif_transpose(image).size == (result.width, result.height)
        for box in result.detections:
            x1, y1, x2, y2 = box.xyxy
            assert 0 <= x1 < x2 <= result.width and 0 <= y1 < y2 <= result.height
        print(index, result.width, result.height, response.headers["Server-Timing"],
              [box.class_name for box in result.detections])
