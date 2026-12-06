
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

from git import Repo
from google import genai
from google.genai import types
from pydantic import BaseModel, Field


REPO_URL = "https://github.com/pallets/click.git"
DEFAULT_TAG = "8.1.8"
GEMINI_MODEL = "gemini-3.5-flash-lite"


FEATURE_BLUEPRINTS = [
    {
        "slug": "click-feat-01-env-prefix-list",
        "target_src": "src/click/decorators.py",
        "regression_test": "tests/test_options.py",
        "symbol_hint": "def version_option(",
        "theme": (
            "Add an `uppercase: bool = False` keyword parameter to `click.version_option(..., uppercase=False)` "
            "that formats the rendered version output string in uppercase when `uppercase=True`."
        ),
    },


    {
        "slug": "click-feat-02-option-deprecation",
        "target_src": "src/click/decorators.py",
        "regression_test": "tests/test_options.py",
        "symbol_hint": "def option(",
        "theme": (
            "Add a `deprecated: bool | str | None = None` keyword option to `click.option(...)` "
            "decorator that wraps the option callback to emit a `DeprecationWarning` when invoked."
        ),
    },

    {
        "slug": "click-feat-03-choice-aliases",
        "target_src": "src/click/types.py",
        "regression_test": "tests/test_types.py",
        "symbol_hint": "class Choice(",
        "theme": (
            "Extend click.Choice with an optional "
            "aliases: dict[str, str] | None = None mapping "
            "alias inputs to canonical choice values."
        ),
    },
    {
        "slug": "click-feat-04-json-help-output",
        "target_src": "src/click/formatting.py",
        "regression_test": "tests/test_formatting.py",
        "symbol_hint": "class HelpFormatter:",
        "theme": (
            "Add a HelpFormatter.write_json_summary() helper "
            "returning structured JSON metadata for options/arguments."
        ),
    },
            {
        "slug": "click-feat-05-envvar-delimiter",
        "target_src": "src/click/decorators.py",
        "regression_test": "tests/test_arguments.py",
        "symbol_hint": "def argument(",
        "theme": (
            "Add a `transform: Callable[[Any], Any] | None = None` keyword parameter to `click.argument(...)` "
            "decorator that wraps any existing callback to post-process the parsed argument value."
        ),
    },


]


class CodeEdit(BaseModel):
    search_snippet: str = Field(
        description=(
            "Exact 5-15 contiguous source lines copied from "
            "the provided source window. Preserve the original "
            "code and indentation."
        )
    )

    replace_snippet: str = Field(
        description=(
            "Replacement Python code implementing the feature. "
            "Preserve surrounding behavior and correct indentation."
        )
    )


class HarborFeatureTask(BaseModel):
    instruction_md: str = Field(
        description=(
            "Complete standalone engineering specification. "
            "Must not mention test file names, internal patch paths, "
            "or Harbor."
        )
    )

    edits: list[CodeEdit] = Field(
        description=(
            "Exactly 1 or 2 source code search-and-replace edits."
        )
    )

    new_test_code: str = Field(
        description=(
            "Complete standalone pytest module. Tests must fail "
            "on unmodified Click and pass after the source edits."
        )
    )

    fail_to_pass_node_ids: list[str] = Field(
        description=(
            "Exact pytest node IDs for every test function."
        )
    )


