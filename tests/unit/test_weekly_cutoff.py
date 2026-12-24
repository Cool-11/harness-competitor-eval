import hashlib
import json
import shutil

import pytest

from scripts import issue17_audit as audit


def test_review_score_cannot_drift_when_status_matches(tmp_path):
    study = tmp_path / audit.MATCHED_STUDY
    shutil.copytree(audit.ROOT / audit.MATCHED_STUDY, study)
    review = study / "review.json"
    data = json.loads(review.read_text(encoding="utf-8"))
    data["runs"][0]["native_score"] = 1
    review.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match="admission/evidence mismatch"):
        audit.audit_matched_pair(tmp_path)


@pytest.mark.parametrize("scores, expected", [
    ([[7, 4, 7], [7, 4, 7]], "reversal"),
    ([[7, 4.001, 7], [7, 4, 7]], "negative"),
    ([[7, 3, 6], [7, 4, 6.99]], "negative"),
    ([[7, 7, 7], [7, 7, 7]], "negative"),
    ([[6, 0, 7], [7, 0, 7]], "baseline_stop"),
    ([[7, None, 7], [7, 0, 7]], "incomplete"),
    ([[7, 0, 7]], "incomplete"),
    ([[7, -1, 7], [7, 0, 7]], "incomplete"),
])
def test_fs_two_repeats(scores, expected):
    from scripts.fs_probe_comparator import classify
    assert classify(scores) == expected


@pytest.mark.parametrize("family, count, digest", [
    ("Recap", 51, "833734e59da3b40a6e393bc2de0c482c5e2dd11f60fb9785622b8a35c95072b6"),
    ("Design", 36, "5fd323b20198bff999c87da774b1c1f135ee818ee685baf77d3bf79ad3644852"),
])
def test_infoorg_sources_and_notices(family, count, digest):
    # SHA-256 of the upstream files after CRLF -> LF, see the dated source review.
    folder = audit.ROOT / "experiments/infoorgbench-autorubric-2026-12-05"
    task = folder / f"infoorgbench-{family.lower()}-mini-001"
    lock = json.loads((task / "source.lock.json").read_text(encoding="utf-8"))
    assert lock["benchmark_commit"] == "98b7dc9d6738cfaa97db97850df6fcc1ee90b988"
    packet = f"benchmark/inputs/public/{family}/mini-001.json"
    for filename, expected in {
        packet: digest,
        "LICENSE": "646f8936b8ddcd14e13e578ff6857e368780b0d1a4f6066bee89211923a373e2",
        "NOTICE.md": "02a08236332e8f0ef2ffc4650e865dd45857c7e6fc09530ba4886e0fef6cc0ae",
    }.items():
        assert hashlib.sha256(audit.lf_bytes(task / "judge" / filename)).hexdigest() == expected
    rows = json.loads((task / "judge" / packet).read_text(encoding="utf-8"))["records"]
    files = {p.stem: p.read_text(encoding="utf-8") for p in (task / "task/inputs").glob("*.txt")}
    assert len(files) == len(rows) == count
    assert files == {row["id"]: row["text"].replace("\r\n", "\n") for row in rows}
