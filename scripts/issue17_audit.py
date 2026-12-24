"""Check coverage denominators, causal-pair admission and published evidence."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import zipfile
from collections import Counter
from pathlib import Path

try:
    from .public_evidence_manifest import audit
except ImportError:
    from public_evidence_manifest import audit

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = Path("experiments/external-terminal-bench-fix-code-vulnerability/file-interface-v1/evidence/public-submanifest-2026-12-07.json")
PILOT = Path("experiments/infoorgbench-autorubric-2026-12-05/infoorgbench-design-mini-001/runs/pilot-20261207T093445Z-codex-6f332f6b")
MATCHED_STUDY = Path("experiments/infoorg-match-20261207")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def lf_bytes(path: Path) -> bytes:
    """评分器按平台写行尾（Windows CRLF / Linux LF），比较前只规范化行尾。"""
    return path.read_bytes().replace(b"\r\n", b"\n")


def audit_coverage(formal: dict, coverage: dict) -> dict:
    rows = formal["included"]
    cells = {(row["task"], row["product"]) for row in rows}
    formal_ids = {row["run_id"] for row in rows}
    observed = [run for cell in coverage["cells"] for run in cell["runs"]]
    eligible = [(run["run_id"], cell["task"], cell["product"])
                for cell in coverage["cells"] for run in cell["runs"] if run["eligible"]]
    eligible_ids = {run_id for run_id, _, _ in eligible}
    formal_identity = {(row["run_id"], row["task"], row["product"]) for row in rows}
    if len(formal_ids) != len(rows) or formal_ids != eligible_ids:
        raise ValueError("formal run identities disagree with coverage snapshot")
    if len(eligible) != len(eligible_ids) or set(eligible) != formal_identity:
        raise ValueError("formal run task/product cells disagree with coverage snapshot")
    if coverage["observed_run_records"] != len(observed):
        raise ValueError("observed run count disagrees with coverage snapshot")
    if coverage["formal_run_records"] != len(rows):
        raise ValueError("formal run count disagrees with coverage snapshot")
    if coverage["formal_cells"] != len(cells):
        raise ValueError("formal cell count disagrees with coverage snapshot")
    tracks = Counter(row["comparison_track"] for row in rows)
    pairs = formal["causal_pairs"]
    for pair in pairs:
        members = [row for row in rows if row["comparison_track"] == "A_same_model_cli"
                   and row["task"] == pair["task"]
                   and row["task_revision"] == pair["task_revision"]
                   and row["control_contract_sha256"] == pair["control_contract_sha256"]
                   and row["causal_eligible"]]
        if {row["product"] for row in members} != {"codex", "dsh"}:
            raise ValueError("causal pair lacks admitted same-model Codex/DSH members")
    return {
        "observed_run_records": len(observed),
        "formal_run_records": len(rows), "formal_cells": len(cells),
        "planned_cells": coverage["planned_cells"],
        "tracks": dict(sorted(tracks.items())), "causal_pairs": len(pairs),
        "run_records_per_cell": {f"{task}/{product}": sum(row["task"] == task and row["product"] == product
                                                      for row in rows)
                                 for task, product in sorted(cells)},
        "attribution": "controlled_pairs_available" if pairs else "no_controlled_pair",
    }


def audit_public(repo: Path, expected: dict, tracked: set[Path]) -> dict:
    verified = excluded = 0
    for relative, frozen in expected.items():
        current = audit(repo / relative, tracked)
        if current["source_manifest_sha256"] != frozen["source_manifest_sha256"]:
            raise ValueError(f"historical manifest changed: {relative}")
        if current["mismatched"] or current["verified"] != frozen["verified"]:
            raise ValueError(f"public evidence changed: {relative}")
        frozen_excluded = {row["path"] for key in ("missing", "local_only") for row in frozen[key]}
        current_excluded = {row["path"] for key in ("missing", "local_only") for row in current[key]}
        if current_excluded != frozen_excluded:
            raise ValueError(f"public exclusion set changed: {relative}")
        verified += len(current["verified"])
        excluded += len(current_excluded)
    return {"public_verified": verified, "not_published": excluded}


def audit_run(run: Path, *, require_complete: bool = False) -> dict:
    manifest = json.loads((run / "evidence/artifact-manifest.json").read_text(encoding="utf-8"))
    listed = [entry["path"] for entry in manifest["files"]]
    if len(listed) != len(set(listed)):
        raise ValueError("duplicate paths in run manifest")
    for entry in manifest["files"]:
        target = (run / entry["path"]).resolve()
        if not target.is_relative_to(run.resolve()) or not target.is_file() or sha(target) != entry["sha256"]:
            raise ValueError(f"run evidence changed: {entry['path']}")
    actual = {path.relative_to(run).as_posix() for path in run.rglob("*")
              if path.is_file() and path.name != "artifact-manifest.json"}
    unmanifested = sorted(actual - set(listed))
    if require_complete and unmanifested:
        raise ValueError(f"run evidence omitted from manifest: {unmanifested}")
    return {"run_id": run.name, "verified_files": len(listed),
            "unmanifested_files": unmanifested}


def audit_matched_pair(repo: Path) -> dict:
    study = repo / MATCHED_STUDY
    plan = json.loads((study / "preregistration.json").read_text(encoding="utf-8"))
    review = json.loads((study / "review.json").read_text(encoding="utf-8"))
    if plan["record_type"] != "preregistration" or review["causal_admission"] is not False:
        raise ValueError("matched pilot must remain a preregistered exploratory observation")
    frozen = {"task/prompt.txt": plan["prompt_sha256"]}
    frozen.update({f"task/inputs/{name}": digest for name, digest in plan["input_hashes"].items()})
    frozen.update({entry["path"]: entry["sha256"] for entry in plan["judge_files"]})
    bundle = study / "control/frozen-source.zip"
    if sha(bundle) != review["frozen_source_zip_sha256"] or len(frozen) != review["frozen_source_files"]:
        raise ValueError("matched pilot frozen source bundle changed")
    with zipfile.ZipFile(bundle) as source:
        if set(source.namelist()) != set(frozen):
            raise ValueError("matched pilot frozen source file set changed")
        for name, digest in frozen.items():
            if hashlib.sha256(source.read(name)).hexdigest() != digest:
                raise ValueError(f"matched pilot frozen source changed: {name}")
    if {row["product"] for row in plan["runs"]} != {"codex", "dsh"} or len(plan["runs"]) != 2:
        raise ValueError("matched pilot arms changed")
    scores = {}
    files = {}
    for row in plan["runs"]:
        run = study / "runs" / row["run_id"]
        status = json.loads((run / "run-status.json").read_text(encoding="utf-8"))
        launch = json.loads((run / "evidence/launch.json").read_text(encoding="utf-8"))
        context = json.loads((run / "evidence/native-context.json").read_text(encoding="utf-8"))
        isolation = json.loads((run / "evidence/isolation.json").read_text(encoding="utf-8"))
        result = json.loads((run / "result.json").read_text(encoding="utf-8"))
        observation = json.loads((run / "evidence/rubric-observations.json").read_text(encoding="utf-8"))
        entry = next(item for item in review["runs"] if item["run_id"] == row["run_id"])
        if (plan["created_utc"] >= launch["start_utc"] or context["model"] != plan["model"]
                or status["adjudication"] != "pending_review" or status["comparison_admission"] != "exploratory_only"
                or launch["exit_code"] != 0 or launch["timed_out"]
                or isolation["mounts"] or isolation["privileged"] or isolation["probe"]["records"] != 51
                or not result["valid_output"] or result["unplaced"] != 0
                or entry["adjudication"] != status["adjudication"] or entry["product"] != row["product"]
                or not (result["structure_score"] == status["native_score"] == entry["native_score"])):
            raise ValueError(f"matched pilot admission/evidence mismatch: {run.name}")
        if {d: v["status"] for d, v in observation["dimensions"].items()} != entry["dimension_status"]:
            raise ValueError(f"matched pilot dimension observations changed: {run.name}")
        source_inputs = plan["input_hashes"]
        initial = {p.name: sha(p) for p in (run / "evidence/initial_workspace/inbox").glob("*.txt")}
        final = {p.name: sha(p) for p in (run / "workspace").rglob("*.txt")}
        if initial != source_inputs or final != source_inputs:
            raise ValueError(f"matched pilot record bytes changed: {run.name}")
        files[row["product"]] = audit_run(run, require_complete=True)["verified_files"]
        with tempfile.TemporaryDirectory() as tmp:
            copied = Path(tmp) / run.name
            shutil.copytree(run, copied)
            source_root = Path(tmp) / "frozen"
            with zipfile.ZipFile(bundle) as source:
                for name in frozen:
                    target = source_root / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(source.read(name))
            scored = subprocess.run([sys.executable, str(source_root / "judge/benchmark/run_task.py"),
                                     "score", str(copied)], capture_output=True, text=True,
                                    encoding="utf-8", errors="replace")
            if (scored.returncode
                    or lf_bytes(copied / "result.json") != lf_bytes(run / "result.json")
                    or lf_bytes(copied / "output.json") != lf_bytes(run / "output.json")):
                raise ValueError(f"matched pilot official scorer replay changed: {run.name}")
        scores[row["product"]] = result["structure_score"]
    delta = scores["dsh"] - scores["codex"]
    if abs(delta - review["delta_dsh_minus_codex"]) > 1e-12:
        raise ValueError("matched pilot delta changed")
    return {"study_id": plan["study_id"], "scores": scores,
            "delta_dsh_minus_codex": delta, "verified_files": files,
            "frozen_source_files": len(frozen), "causal_admission": False}


def main() -> None:
    repo = ROOT
    formal = json.loads((repo / "Log-analyse/S-batch/formal-results.json").read_text(encoding="utf-8"))
    coverage = json.loads((repo / "Log-analyse/S-batch/coverage-status.json").read_text(encoding="utf-8"))
    expected = json.loads((repo / PUBLIC).read_text(encoding="utf-8"))
    names = subprocess.check_output(["git", "ls-files", "-z"], cwd=repo).decode("utf-8").split("\0")
    tracked = {(repo / name).resolve() for name in names if name}
    result = {
        "coverage": audit_coverage(formal, coverage),
        "public_evidence": audit_public(repo, expected, tracked),
        "pilot_run": audit_run(repo / PILOT),
        "matched_pilot": audit_matched_pair(repo),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