def write_lf(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


# ---------------------------------------------------------
# SOURCE WINDOW: 260 LINES
# ---------------------------------------------------------

def extract_target_window(
    file_path: Path,
    symbol_hint: str,
) -> tuple[str, int, int]:

    lines = file_path.read_text(
        encoding="utf-8"
    ).splitlines()

    for idx, line in enumerate(lines):

        if symbol_hint in line:

            start = max(0, idx - 5)
            end = min(len(lines), idx + 360)


            return (
                "\n".join(lines[start:end]),
                start + 1,
                end,
            )

    return (
        "\n".join(lines[:260]),
        1,
        min(len(lines), 260),
    )


# ---------------------------------------------------------
# COMMAND EXECUTION
# ---------------------------------------------------------

def run_cmd(
    cmd: list[str],
    cwd: Path,
) -> tuple[int, str]:

    if cmd and cmd[0] in ("pytest", "pip"):
        cmd = [sys.executable, "-m", *cmd]

    env = os.environ.copy()

    # IMPORTANT:
    # Force pytest to import Click from the modified working copy.
    src_dir = cwd / "src"

    if src_dir.exists():
        old_pythonpath = env.get("PYTHONPATH", "")

        env["PYTHONPATH"] = (
            str(src_dir)
            + (
                os.pathsep + old_pythonpath
                if old_pythonpath else ""
            )
        )

    proc = subprocess.run(
        cmd,
        cwd=cwd,
        capture_output=True,
        text=True,
        env=env,
    )

    output = (
        proc.stdout
        + "\n"
        + proc.stderr
    ).strip()

    return proc.returncode, output


# ---------------------------------------------------------
# WHITESPACE-TOLERANT SOURCE EDITING
# ---------------------------------------------------------

def apply_source_edit(
    content: str,
    edit: CodeEdit,
) -> tuple[bool, str]:

    source_lines = content.splitlines()

    search_text = textwrap.dedent(
        edit.search_snippet
    ).strip("\n")

    replacement_text = textwrap.dedent(
        edit.replace_snippet
    ).strip("\n")

    search_lines = search_text.splitlines()
    replacement_lines = replacement_text.splitlines()

    if not search_lines:
        return False, "Empty search snippet."

    if not replacement_lines:
        return False, "Empty replacement snippet."

    search_normalized = [
        line.strip()
        for line in search_lines
    ]

    match_start = None

    for idx in range(
        len(source_lines) - len(search_lines) + 1
    ):

        candidate = source_lines[
            idx:idx + len(search_lines)
        ]

        candidate_normalized = [
            line.strip()
            for line in candidate
        ]

        if candidate_normalized == search_normalized:
            match_start = idx
            break

    if match_start is None:
        return (
            False,
            "Search snippet not found, even after "
            "normalizing indentation and whitespace.",
        )

    # Preserve indentation of the original source block.
    original_line = source_lines[match_start]

    base_indent = len(original_line) - len(
        original_line.lstrip()
    )

    indent = " " * base_indent

    adjusted_replacement = []

    for line in replacement_lines:

        if line.strip():
            adjusted_replacement.append(indent + line)
        else:
            adjusted_replacement.append("")

    new_lines = (
        source_lines[:match_start]
        + adjusted_replacement
        + source_lines[
            match_start + len(search_lines):
        ]
    )

    return True, "\n".join(new_lines) + "\n"


# ---------------------------------------------------------
# GEMINI TASK GENERATION
# ---------------------------------------------------------

def synthesize_feature_task(
    client: genai.Client,
    blueprint: dict,
    window_code: str,
    start_line: int,
    end_line: int,
    error_feedback: str = "",
) -> HarborFeatureTask:

    retry_note = ""

    if error_feedback:

        retry_note = f"""
PREVIOUS ATTEMPT FAILED.

Here is the COMPLETE previous validation output:

{error_feedback}

You MUST analyze the exact failure and correct the implementation.

Important:
- Do not repeat the same incorrect source edit.
- Verify that search_snippet exists in the provided source.
- Preserve original indentation.
- Provide exactly 1 or 2 edits.
- Fix failing assertions based on the actual pytest output.
- Do not weaken tests just to make them pass.
- Ensure every feature test checks the requested behavior.
"""

    prompt = f"""
You are an expert Python engineer creating a coding benchmark
task for the pallets/click repository.

FEATURE REQUIREMENT:

{blueprint['theme']}

SOURCE FILE:

{blueprint['target_src']}

SOURCE LINES:

{start_line}-{end_line}

STRICT REQUIREMENTS:

1. Implement a genuinely NEW feature.
   Do not implement an unrelated bug fix.

2. Provide a clear standalone instruction_md.
   Explain the public API and expected behavior.

3. Provide EXACTLY 1 or 2 source code edits.

4. Every search_snippet must be copied from the
   provided source window.

5. Each search_snippet must contain 5-15 contiguous lines.

6. Do not invent source code or line numbers.

7. Preserve existing functionality and compatibility.

8. Write comprehensive pytest tests using Click APIs
   or click.testing.CliRunner.

9. Tests must fail on original Click and pass after
   applying the proposed source edits.

10. fail_to_pass_node_ids must contain exact test IDs.

11. Do not make tests pass by weakening assertions.

12. Do not use external dependencies unless necessary.

{retry_note}

FULL SOURCE WINDOW:

```python
{window_code}
```
"""

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=HarborFeatureTask,
            temperature=0.2,
        ),
    )

    if not response.text:
        raise ValueError(
            "Gemini returned an empty response."
        )

    task = HarborFeatureTask.model_validate_json(
        response.text
    )

    return task


# ---------------------------------------------------------
# LOCAL VALIDATION
# ---------------------------------------------------------

