import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))

import p0_dsh_isolated as p0  # noqa: E402


def test_budget_log_refuses_to_overwrite_recorded_run(tmp_path: Path):
    first = p0.budget_log(tmp_path, "arm-b-r2")
    first.write_text('{"event":"ready"}\n', encoding="utf-8")

    with pytest.raises(ValueError, match="already recorded"):
        p0.budget_log(tmp_path, "arm-b-r2")

    assert first.read_text(encoding="utf-8") == '{"event":"ready"}\n'


def test_summarize_budget_keeps_reserved_and_actual_separate(tmp_path: Path):
    rows = [
        {"event": "ready", "limit_cny": 10},
        {"event": "reservation", "call": 1, "reserve_cny": 0.5, "cumulative_reserved_cny": 0.5},
        {"event": "usage", "call": 1, "usage": {"input_tokens": 1000, "output_tokens": 0}},
        {"event": "usage", "call": 1, "usage": {"input_tokens": 1000, "output_tokens": 2000}},
        {"event": "completed", "call": 1, "http_status": 200},
        {"event": "reservation", "call": 2, "reserve_cny": 0.25, "cumulative_reserved_cny": 0.75},
        {"event": "usage", "call": 2, "usage": {"input_tokens": 500, "cache_read_input_tokens": 500,
                                                "output_tokens": 1000}},
        {"event": "blocked_or_error", "reason": "budget_limit", "cumulative_reserved_cny": 0.75},
    ]
    path = tmp_path / "budget-arm-a1-r1.jsonl"
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")

    summary = p0.summarize_budget(path)

    assert summary["reserved_cny"] == 0.75
    assert summary["calls"] == 2
    assert summary["blocked_requests"] == 1
    # 同一 call 的流式 usage 只取各字段最大值：输入 1000 + 500，缓存 500，输出 2000 + 1000。
    assert summary["actual_cny_estimate"] == pytest.approx(0.028, abs=1e-9)
    assert summary["reserved_cny"] != summary["actual_cny_estimate"]
