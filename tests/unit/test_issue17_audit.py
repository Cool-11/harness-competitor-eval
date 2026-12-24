import hashlib
import json

import pytest

from scripts.issue17_audit import audit_coverage, audit_public, audit_run


def test_coverage_rejects_run_count_used_as_cell_count():
    formal = {"included": [
        {"run_id": "r1", "task": "S11", "product": "dsh", "comparison_track": "B_native_product"},
        {"run_id": "r2", "task": "S11", "product": "dsh", "comparison_track": "M_mechanism"},
    ], "causal_pairs": []}
    coverage = {"observed_run_records": 3, "formal_run_records": 2,
                "formal_cells": 1, "planned_cells": 10,
                "cells": [{"task": "S11", "product": "dsh", "runs": [
                    {"run_id": "r1", "eligible": True},
                    {"run_id": "r2", "eligible": True},
                    {"run_id": "r3", "eligible": False}]}]}
    assert audit_coverage(formal, coverage)["attribution"] == "no_controlled_pair"
    with pytest.raises(ValueError, match="cell count"):
        audit_coverage(formal, {**coverage, "formal_cells": 2})
    with pytest.raises(ValueError, match="same-model"):
        audit_coverage({**formal, "causal_pairs": [{"task": "S11", "task_revision": "v1",
                     "control_contract_sha256": "x"}]}, coverage)
    with pytest.raises(ValueError, match="identities"):
        audit_coverage(formal, {**coverage, "cells": [{"task": "S11", "product": "dsh", "runs": [
            {"run_id": "r1", "eligible": True}, {"run_id": "other", "eligible": True},
            {"run_id": "r3", "eligible": False}]}]})
    with pytest.raises(ValueError, match="observed run count"):
        audit_coverage(formal, {**coverage, "observed_run_records": 1})
    with pytest.raises(ValueError, match="task/product cells"):
        audit_coverage(formal, {**coverage, "cells": [{"task": "S11", "product": "codex",
            "runs": [{"run_id": "r1", "eligible": True}, {"run_id": "r2", "eligible": True},
                     {"run_id": "r3", "eligible": False}]}]})


def test_public_subset_rejects_changed_bytes_and_unlisted_exclusion(tmp_path):
    source = tmp_path / "source"
    source.mkdir()
    good = source / "good.txt"
    good.write_bytes(b"exact\r\n")
    missing = {"path": "cache.pyc", "bytes": 1, "sha256": "x"}
    entry = {"path": "good.txt", "bytes": 7,
             "sha256": hashlib.sha256(good.read_bytes()).hexdigest()}
    manifest = source / "manifest.json"
    manifest.write_text(json.dumps([entry, missing]), encoding="utf-8")
    expected = {"source/manifest.json": {
        "source_manifest_sha256": hashlib.sha256(manifest.read_bytes()).hexdigest(),
        "verified": [entry], "missing": [], "local_only": [missing],
    }}
    assert audit_public(tmp_path, expected, {good.resolve()}) == {
        "public_verified": 1, "not_published": 1}
    good.write_bytes(b"exact\n")
    with pytest.raises(ValueError, match="public evidence changed"):
        audit_public(tmp_path, expected, {good.resolve()})


def test_run_evidence_hash_rejects_changed_artifact(tmp_path):
    evidence = tmp_path / "evidence"
    evidence.mkdir()
    artifact = tmp_path / "artifact.txt"
    artifact.write_bytes(b"result")
    (evidence / "artifact-manifest.json").write_text(json.dumps({"files": [{
        "path": "artifact.txt", "sha256": hashlib.sha256(b"result").hexdigest()}]}))
    assert audit_run(tmp_path)["verified_files"] == 1
    (evidence / "extra.txt").write_bytes(b"extra")
    assert audit_run(tmp_path)["unmanifested_files"] == ["evidence/extra.txt"]
    with pytest.raises(ValueError, match="omitted"):
        audit_run(tmp_path, require_complete=True)
    (evidence / "artifact-manifest.json").write_text(json.dumps({"files": [
        {"path": "artifact.txt", "sha256": hashlib.sha256(b"result").hexdigest()},
        {"path": "artifact.txt", "sha256": hashlib.sha256(b"result").hexdigest()},
    ]}))
    with pytest.raises(ValueError, match="duplicate"):
        audit_run(tmp_path)
    (evidence / "artifact-manifest.json").write_text(json.dumps({"files": [
        {"path": "artifact.txt", "sha256": hashlib.sha256(b"result").hexdigest()}]}))
    artifact.write_bytes(b"changed")
    with pytest.raises(ValueError, match="run evidence changed"):
        audit_run(tmp_path)
