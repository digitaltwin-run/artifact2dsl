#!/usr/bin/env python3
"""Validate local contracts, artifact digests and wellmanifest/dsl adoption."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STANDARD = Path(os.environ.get("WELLMANIFEST_DSL_ROOT", Path.home() / "github/wellmanifest/dsl"))


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    problems: list[str] = []
    try:
        from jsonschema import Draft202012Validator
    except ImportError:
        print("jsonschema is required for contract conformance", file=sys.stderr)
        return 2
    schema_root = ROOT / "src/artifact2dsl/schemas"
    for path in sorted(schema_root.glob("*.json")):
        try:
            Draft202012Validator.check_schema(load(path))
        except Exception as exc:
            problems.append(f"invalid JSON Schema {path.relative_to(ROOT)}: {exc}")
    try:
        Draft202012Validator(load(schema_root / "rules.schema.json")).validate(
            load(ROOT / "examples/panel-dimensions.rules.json")
        )
    except Exception as exc:
        problems.append(f"invalid rules example: {exc}")
    manifest_path = ROOT / "dsl-manifest.json"
    manifest = load(manifest_path)
    for artifact in manifest.get("artifacts", []):
        target = ROOT / str(artifact.get("path", ""))
        if not target.is_file():
            problems.append(f"manifest artifact is missing: {artifact.get('path')}")
        elif artifact.get("digest") != digest(target):
            problems.append(f"manifest digest drift: {artifact.get('path')}")
    lock_entries = manifest.get("standardsLock", {}).get("entries", [])
    dsl_lock = next(
        (item for item in lock_entries if item.get("standard") == "wellmanifest.dsl"),
        None,
    )
    locked_contracts = {item.get("ref"): item.get("digest") for item in (dsl_lock or {}).get("contracts", [])}
    standard_schema = STANDARD / "schemas/dsl-manifest.schema.json"
    standard_spec = STANDARD / "spec/DSL_STANDARD.md"
    spec_reference = (
        "https://github.com/wellmanifest/dsl/blob/"
        f"{(dsl_lock or {}).get('revision')}/spec/DSL_STANDARD.md"
    )
    standard_files = {
        "https://wellmanifest.com/schemas/dsl-manifest/v1": standard_schema,
        spec_reference: standard_spec,
    }
    for reference, target in standard_files.items():
        expected = locked_contracts.get(reference)
        if not expected:
            problems.append(f"standardsLock is missing {reference}")
        elif target.is_file() and digest(target) != expected:
            problems.append(f"standardsLock digest mismatch: {reference}")
    if standard_schema.is_file():
        for error in Draft202012Validator(load(standard_schema)).iter_errors(manifest):
            where = "/".join(str(item) for item in error.absolute_path) or "(root)"
            problems.append(f"wellmanifest/dsl {where}: {error.message}")
    else:
        problems.append(f"wellmanifest/dsl schema not found at {standard_schema}")
    checker = STANDARD / "src/dsl_check.py"
    if checker.is_file():
        # The JSON Schema covers only the shape; the checker also reads help pages and tiers.
        completed = subprocess.run(
            [sys.executable, str(checker), "validate", "--root", str(ROOT), str(manifest_path)],
            check=False,
            capture_output=True,
            text=True,
        )
        if completed.returncode:
            problems.append(f"wellmanifest/dsl checker: {(completed.stdout + completed.stderr).strip()}")
    else:
        problems.append(f"wellmanifest/dsl checker not found at {checker}")
    for problem in problems:
        print(f"✗ {problem}", file=sys.stderr)
    if problems:
        return 1
    print("✓ artifact2dsl contracts, digests and wellmanifest/dsl manifest are consistent")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
