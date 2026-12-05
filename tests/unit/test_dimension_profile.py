import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))

import dimension_profile as dp  # noqa: E402


def _write_map(tmp_path: Path) -> Path:
    mapping = {
        "schema_version": 1,
        "dimensions": [{"id": f"D{i}", "name": f"维度{i}"} for i in range(1, 8)],
        "profile_tasks": [
            {"task": "S06", "primary": ["D2"], "secondary": ["D1"]},
            {"task": "S11", "primary": ["D3"], "secondary": ["D7"]},
        ],
    }
    path = tmp_path / "dimensions.json"
    path.write_text(json.dumps(mapping), encoding="utf-8")
    return path


def _write_run(root: Path, task: str, product: str, run: int, *, tiers: dict, behavior_max: float,
               eligible: bool = True, ruling: str = "pass",
               at: str = "2026-11-09T23:00:00+08:00", cell_max: float | None = 1.0,
               run_id: str | None = None) -> Path:
    run_dir = root / task / product / f"run{run}"
    run_dir.mkdir(parents=True)
    run_id = run_id or f"run-{task}-{product}-{run}"
    (run_dir / "run.json").write_text(json.dumps({
        "schema_version": 3,
        "run_id": run_id,
        "task": task,
        "product": product,
        "trial": run,
        "adjudication": {
            "official_eligible": eligible,
            "final_ruling": ruling,
            "adjudicated_at": at,
        },
        "diagnostics": {"evidence_grade": "C"},
        "collection_verification": {"mode": "native_trace"},
    }), encoding="utf-8")
    per_cell = cell_max if cell_max is not None else behavior_max / len(tiers)
    score = round(sum(tier / 3 * per_cell for tier in tiers.values()), 2)
    (run_dir / "score.json").write_text(json.dumps({
        "behavior_tiers": tiers,
        "behavior_max": behavior_max,
        "behavior_score": score,
        "final_ruling": ruling,
        "official_eligible": eligible,
    }), encoding="utf-8")
    if cell_max is not None:
        (run_dir / "grade.yaml").write_text(
            f"run_id: {run_id}\nstatus: signed_off\n"
            f"weighting: {{cell_max: {cell_max}, behavior_max: {behavior_max}}}\n", encoding="utf-8")
    return run_dir


def _dim(profile: dict, dim_id: str) -> dict:
    return next(item for item in profile["dimensions"] if item["id"] == dim_id)


def test_aggregates_by_declared_dimension_and_keeps_unmapped_out(tmp_path):
    runs = tmp_path / "runs"
    _write_run(runs, "S06", "codex", 3, behavior_max=4.0,
               tiers={"D2-1": 3, "D2-2": 2, "D1-1": 1, "common-1": 0})
    _write_run(runs, "S11", "codex", 4, behavior_max=6.0, cell_max=1.5,
               tiers={"D3-1": 3, "D7-1": 2, "D1-1": 3, "common-1": 1})

    profile = dp.build_profile(_write_map(tmp_path), runs)

    assert _dim(profile, "D2")["cells"] == 2
    assert _dim(profile, "D2")["rate"] == pytest.approx(5 / 6, abs=1e-4)
    assert _dim(profile, "D1")["cells"] == 1
    assert _dim(profile, "D1")["rate"] == pytest.approx(1 / 3, abs=1e-4)
    assert _dim(profile, "D3")["rate"] == pytest.approx(1.0)
    assert _dim(profile, "D7")["rate"] == pytest.approx(2 / 3, abs=1e-4)
    assert len(profile["generic_cells"]) == 2
    assert len(profile["unmapped_cells"]) == 1
    assert profile["unmapped_cells"][0]["cell"] == "D1-1"
    assert profile["unmapped_cells"][0]["task"] == "S11"
    assert Path(profile["runs"][0]["sources"]["run"]).parts[-2:] == ("run3", "run.json")
    assert Path(profile["runs"][0]["sources"]["score"]).parts[-2:] == ("run3", "score.json")
    assert "grade.yaml" in dp.render_markdown(profile)


def test_same_product_task_takes_latest_run_without_double_counting(tmp_path):
    runs = tmp_path / "runs"
    _write_run(runs, "S11", "dsh", 4, behavior_max=6.0, cell_max=1.5,
               at="2026-11-07T21:26:00+08:00", run_id="early",
               tiers={"D3-1": 3, "D7-1": 3, "D1-1": 3, "common-1": 1})
    _write_run(runs, "S11", "dsh", 6, behavior_max=6.0, cell_max=1.5,
               at="2026-11-17T16:26:00+08:00", ruling="fail", run_id="later",
               tiers={"D3-1": 0, "D7-1": 0, "D1-1": 0, "common-1": 1})

    profile = dp.build_profile(_write_map(tmp_path), runs)

    assert len(profile["runs"]) == 1
    assert profile["runs"][0]["run_id"] == "later"
    assert _dim(profile, "D3")["cells"] == 1
    assert any("同格重复观察" in item["reason"] and "run4" in item["run_dir"]
               for item in profile["excluded"])


def test_ineligible_runs_are_excluded_not_scored(tmp_path):
    runs = tmp_path / "runs"
    _write_run(runs, "S06", "codex", 1, behavior_max=4.0, eligible=False, ruling="pending",
               tiers={"D2-1": 3, "D2-2": 3, "D1-1": 3, "common-1": 3})

    profile = dp.build_profile(_write_map(tmp_path), runs)

    assert profile["runs"] == []
    assert all(item["cells"] == 0 for item in profile["dimensions"])
    assert any("未进入正式准入" in item["reason"] for item in profile["excluded"])


def test_missing_grade_is_not_treated_as_signed(tmp_path):
    runs = tmp_path / "runs"
    _write_run(runs, "S06", "codex", 1, behavior_max=4.0, cell_max=None,
               tiers={"D2-1": 3, "D2-2": 3, "D1-1": 0, "common-1": 0})

    profile = dp.build_profile(_write_map(tmp_path), runs)

    assert _dim(profile, "D2")["cells"] == 0
    assert any("缺已签认行为格位" in item["reason"] for item in profile["excluded"])


def test_grade_for_different_run_is_not_treated_as_signed(tmp_path):
    runs = tmp_path / "runs"
    run_dir = _write_run(runs, "S06", "codex", 1, behavior_max=4.0,
                         tiers={"D2-1": 3}, run_id="expected-run")
    grade = run_dir / "grade.yaml"
    grade.write_text(grade.read_text(encoding="utf-8").replace("expected-run", "other-run"),
                     encoding="utf-8")

    profile = dp.build_profile(_write_map(tmp_path), runs)

    assert profile["runs"] == []
    assert any("缺已签认行为格位" in item["reason"] for item in profile["excluded"])
