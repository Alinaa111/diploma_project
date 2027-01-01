import logging
import os
from threading import Lock
from typing import Literal, get_args

from PIL import Image
from pydantic import BaseModel, Field

from . import config

Label = Literal["door", "handrail", "obstacle", "ramp", "stairs"]
logger = logging.getLogger("uvicorn.error")


class Detection(BaseModel):
    class_name: Label
    confidence: float = Field(ge=0, le=1)
    xyxy: tuple[float, float, float, float]


class Analysis(BaseModel):
    width: int
    height: int
    model_version: Literal["YOLO11n-fixed"] = "YOLO11n-fixed"
    detections: list[Detection]


class Detector:
    def __init__(self) -> None:
        if not config.MODEL_PATH.is_file():
            raise FileNotFoundError
        os.environ["YOLO_OFFLINE"] = "true"
        os.environ["YOLO_AUTOINSTALL"] = "false"
        import torch
        from ultralytics import YOLO

        self.model = YOLO(str(config.MODEL_PATH))
        self.names = self.model.names
        expected = set(get_args(Label))
        if (self.model.task != "detect" or len(self.names) != len(expected)
                or set(self.names.values()) != expected):
            raise ValueError("Unexpected detection model or class mapping.")
        self.device = "cpu"
        if config.DEVICE == "cuda" and torch.cuda.is_available():
            try:
                torch.zeros(1, device="cuda").cpu()
                self.device = "cuda:0"
            except RuntimeError:
                logger.warning("CUDA check failed. Using CPU.")
        self.lock = Lock()
        logger.info("Detector ready on %s with classes %s", self.device, self.names)

    def predict(self, image: Image.Image) -> list[Detection]:
        # The shared Ultralytics predictor has mutable per-request state.
        with self.lock:
            try:
                result = self.model.predict(
                    source=image, imgsz=config.IMAGE_SIZE, conf=config.CONFIDENCE,
                    device=self.device, save=False, verbose=False,
                )[0]
                boxes = result.boxes.cpu()
                return [
                    Detection(class_name=self.names[int(label)], confidence=score, xyxy=coords)
                    for label, score, coords in zip(
                        boxes.cls.tolist(), boxes.conf.tolist(), boxes.xyxy.tolist(), strict=True
                    )
                ]
            finally:
                # Release cached batches and results, keeping only the loaded model.
                self.model.predictor = None


def load_detector() -> Detector | None:
    try:
        return Detector()
    except Exception as error:
        logger.error("Detector startup failed (%s). Check weights and classes.",
                     type(error).__name__)
        return None
