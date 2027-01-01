# QolJet — shared Codex instructions

QolJet helps wheelchair users inspect photographs of public facility entrances in Astana. A detection is a visual cue. It cannot establish compliance, ramp slope, clear width or safe passage.

## Working together

- Start by checking `git status --short --branch`, the relevant files and existing setup instructions. Preserve local changes. Explain changes and test results in Russian unless asked otherwise. Use English for code identifiers, commit messages and course documentation.
- Alina Moldabayeva leads FastAPI and YOLO integration (QOL-20, initial branch `qol-20-fastapi-backend`). Aliya Sadvokassova leads Flutter Web (QOL-21, initial branch `qol-21-flutter-frontend`). QOL-24 covers integration and privacy tests. These are initial assignments. Use the actual current issue for later work.
- Keep each change scoped to the assigned task. Coordinate changes to shared files and the API. Preserve the other developer's work. Use `qol-<number>-<short-description>` for new task branches. Include the actual issue ID in commits, e.g. `QOL-20 Add image validation`.
- Default to local edits. Commit, push or merge only when requested. Review the staged diff for secrets, photographs and large binaries first.

## Repository layout and scope

These are intended paths. Inspect what exists before creating files. Avoid duplicate projects and unrelated scaffolding.

- `frontend/` — Flutter Web, Dart, UI, HTTP client and widget tests.
- `backend/` — Python 3.11, FastAPI, Uvicorn, Ultralytics YOLO11n, Pillow and pytest. Proposed entry point `backend/app/main.py` exporting `app`.
- `backend/models/best.pt` — local trusted checkpoint from `accessibility_yolo11_fixed/weights/best.pt`. Never commit weights.
- `docs/` — project documentation, API agreement, test evidence and `ai-log.md`. Preserve existing course materials.
- `reference/` — optional private local inputs. Exclude this folder, datasets, uploads, .env files, virtual environments and model binaries from Git.
- Capstone demo scope is photo selection → private analysis → annotated preview and detection list. Defer PostgreSQL/PostGIS, maps, accounts, mobile builds and retraining until assigned.

## Shared local API

- Flutter origin `http://localhost:3000`. FastAPI base URL `http://localhost:8000`. Make the base URL configurable. Allow the configured development origin in CORS. Run both processes on the same computer for localhost testing.
- `GET /health` reports service and model readiness. `POST /api/v1/analyze` accepts multipart/form-data with one field named `file`. Let the HTTP client set the multipart boundary.
- Check actual image contents, size up to 10 MB and minimum resolution 640 × 480. Allow JPEG and PNG. Return clear errors for invalid input and a service-unavailable error if inference cannot run. Never expose stack traces or local paths.
- Example success payload for schema illustration only

```json
{
  "width": 1280,
  "height": 720,
  "model_version": "YOLO11n-fixed",
  "detections": [
    {"class_name": "ramp", "confidence": 0.87, "xyxy": [100, 120, 400, 350]}
  ]
}
```

- Load the corrected checkpoint once at startup. Read class names from the model and verify door, handrail, obstacle, ramp and stairs. Use configurable confidence, initially 0.20 for the demo. Keep this distinct from research evaluation settings.
- Use confidence in [0, 1]. Coordinates are [left, top, right, bottom] in original image pixels. Keep EXIF orientation consistent between the preview and inference. Scale boxes with the displayed image and account for padding.
- A successful analysis with no detections returns an empty array. Show that accessibility is unknown. Distinguish this from request failures. Clear stale predictions on the next selection. Show loading, retry, visible keyboard focus and text labels.
- Process uploads privately without retaining photos or logging their contents. Never substitute fabricated predictions for real inference. Use fixtures only in clearly identified tests.

## Style and checks

Use existing project tooling first. Python uses four spaces, snake_case and typed API boundaries. Use Dart conventions, dart format and the project lints. Avoid unrelated reformatting. Prefer small, testable functions.

The following are expected PowerShell commands from the repository root, once the relevant files and dependencies exist. If the implementation uses different commands, verify and update these instructions. Use separate terminals.

### Backend

```powershell
Set-Location backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Reuse an existing compatible environment. Test valid JPEG/PNG, corrupt, unsupported, too large and undersized files, empty detections and unavailable weights. Run a separate real-checkpoint smoke test on an approved local photo.

### Frontend

```powershell
Set-Location frontend
flutter pub get
dart format --output=none --set-exit-if-changed lib test
flutter analyze
flutter test
flutter run -d chrome --web-hostname localhost --web-port 3000
```

Test preview, loading, errors, retry, empty results and box alignment. When both components are available, verify the complete flow using the live API. Compare the JSON and visible labels on a real image.

## Handoff

Summarize changed paths, how to run, checks actually executed, failures and remaining gaps. Distinguish mocked tests from live results. For assessed work, help record the prompt, tool, purpose, affected files and human verification in the AI log. Exclude sensitive information. Never invent test outcomes, commits, research metrics or individual contributions.