def local_precheck(
    base_repo: Path,
    blueprint: dict,
    task: HarborFeatureTask,
) -> tuple[bool, str, str, list[str]]:

    with tempfile.TemporaryDirectory(
        ignore_cleanup_errors=True
    ) as tmp:

        work = Path(tmp) / "click"

        shutil.copytree(
            base_repo,
            work,
        )

        # 1. Collect existing regression tests.

        rc_collect, out_collect = run_cmd(
            [
                "pytest",
                "--collect-only",
                "-q",
                blueprint["regression_test"],
            ],
            work,
        )

        if rc_collect != 0:

            return (
                False,
                "REGRESSION TEST COLLECTION FAILED:\n"
                + out_collect,
                "",
                [],
            )

        pass_to_pass = [
            line.strip()
            for line in out_collect.splitlines()
            if "::test_" in line
            and not line.startswith("=")
        ][:15]

        # 2. Validate edit count.

        if not task.edits or len(task.edits) > 2:

            return (
                False,
                f"Expected exactly 1 or 2 edits. "
                f"Gemini returned {len(task.edits)}.",
                "",
                pass_to_pass,
            )

        # 3. Validate that test code exists.

        if not task.new_test_code.strip():

            return (
                False,
                "Gemini returned empty pytest test code.",
                "",
                pass_to_pass,
            )

        test_functions = re.findall(
            r"^\s*def\s+(test_\w+)\s*\(",
            task.new_test_code,
            re.MULTILINE,
        )

        if not test_functions:

            return (
                False,
                "No pytest test functions found.",
                "",
                pass_to_pass,
            )

        # 4. Write generated tests.

        feature_test_path = (
            work / "tests" / "test_feature.py"
        )

        write_lf(
            feature_test_path,
            task.new_test_code.strip() + "\n",
        )

        # 5. Collect generated feature tests before execution.

        rc_feature_collect, feature_collect_output = run_cmd(
            [
                "pytest",
                "--collect-only",
                "-q",
                "tests/test_feature.py",
            ],
            work,
        )

        if rc_feature_collect != 0:

            return (
                False,
                "FEATURE TEST COLLECTION FAILED:\n"
                + feature_collect_output,
                "",
                pass_to_pass,
            )

        # 6. Check test node IDs.

        actual_node_ids = [
            line.strip()
            for line in feature_collect_output.splitlines()
            if "::test_" in line
            and not line.startswith("=")
        ]

        if not actual_node_ids:
            return (
                False,
                "No pytest node IDs collected in tests/test_feature.py.",
                "",
                pass_to_pass,
            )
        task.fail_to_pass_node_ids = actual_node_ids


        # 7. NOP check: tests must fail before solution.

        rc_nop, out_nop = run_cmd(
            [
                "pytest",
                "tests/test_feature.py",
                "-q",
                "--tb=long",
            ],
            work,
        )

        if rc_nop == 0:

            return (
                False,
                "NOP CHECK FAILED: feature tests passed "
                "without applying the solution.\n"
                + out_nop,
                "",
                pass_to_pass,
            )

        if (
            "ERROR collecting" in out_nop
            or "ImportError" in out_nop
            or "ModuleNotFoundError" in out_nop
        ):

            return (
                False,
                "NOP CHECK FAILED DUE TO IMPORT OR "
                "COLLECTION ERROR:\n"
                + out_nop,
                "",
                pass_to_pass,
            )

        if not re.search(
            r"\d+ failed",
            out_nop,
        ):

            return (
                False,
                "NOP CHECK FAILED: no genuine failing "
                "assertion was detected.\n"
                + out_nop,
                "",
                pass_to_pass,
            )

        # 8. Apply generated edits.

        target_path = work / blueprint["target_src"]

        content = target_path.read_text(
            encoding="utf-8"
        )

        for idx, edit in enumerate(task.edits, 1):

            success, result = apply_source_edit(
                content,
                edit,
            )

            if not success:

                return (
                    False,
                    f"EDIT #{idx} FAILED:\n{result}\n"
                    f"Search snippet:\n{edit.search_snippet}",
                    "",
                    pass_to_pass,
                )

            content = result

        write_lf(
            target_path,
            content,
        )

        # 9. Check generated patch.

        rc_diff, real_diff = run_cmd(
            [
                "git",
                "diff",
                "--",
                blueprint["target_src"],
            ],
            work,
        )

        if rc_diff != 0 or not real_diff.strip():

            return (
                False,
                "GIT DIFF FAILED OR EMPTY.",
                "",
                pass_to_pass,
            )

        # 10. Run actual feature and regression tests.

        rc_oracle, out_oracle = run_cmd(
            [
                "pytest",
                "tests/test_feature.py",
                blueprint["regression_test"],
                "-q",
                "--tb=long",
            ],
            work,
        )

        if rc_oracle != 0:

            return (
                False,
                "ORACLE PYTEST FAILED.\n"
                "COMPLETE PYTEST OUTPUT:\n"
                + out_oracle,
                real_diff,
                pass_to_pass,
            )

        return (
            True,
            "OK",
            real_diff,
            pass_to_pass,
        )


