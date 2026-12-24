"""Tests for AR-01 snapshot contract preserving unknown readings/scales."""

from artifact2dsl.snapshot_contract import build_artifact_snapshot


def test_missing_reading_or_scale_becomes_unknown_not_default():
    incomplete = build_artifact_snapshot(
        file_type="dxf", source="fixture:plate", version="1.0.0", reading=None, scale=None, unit=None
    )
    assert incomplete["reading"] == "unknown"
    assert incomplete["scale"] == "unknown"
    assert incomplete["unit"] == "unknown"
    assert incomplete["status"] == "INCOMPLETE_UNKNOWN"
    assert incomplete["deployment_verified"] is False


def test_complete_measurement_preserves_values():
    snap = build_artifact_snapshot(
        file_type="step", source="fixture:bracket", version="2.0.0", reading=120.5, scale=1.0, unit="mm"
    )
    assert snap["status"] == "MEASURED"
    assert snap["reading"] == 120.5 and snap["scale"] == 1.0 and snap["unit"] == "mm"
