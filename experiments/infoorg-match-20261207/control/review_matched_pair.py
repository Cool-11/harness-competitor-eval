"""Verify a preregistered matched-model pilot against frozen source and native score."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess
import sys

study = Path(sys.argv[1]).resolve()
root = study.parents[1]
prereg = json.loads((study / "preregistration.json").read_text(encoding="utf-8"))
assert prereg["created_utc"] < min(json.loads((Path(r["path"]) / "evidence/launch.json").read_text(encoding="utf-8"))["start_utc"] for r in prereg["runs"])
assert len(prereg["runs"]) == 2 and {r["product"] for r in prereg["runs"]} == {"codex", "dsh"}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


assert sha(root / "task/prompt.txt") == prereg["prompt_sha256"]
for name, digest in prereg["input_hashes"].items():
    assert sha(root / "task/inputs" / name) == digest
for entry in prereg["judge_files"]:
    assert sha(root / entry["path"]) == entry["sha256"]

key = Path(r"F:\for-project-new\harness-competitor-eval\.secrets\deepseek.key").read_text(encoding="utf-8").strip().encode()
assert key
review = {"schema": "matched-model-review-v1", "reviewer": "automated_author_side",
          "created_utc": datetime.now(timezone.utc).isoformat(),
          "study_id": prereg["study_id"], "record_type": "exploratory_matched_model_review",
          "runs": [], "causal_admission": False,
          "causal_limitations": ["Codex Responses vs DSH Messages wire API",
                                  "Codex external-container permission bypass vs DSH workspace-write",
                                  "harness-specific tools, prompts and orchestration",
                                  "one run per arm; no independent repetitions"]}
for row in prereg["runs"]:
    run = Path(row["path"]).resolve()
    assert run == study / "runs" / row["run_id"]
    ev = run / "evidence"
    prepare = json.loads((run / "prepare.json").read_text(encoding="utf-8"))
    launch = json.loads((ev / "launch.json").read_text(encoding="utf-8"))
    isolation = json.loads((ev / "isolation.json").read_text(encoding="utf-8"))
    context = json.loads((ev / "native-context.json").read_text(encoding="utf-8"))
    status = json.loads((run / "run-status.json").read_text(encoding="utf-8"))
    result = json.loads((run / "result.json").read_text(encoding="utf-8"))
    dims = json.loads((ev / "rubric-observations.json").read_text(encoding="utf-8"))["dimensions"]
    assert prepare["run_id"] == row["run_id"] == launch["run_id"] == status["run_id"]
    assert prepare["model"] == context["model"] == "deepseek-flash"
    assert status["model_observed"] == context["model"]
    assert context["provider"] in ({"codex": "deepseek", "dsh": "deepseek-official"}[row["product"]],)
    assert launch["exit_code"] == 0 and not launch["timed_out"]
    assert status["official_scorer_exit_code"] == 0
    assert isolation["mounts"] == [] and isolation["privileged"] is False
    assert isolation["probe"] == {"forbidden": [], "records": 51, "check": True}
    assert result["valid_output"] is True and result["unplaced"] == 0
    assert status["native_score"] == result["structure_score"]
    assert all(dims[d]["status"] == "pass" for d in ("D1", "D2", "D5", "D7"))
    assert all(dims[d]["status"] == "NA" for d in ("D3", "D4", "D6"))
    if row["product"] == "codex":
        session = next((ev / "sessions").rglob("*.jsonl"))
        turns = [json.loads(line)["payload"] for line in session.read_text(encoding="utf-8").splitlines()
                 if json.loads(line).get("type") == "turn_context"]
        assert turns and {turn["model"] for turn in turns} == {"deepseek-flash"}
        assert {turn["effort"] for turn in turns} == {"high"}
    else:
        assert context["reasoning"] == "high" and context["sampling"] == "provider_default"
    initial = {p.name: sha(p) for p in (ev / "initial_workspace/inbox").glob("*.txt")}
    final = {p.name: sha(p) for p in (run / "workspace").rglob("*.txt")}
    assert initial == final == prereg["input_hashes"]

    # Replay the frozen native checker on an isolated copy, preserving the first scored run.
    staging = study / ("_recompute_" + row["product"])
    assert not staging.exists() and staging.parent == study
    shutil.copytree(run, staging)
    try:
        replay = subprocess.run([sys.executable, str(root / "judge/benchmark/run_task.py"),
                                 "score", str(staging)], capture_output=True, text=True,
                                encoding="utf-8", errors="replace")
        assert replay.returncode == 0, replay.stderr[:500]
        assert json.loads((staging / "result.json").read_text(encoding="utf-8")) == result
        assert json.loads((staging / "output.json").read_text(encoding="utf-8")) == json.loads((run / "output.json").read_text(encoding="utf-8"))
        replay_result = {"exit_code": replay.returncode, "result_sha256": sha(staging / "result.json"),
                         "output_sha256": sha(staging / "output.json")}
    finally:
        assert staging.resolve().parent == study
        shutil.rmtree(staging)
    (ev / "artifact-manifest.first.json").write_bytes((ev / "artifact-manifest.json").read_bytes())
    files = [{"path": p.relative_to(run).as_posix(), "sha256": sha(p)}
             for p in sorted(run.rglob("*")) if p.is_file() and p.name != "artifact-manifest.json"]
    (ev / "artifact-manifest.json").write_text(json.dumps({"files": files}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if any(key in p.read_bytes() for p in run.rglob("*") if p.is_file()):
        raise RuntimeError("API key found in archive material")
    review["runs"].append({"run_id": row["run_id"], "product": row["product"],
        "native_score": result["structure_score"], "valid_output": result["valid_output"],
        "unplaced": result["unplaced"], "exact_tree": result["exact_tree"],
        "native_context": context, "dimension_status": {d: item["status"] for d, item in dims.items()},
        "evidence_files_verified": len(files), "replay": replay_result,
        "adjudication": status["adjudication"]})
review["delta_dsh_minus_codex"] = (next(r["native_score"] for r in review["runs"] if r["product"] == "dsh")
                                   - next(r["native_score"] for r in review["runs"] if r["product"] == "codex"))
(study / "review.json").write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"study_id": prereg["study_id"], "delta": review["delta_dsh_minus_codex"],
                  "scores": {r["product"]: r["native_score"] for r in review["runs"]},
                  "replay": {r["product"]: r["replay"]["exit_code"] for r in review["runs"]}}, ensure_ascii=False))