# ---------------------------------------------------------
# HARBOR PACKAGE GENERATION
# ---------------------------------------------------------

def write_harbor_package(
    out_root: Path,
    blueprint: dict,
    base_commit: str,
    task: HarborFeatureTask,
    real_diff: str,
    pass_to_pass: list[str],
):

    task_dir = out_root / blueprint["slug"]

    env_dir = task_dir / "environment"
    sol_dir = task_dir / "solution"
    tst_dir = task_dir / "tests"

    for directory in (
        env_dir,
        sol_dir,
        tst_dir,
    ):
        directory.mkdir(
            parents=True,
            exist_ok=True,
        )

    write_lf(
        task_dir / "instruction.md",
        task.instruction_md.strip() + "\n",
    )

    task_toml = f'''version = "1.0"

[metadata]
author_name = "Shital_Forge"
difficulty = "medium"
category = "feature-development"
tags = ["python", "cli", "click", "harbor-0.25"]
repository = "{REPO_URL}"
base_commit = "{base_commit}"
license = "BSD-3-Clause"

[verifier]
timeout_sec = 300.0

[agent]
timeout_sec = 600.0

[environment]
build_timeout_sec = 600.0
cpus = 2
memory_mb = 4096
storage_mb = 10240
'''

    write_lf(
        task_dir / "task.toml",
        task_toml,
    )

    dockerfile = f'''FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends git \\
    && rm -rf /var/lib/apt/lists/*

WORKDIR /workspace

RUN git clone {REPO_URL} /workspace \\
    && git checkout {base_commit}

RUN pip install --no-cache-dir -e . pytest
'''

    write_lf(
        env_dir / "Dockerfile",
        dockerfile,
    )

    solve_sh = f'''#!/usr/bin/env bash
set -euo pipefail

cd /workspace

cat << 'EOF' > /tmp/solution.patch
{real_diff.strip()}
EOF

git apply /tmp/solution.patch
'''

    write_lf(
        sol_dir / "solve.sh",
        solve_sh,
    )

    write_lf(
        tst_dir / "test_feature.py",
        task.new_test_code.strip() + "\n",
    )

    write_lf(
        tst_dir / "fail_to_pass.json",
        json.dumps(
            task.fail_to_pass_node_ids,
            indent=2,
        ) + "\n",
    )

    write_lf(
        tst_dir / "pass_to_pass.json",
        json.dumps(
            pass_to_pass,
            indent=2,
        ) + "\n",
    )

    test_sh = f'''#!/usr/bin/env bash
set -u

cd /workspace

mkdir -p /logs/verifier

cp /tests/test_feature.py /workspace/tests/test_feature.py

pytest {blueprint["regression_test"]} -q
REG_RC=$?

if [ $REG_RC -ne 0 ]; then
    echo "0.0" > /logs/verifier/reward.txt
    exit 0
fi

pytest tests/test_feature.py -q
FEAT_RC=$?

if [ $FEAT_RC -eq 0 ]; then
    echo "1.0" > /logs/verifier/reward.txt
else
    echo "0.0" > /logs/verifier/reward.txt
fi

exit 0
'''

    write_lf(
        tst_dir / "test.sh",
        test_sh,
    )


# ---------------------------------------------------------
# MAIN
# ---------------------------------------------------------

