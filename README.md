# RepoTaskForge: Automated Harbor Coding Task Factory

**Team:** Shital_Forge  
**Track:** Track 1 – Coding Task Factory  
**Baseline Repository:** `pallets/click`  
**Baseline Version:** `8.1.8`  
**Baseline Commit:** `934813e4d421071a1b3db3973c02fe2721359a6e`

## Overview

RepoTaskForge is an automated Python-based coding task generation pipeline. It clones the `pallets/click` repository at a specified release commit, extracts relevant source-code sections, and uses the Google Gemini API with structured outputs to generate feature-development tasks.

The factory generates task instructions, feature tests, reference implementations, and Harbor-compatible task packaging files.

The objective is to create reproducible software engineering benchmark tasks that can be evaluated against the original repository and a reference solution.

## Generated Feature Tasks

| Task ID | Target File | Feature Extension |
|---|---|---|
| `click-feat-01-env-prefix-list` | `src/click/core.py` | Support multiple fallback prefixes for `Context.auto_envvar_prefix` |
| `click-feat-02-option-deprecation` | `src/click/core.py` | Add a deprecation parameter to Click options |
| `click-feat-03-choice-aliases` | `src/click/types.py` | Support aliases in the `Choice` type |
| `click-feat-04-json-help-output` | `src/click/formatting.py` | Add structured JSON help metadata output |
| `click-feat-05-envvar-delimiter` | `src/click/core.py` | Support a custom delimiter for multi-value environment variables |

## Current Factory Results

The latest factory execution produced the following results:

| Task | Factory Status |
|---|---|
| Environment prefix list | Needs review |
| Option deprecation | Needs review |
| Choice aliases | Needs review |
| JSON help output | Passed factory checks |
| Environment variable delimiter | Needs review |

**Current factory verification: 1/5 tasks passed.**

These results are preliminary. Full Docker-based Harbor validation is still required before claiming successful benchmark evaluation.

## Harbor Task Structure

Each successfully packaged task is intended to follow this structure:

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

## Technology Stack

- **Programming Language:** Python
- **LLM:** Google Gemini API
- **Model:** `gemini-3.5-flash-lite`
- **Structured Outputs:** Pydantic
- **Repository Management:** GitPython
- **Testing:** Pytest
- **Evaluation Target:** Harbor
- **Containerization:** Docker
- **Source Repository:** `pallets/click`

## Setup and Installation

Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install GitPython google-genai pydantic pytest
```

Configure your Gemini API key using the environment variable expected by your `factory.py`.

For example, if your code reads `GOOGLE_API_KEY`:

```powershell
$env:GOOGLE_API_KEY="YOUR_API_KEY"
```

Run the factory:

```powershell
python factory.py --tag 8.1.8 --output tasks --max-retries 5
```

## Verification Workflow

The factory follows these stages:

1. Clone the Click repository at the specified release.
2. Verify the baseline Git commit.
3. Install the baseline repository.
4. Extract relevant source-code windows.
5. Generate feature tasks using Gemini.
6. Generate tests and reference implementations.
7. Validate generated tests against the original implementation.
8. Apply the reference implementation.
9. Run feature and regression tests.
10. Package successfully verified tasks for Harbor evaluation.

## Project Goals

- Automate coding-task creation.
- Generate distinct and testable feature requirements.
- Ensure tests distinguish the original implementation from the new feature.
- Produce reproducible reference solutions.
- Support containerized evaluation through Harbor.
- Maintain clear verification logs and task manifests.

## Repository Output

The generated task folders are stored in `tasks/`.

Factory execution results are recorded in:

```text
tasks/
├── debug/
└── factory_manifest.json
```

## Validation Disclaimer

A task is not considered fully verified merely because it has been generated or packaged. It must pass the relevant feature tests, regression tests, and final Harbor Docker evaluation.

Harbor reward scores should only be reported after running the actual evaluation and inspecting the resulting output.