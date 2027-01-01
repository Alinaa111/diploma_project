# QOL-20 | Backend verification, 2027-01-02

Codex execution on Windows, branch qol-20-fastapi-backend, local working tree.
Python 3.11.18, pip 26.3.1, FastAPI 0.170.9, Uvicorn 0.58.0,
Ultralytics 8.4.272, torch 2.16.0+cpu, Pillow 13.0.0, pytest 9.2.0.
Run from backend with .venv/Scripts/python.exe.

## Isolated API tests

- pip check found no broken requirements.
- Initial collection during installation lacked FastAPI. The restricted shell
  subsequently blocked asyncio socket creation. Rerunning in normal PowerShell
  after installation resolved both issues.
- `-m pytest -q` passed 20 tests in 2.73 s with one cache permission warning.
- `-m pytest -q -p no:cacheprovider` passed 20 tests in 1.46 s.
- Synthetic images and a mocked detector cover readiness, JPEG/PNG, empty
  results, rotated EXIF, multiple boxes, response shape, invalid boxes, broken
  inference, missing field, GIF, corrupt data, empty data, byte and dimension
  limits, a lowered pixel limit and both CORS origins. Missing weights exercise
  the real loader against a nonexistent path.

## Live HTTP smoke test

Ran `smoke.py` against localhost:8000 with the corrected best.pt, CPU,
imgsz 640 and confidence 0.20. Swagger HTML contained SwaggerUIBundle,
OpenAPI listed the analysis route and health returned ok with model_loaded true.
Startup mapping was 0 door, 1 handrail, 2 obstacle, 3 ramp, 4 stairs.
All five local JPEG requests succeeded. Dimensions matched EXIF-adjusted
inputs. All 13 returned boxes were ordered and within bounds. Pydantic checked
labels and confidence ranges. Rows follow sorted local filenames.

| Sample | Pixels | Server-Timing ms | Model output |
| --- | --- | ---: | --- |
| 1 | 2560 × 1920 | 568.52 | door, ramp |
| 2 | 2560 × 1920 | 175.51 | 6 handrails, ramp |
| 3 | 1920 × 2560 | 210.58 | ramp |
| 4 | 1920 × 2560 | 208.57 | door |
| 5 | 1920 × 2560 | 186.01 | door, ramp |

Timing includes predictor setup and output checks, excluding upload and image
decoding. This single run includes first-use overhead. No accuracy, safety or
latency target can be established from this sample. No live empty result,
obstacle or stairs was observed. GPU, browser rendering, Flutter integration,
manual label review, full privacy audit and load testing remain unverified.
