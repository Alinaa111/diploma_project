# QOL-20 | AI assistance

Project: QolJet, SE-2405. Assigned backend lead: Alina Moldabayeva.
Tool: OpenAI Codex in the local Windows workspace.

## Key prompt (summary)

Inspect the project and Colab notebook without training. Build the local
FastAPI backend using the existing corrected YOLO11n checkpoint. Preserve
the Flutter contract, validate private uploads, test mocked and real paths,
document evidence and prepare for individual review.

## Scope of assistance

Codex inspected requirements, prepared the environment, generated code and
tests, and prepared verification instructions. Affected paths include the
root .gitignore and backend/{app/, tests/, smoke.py, requirements.txt,
.env.example, README.md, TEST_RESULTS.md, AI_LOG.md}. See TEST_RESULTS.md for
execution evidence. No authorship or manual verification is implied.

## Human verification (pending)

- [ ] Review and explain startup, class mapping, EXIF, validation and locking.
- [ ] Run pytest and reproduce the live checks on approved local inputs.
- [ ] Compare Swagger JSON with Flutter labels and box positions with Aliya.
- [ ] Inspect privacy behavior and Git changes before committing.
- [ ] Record reviewer, date, actual observations, revisions and commit IDs here.
