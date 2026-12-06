# RepoTaskForge: Automated Harbor Coding Task Factory

**Team:** Shital_Forge  
**Track:** Track 1 – Coding Task Factory  
**Baseline Repository:** `pallets/click`  
**Baseline Version:** `8.1.8`  
**Baseline Commit:** `934813e4d421071a1b3db3973c02fe2721359a6e`

## Overview

**RepoTaskForge** (`factory.py`) is an automated, repeatable Python-based coding task generation pipeline. It clones the `pallets/click` repository at a verified release commit, extracts targeted source-code windows, and uses the Google Gemini API (`gemini-3.5-flash-lite`) with Pydantic structured outputs to synthesize **5 substantively distinct feature-development tasks**.

Each task is automatically validated locally (`BASE_PASS → NOP_FAIL → ORACLE_PASS`), packaged into the standardized **Harbor v0.25.x** containerized layout (`instruction.md`, `task.toml`, `environment/Dockerfile`, `solution/solve.sh`, and `tests/`), and verified end-to-end inside isolated Docker containers via `harbor run`.

## Generated Feature Tasks & Harbor Docker Verification Results

All **5/5 generated tasks** passed both local pre-checks and containerized Harbor `v0.25.0` Docker evaluations (`0.0` baseline `nop` reward, `1.0` reference `oracle` reward, `0` exceptions):

| Task ID | Target File | Feature Extension | Harbor `nop` | Harbor `oracle` | Status |
|---|---|---|---|---|---|
| `click-feat-01-env-prefix-list` | `src/click/decorators.py` | Add `uppercase: bool = False` formatting option to `click.version_option` | `0.0` | `1.0` | Verified |
| `click-feat-02-option-deprecation` | `src/click/decorators.py` | Add `deprecated: bool \| str \| None = None` to `click.option` emitting `DeprecationWarning` | `0.0` | `1.0` | Verified |
| `click-feat-03-choice-aliases` | `src/click/types.py` | Extend `click.Choice` with `aliases: dict[str, str] \| None = None` canonical value mapping | `0.0` | `1.0` | Verified |
| `click-feat-04-json-help-output` | `src/click/formatting.py` | Add `HelpFormatter.write_json_summary()` returning structured JSON parameter metadata | `0.0` | `1.0` | Verified |
| `click-feat-05-envvar-delimiter` | `src/click/decorators.py` | Add `transform: Callable[[Any], Any] \| None = None` post-processing hook to `click.argument` | `0.0` | `1.0` | Verified |

**Final factory & Harbor Docker verification: 5/5 tasks passed (100%).**

## Harbor Task Structure

Each packaged task conforms to the standardized **Harbor v0.25.x** directory structure:

```text
click-feat-XX-task-name/
├── instruction.md
├── task.toml
├── environment/
│   └── Dockerfile
├── solution/
│   └── solve.sh
└── tests/
    ├── test_feature.py
    ├── test.sh
    ├── fail_to_pass.json
    └── pass_to_pass.json
```

## Technology Stack & Disclosed Tools

- **Programming Language:** Python 3.11 / 3.14
- **LLM & Structured Outputs:** Google Gemini API (`gemini-3.5-flash-lite`) with Pydantic schemas
- **Evaluation Harness:** Harbor CLI (`v0.25.0`)
- **Containerization:** Docker Engine
- **Repository & Testing:** GitPython, Pytest
- **Baseline Source Repository:** `pallets/click` (`8.1.8`)

## Setup and Installation

Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install "harbor==0.25.*" GitPython google-genai pydantic pytest
```

Configure your Gemini API key:

```powershell
\$env:GEMINI_API_KEY="YOUR_API_KEY"
```

Run the task factory:

```powershell
python factory.py --tag 8.1.8 --output tasks --max-retries 4
```

Run Harbor Docker verification (`nop` and `oracle`):

```powershell
harbor run -p tasks/click-feat-01-env-prefix-list -a nop -k 1 -o validation_logs/01_nop --no-delete -y
harbor run -p tasks/click-feat-01-env-prefix-list -a oracle -k 1 -o validation_logs/01_oracle --no-delete -y
```

## Verification Workflow

1. Clone `pallets/click` at release tag `8.1.8` and lock the 40-character `base_commit` (`934813e4d421071a1b3db3973c02fe2721359a6e`).
2. Install the baseline package and extract targeted source-code windows.
3. Synthesize distinct feature specifications, source edits, and `pytest` suites using Gemini Structured Outputs.
4. Run automated self-correction retries verifying `NOP_FAIL` (new tests fail on unmodified code) and `ORACLE_PASS` (new tests + existing regression suite pass after applying `solution/solve.sh`).
5. Package verified tasks with Unix `LF` line endings into Harbor `v0.25.x` task directories under `tasks/`.
6. Execute containerized `harbor run` evaluations (`nop` = `0.0`, `oracle` = `1.0`) and store verification artifacts under `validation_logs/`.

## Repository Artifacts

- `factory.py`: Automated Harbor task-generation and validation CLI.
- `tasks/`: All 5 verified Harbor `v0.25.x` containerized task packages + `factory_manifest.json`.
- `validation_logs/`: Complete Harbor Docker execution logs and `reward.txt` outputs (`0.0` for `nop`, `1.0` for `oracle`).