def main():

    parser = argparse.ArgumentParser(
        description=(
            "Automated Harbor v0.25.x Task Factory "
            "for pallets/click"
        )
    )

    parser.add_argument(
        "--tag",
        default=DEFAULT_TAG,
        help="Release tag or commit in pallets/click",
    )

    parser.add_argument(
        "--output",
        default="tasks",
        help="Output folder for generated Harbor tasks",
    )

    parser.add_argument(
        "--max-retries",
        type=int,
        default=3,
        help="Self-correction retries per task",
    )

    args = parser.parse_args()

    if args.max_retries < 1:
        parser.error("--max-retries must be at least 1")

    out_root = Path(args.output)

    out_root.mkdir(
        parents=True,
        exist_ok=True,
    )

    client = genai.Client()

    with tempfile.TemporaryDirectory(
        ignore_cleanup_errors=True
    ) as clone_dir:

        base_repo = Path(clone_dir) / "click"

        print(
            f"[1/3] Cloning {REPO_URL} @ {args.tag}..."
        )

        repo = Repo.clone_from(
            REPO_URL,
            base_repo,
        )

        repo.git.checkout(args.tag)

        base_commit = repo.head.commit.hexsha

        print(
            f"      Verified 40-char base_commit: "
            f"{base_commit}"
        )

        print(
            "[2/3] Installing click editable in base clone..."
        )

        rc, output = run_cmd(
            [
                "pip",
                "install",
                "-e",
                ".",
            ],
            base_repo,
        )

        if rc != 0:
            raise RuntimeError(
                f"Failed to install base Click:\n{output}"
            )

        print(
            "[3/3] Generating & verifying 5 distinct feature tasks..."
        )

        manifest = []

        for bp in FEATURE_BLUEPRINTS:
            if (out_root / bp["slug"] / "task.toml").exists():
                print(f"\n  -> {bp['slug']}: already verified, skipping.")
                manifest.append({"task": bp["slug"], "base_commit": base_commit, "status": "verified"})
                continue
            src_path = base_repo / bp["target_src"]


            window_code, start_ln, end_ln = (
                extract_target_window(
                    src_path,
                    bp["symbol_hint"],
                )
            )

            print(
                f"\n  -> Source window: "
                f"{bp['target_src']} "
                f"(lines {start_ln}-{end_ln})"
            )

            feedback = ""
            verified = False

            for attempt in range(
                1,
                args.max_retries + 1,
            ):

                print(
                    f"  -> {bp['slug']} "
                    f"(attempt {attempt}/{args.max_retries})..."
                )

                try:

                    task = synthesize_feature_task(
                        client,
                        bp,
                        window_code,
                        start_ln,
                        end_ln,
                        feedback,
                    )

                    ok, msg, real_diff, pass_to_pass = (
                        local_precheck(
                            base_repo,
                            bp,
                            task,
                        )
                    )

                except Exception as exc:

                    ok = False

                    msg = (
                        f"GENERATION OR VALIDATION ERROR:\n"
                        f"{type(exc).__name__}: {exc}"
                    )

                    real_diff = ""
                    pass_to_pass = []

                if ok:

                    write_harbor_package(
                        out_root,
                        bp,
                        base_commit,
                        task,
                        real_diff,
                        pass_to_pass,
                    )

                    print(
                        f"     [PASS] Packaged Harbor task -> "
                        f"{out_root / bp['slug']}"
                    )

                    manifest.append(
                        {
                            "task": bp["slug"],
                            "base_commit": base_commit,
                            "status": "verified",
                        }
                    )

                    verified = True
                    break

                else:

                    # Print the last non-empty error line.
                    last_lines = [
                        line
                        for line in msg.splitlines()
                        if line.strip()
                    ]

                    error_message = (
                        last_lines[-1]
                        if last_lines
                        else msg
                    )

                    print(
                        f"     [RETRY] {error_message[:180]}"
                    )

                    # Preserve the COMPLETE error for Gemini.
                    feedback = msg

                    # Save error logs for manual inspection.
                    error_dir = out_root / "debug"
                    error_dir.mkdir(
                        parents=True,
                        exist_ok=True,
                    )

                    write_lf(
                        error_dir / f"{bp['slug']}_attempt_{attempt}.txt",
                        msg + "\n",
                    )

            if not verified:

                print(
                    f"     [WARN] {bp['slug']} exhausted retries; "
                    "inspect debug logs."
                )

                manifest.append(
                    {
                        "task": bp["slug"],
                        "base_commit": base_commit,
                        "status": "needs_review",
                    }
                )

        write_lf(
            out_root / "factory_manifest.json",
            json.dumps(
                manifest,
                indent=2,
            ) + "\n",
        )

        print("\n" + "=" * 60)
        print("FACTORY EXECUTION SUMMARY")
        print("=" * 60)

        for item in manifest:
            print(
                f"{item['task']}: {item['status']}"
            )

        verified_count = sum(
            item["status"] == "verified"
            for item in manifest
        )

        print(
            f"\nVerified tasks: "
            f"{verified_count}/{len(FEATURE_BLUEPRINTS)}"
        )

        print(
            f"Manifest: {out_root / 'factory_manifest.json'}"
        )


if __name__ == "__main__":
    main()
