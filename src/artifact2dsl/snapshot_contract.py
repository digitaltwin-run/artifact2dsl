"""Internal artifact snapshot contract preserving unknown readings/scales (AR-01)."""

from __future__ import annotations

from typing import Any

SNAPSHOT_SCHEMA = "digitaltwin.artifact2dsl.snapshot/v1"


def build_artifact_snapshot(
    *,
    file_type: str,
    source: str,
    version: str,
    reading: int | float | None,
    scale: int | float | None,
    unit: str | None = None,
) -> dict[str, Any]:
    """Record file type, source, and measurement without inventing defaults for missing data."""
    if not isinstance(file_type, str) or not file_type.strip():
        raise ValueError("file_type must be non-empty")
    if not isinstance(source, str) or not source.strip():
        raise ValueError("source must be non-empty")
    if not isinstance(version, str) or not version.strip():
        raise ValueError("version must be non-empty")

    norm_reading: int | float | str = "unknown" if reading is None or isinstance(reading, bool) else reading
    norm_scale: int | float | str = "unknown" if scale is None or isinstance(scale, bool) else scale
    norm_unit: str = "unknown" if not unit or not unit.strip() else unit.strip()
    complete = norm_reading != "unknown" and norm_scale != "unknown" and norm_unit != "unknown"

    return {
        "schema": SNAPSHOT_SCHEMA,
        "file_type": file_type.strip(),
        "source": source.strip(),
        "version": version.strip(),
        "reading": norm_reading,
        "scale": norm_scale,
        "unit": norm_unit,
        "status": "MEASURED" if complete else "INCOMPLETE_UNKNOWN",
        "deployment_verified": False,
    }
