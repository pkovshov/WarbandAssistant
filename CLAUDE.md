# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Warband Assistant** monitors *Mount & Blade: Warband* gameplay by capturing screenshots and extracting game state via OCR + fuzzy matching. It runs on Linux at 1920x1080 resolution and supports English and Russian game interfaces.

## Commands

### Running tests

```bash
# Smoke tests (no external data required) — doctests + unit tests
TYPECHECKER=BEAR tox -e smoke

# Dataset-dependent tests (requires datasets path configured in path_conf.json)
TYPECHECKER=BEAR tox -e dialog_titles
TYPECHECKER=BEAR tox -e dialog_bodies
TYPECHECKER=BEAR tox -e dialog_relations
TYPECHECKER=BEAR tox -e map_calendars

# Language module doctests only
TYPECHECKER=BEAR tox -e lang

# Full test suite across all type checkers (writes logs to toxlogs/)
python tox.py
```

Valid `TYPECHECKER` values: `BEAR` (beartype, default), `GUARD` (typeguard), `NONE`.

### Running a single test file

```bash
TYPECHECKER=BEAR PYTHONPATH=src pytest tests/test_parsing_by_datasets/dialog_title_by_dataset_test.py
```

### Running the application

```bash
./waraband_assistant.py [-en|-ru] [-p "PlayerName"] [-male|-female] [-m MONITOR] [-ds [db dt dr mc]]
```

Dataset aliases: `db` (dialog bodies), `dt` (dialog titles), `dr` (dialog relations), `mc` (map calendars).

## Architecture

### Data flow

Screen capture (`mss`) → region crop (`BaseSampler`) → image preprocessing (`wa_image_preprocessors`) → OCR (`pytesseract` via `BaseOCR`) → fuzzy matching (`rapidfuzz` via `ModelFuzzyParser`) → structured output → optional dataset storage (`wa_datasets`).

### Key packages under `src/`

**`wa_screen_manager/`** — Main orchestrator. `GameScreenManager` detects the active screen type and dispatches to `DialogScreen/` or `MapScreen/` handlers. Each handler owns its OCR pipeline and fuzzy parsers.

**`wa_language/`** — Localization and semantic models. `Language` is an immutable key→value map loaded from `resources/languages/{en,ru}/*.yaml`. `LanguageModel` wraps a `Language` to support fuzzy lookups with variable substitution (`LangVar`, `Binding`, `Spreading`). The `ModelFuzzyParser` in `wa_screen_manager` uses these models.

**`wa_image_preprocessors/`** — Image enhancement before OCR. All preprocessors extend `Preprocessor` and are loaded by name via `Preprocessor.create(name)`. They are generator-based so intermediate images can be inspected during debugging. Key one: `FontAndBackDistance` contrasts pixels by their distance from known font/background colors.

**`wa_datasets/`** — Optional ML dataset collection. `BaseImageDataset` stores PNG crops + YAML metadata with git-tracked provenance. Each dataset subclass handles a specific screen region.

**`wa_typechecker.py`** — Reads `TYPECHECKER` env var and imports the appropriate runtime type checker (`beartype`, `typeguard`, or a no-op). All modules that use runtime type checking import from here.

**`wa_types/`** — Shared primitive types: `Box` (screen region), `Resolution`, `LanguageCode`, `Screenshot` (validated numpy array).

### Configuration

**`path_conf.json`** — Set `datasets` to the absolute path of the datasets directory before running dataset-dependent tests or using `-ds`:
```json
{ "datasets": "/path/to/datasets" }
```

Download datasets from [Kaggle: warband-assistant-datasets](https://www.kaggle.com/datasets/pkovshov/warband-assistant-datasets).

Language files live in `resources/languages/{en,ru}/`. Screen region constants are in `wa_config/screen_conf.py`.
