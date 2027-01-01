import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
MODEL_PATH = ROOT / os.getenv("MODEL_PATH", "models/best.pt")
CONFIDENCE = float(os.getenv("CONFIDENCE", "0.20"))
IMAGE_SIZE = int(os.getenv("IMAGE_SIZE", "640"))
DEVICE = os.getenv("DEVICE", "cpu")
ORIGINS = [origin.strip() for origin in os.getenv(
    "CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000"
).split(",")]
MAX_BYTES = 10 * 1024 * 1024
MAX_PIXELS = 24_000_000

if not 0 <= CONFIDENCE <= 1 or IMAGE_SIZE <= 0 or DEVICE not in {"cpu", "cuda"}:
    raise ValueError("Check CONFIDENCE, IMAGE_SIZE and DEVICE.")
