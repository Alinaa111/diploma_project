from io import BytesIO
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app import config, main
from app.detection import Detection


def picture(fmt="JPEG", size=(640, 480), rotate=False):
    buffer = BytesIO()
    options = {}
    if rotate:
        exif = Image.Exif()
        exif[274] = 6
        options["exif"] = exif
    Image.new("RGB", size).save(buffer, fmt, **options)
    return buffer.getvalue()


def upload(client, data):
    return client.post("/api/v1/analyze", files={"file": ("sample.jpg", data, "image/jpeg")})


@pytest.fixture
def client(monkeypatch):
    detector = Mock()
    detector.predict.return_value = []
    loader = Mock(return_value=detector)
    monkeypatch.setattr(main, "load_detector", loader)
    with TestClient(main.app) as api:
        yield api
    loader.assert_called_once()


def test_health(client):
    assert client.get("/health").json() == {"status": "ok", "model_loaded": True}


@pytest.mark.parametrize("fmt", ["JPEG", "PNG"])
def test_empty_result(client, fmt):
    response = upload(client, picture(fmt))
    assert response.status_code == 200
    assert response.json() == dict(width=640, height=480, model_version="YOLO11n-fixed",
                                   detections=[])
    assert "inference;dur=" in response.headers["Server-Timing"]


def test_orientation_and_multiple_boxes(client):
    boxes = [
        Detection(class_name="door", confidence=0.8, xyxy=(0, 0, 640, 480)),
        Detection(class_name="stairs", confidence=0.3, xyxy=(1, 2, 3, 4)),
    ]
    detector = main.app.state.detector
    detector.predict.return_value = boxes
    result = upload(client, picture(size=(480, 640), rotate=True)).json()
    assert (result["width"], result["height"]) == (640, 480)
    assert detector.predict.call_args.args[0].size == (640, 480)
    assert result["detections"] == [box.model_dump(mode="json") for box in boxes]


@pytest.mark.parametrize("data,status", [
    (b"", 400), (picture("GIF"), 415), (picture()[:-500], 400),
    (b"garbage", 400), (picture(size=(639, 480)), 422),
    (picture(size=(640, 479)), 422), (bytes(config.MAX_BYTES + 1), 413),
], ids=["empty", "gif", "truncated", "unknown", "width", "height", "oversize"])
def test_invalid(client, data, status):
    response = upload(client, data)
    assert response.status_code == status
    assert isinstance(response.json()["detail"], str)
    main.app.state.detector.predict.assert_not_called()


def test_pixel_limit(client, monkeypatch):
    monkeypatch.setattr("app.image_validation.MAX_PIXELS", 100)
    assert upload(client, picture()).status_code == 413


def test_missing_field(client):
    assert client.post("/api/v1/analyze").status_code == 422


def test_missing_weights(monkeypatch, tmp_path):
    monkeypatch.setattr(config, "MODEL_PATH", tmp_path / "missing.pt")
    with TestClient(main.app) as api:
        assert api.get("/health").json() == {"status": "degraded", "model_loaded": False}
        assert upload(api, picture()).status_code == 503


def test_error_privacy(client):
    main.app.state.detector.predict.side_effect = RuntimeError("private path")
    response = upload(client, picture())
    assert response.status_code == 503
    assert "private" not in response.text


@pytest.mark.parametrize("coords", [(-1, 0, 10, 10), (0, 0, 641, 10), (5, 0, 4, 10)])
def test_invalid_box(client, coords):
    main.app.state.detector.predict.return_value = [
        Detection(class_name="door", confidence=1, xyxy=coords)
    ]
    assert upload(client, picture()).status_code == 503


@pytest.mark.parametrize("origin", config.ORIGINS)
def test_cors(client, origin):
    response = client.options("/api/v1/analyze", headers={
        "Origin": origin, "Access-Control-Request-Method": "POST",
    })
    assert response.headers["access-control-allow-origin"] == origin
