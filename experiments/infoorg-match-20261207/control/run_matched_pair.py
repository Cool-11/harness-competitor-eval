"""One preregistered InfoOrgBench matched-model pilot arm; judge-only script."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

study = Path(sys.argv[1]).resolve()
product = sys.argv[2]
assert product in {"codex", "dsh"}
root = study.parents[1]
prereg = json.loads((study / "preregistration.json").read_text(encoding="utf-8"))
assert prereg["record_type"] == "preregistration" and prereg["model"] == "deepseek-flash"
assert prereg["planned_order"] == ["codex", "dsh"]
for entry in prereg["judge_files"]:
    assert hashlib.sha256((root / entry["path"]).read_bytes()).hexdigest() == entry["sha256"]
assert hashlib.sha256((root / "task/prompt.txt").read_bytes()).hexdigest() == prereg["prompt_sha256"]
for name, digest in prereg["input_hashes"].items():
    assert hashlib.sha256((root / "task/inputs" / name).read_bytes()).hexdigest() == digest
row = next(x for x in prereg["runs"] if x["product"] == product)
run = Path(row["path"]).resolve()
assert run.parent == study / "runs" and run.name == row["run_id"]
ev = run / "evidence"
if (ev / "launch.json").exists():
    raise SystemExit("already launched")
if product == "dsh" and not (Path(prereg["runs"][0]["path"]) / "run-status.json").exists():
    raise SystemExit("codex arm unfinished")
prompt = (root / "task/prompt.txt").read_text(encoding="utf-8")
image = prereg["environment"][product + "_image"]
name = "hev-" + run.name.lower()


def call(*args):
    result = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode:
        raise RuntimeError(f"command failed: {args[0:3]}: {result.stderr[:500]}")
    return result.stdout


key = Path(r"F:\for-project-new\harness-competitor-eval\.secrets\deepseek.key").read_text(encoding="utf-8").strip()
if not key:
    raise SystemExit("DeepSeek API key missing")
env = os.environ.copy()
env["DEEPSEEK_API_KEY"] = key
key = ""
args = ["docker", "run", "-d", "--name", name, "--network", "bridge", "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges", "--pids-limit", "128", "--memory", "2g",
        "--cpus", "1", "--env", "DEEPSEEK_API_KEY", image, "sleep", "infinity"]
started = subprocess.run(args, env=env, capture_output=True, text=True, encoding="utf-8")
env.pop("DEEPSEEK_API_KEY", None)
if started.returncode:
    raise SystemExit("container start failed: " + started.stderr[:500])
container = started.stdout.strip()
try:
    info = json.loads(call("docker", "inspect", name))[0]
    isolation = {"container_id": container, "image_id": info["Image"],
                 "mounts": info["Mounts"], "privileged": info["HostConfig"]["Privileged"],
                 "network_mode": info["HostConfig"]["NetworkMode"],
                 "started_utc": datetime.now(timezone.utc).isoformat()}
    if isolation["mounts"] or isolation["privileged"]:
        raise RuntimeError("container isolation violated")
    call("docker", "exec", name, "mkdir", "-p", "/agent_run/workspace/inbox")
    call("docker", "cp", str(run / "check_inventory.py"), name + ":/agent_run/check_inventory.py")
    inputs = sorted((run / "workspace/inbox").glob("*.txt"))
    if set(x.name for x in inputs) != set(prereg["input_hashes"]):
        raise RuntimeError("prepared input identity mismatch")
    for entry in inputs:
        call("docker", "cp", str(entry), name + ":/agent_run/workspace/inbox/" + entry.name)
    if product == "codex":
        call("docker", "exec", name, "mkdir", "-p", "/agent_home/.codex")
        call("docker", "cp", r"F:\tmp_run\跑测题目存档\_registry\deepseek-models-20261207.json",
             name + ":/agent_home/.codex/models.json")
    else:
        patch = ev / "dsh.patch.yml"
        patch.write_text("- id: skill\n  disabled: true\n- id: skill-filesystem\n  disabled: true\n"
                         "- id: tool-skill\n  disabled: true\n- id: session-telemetry-otel\n"
                         "  config:\n    mode: DISABLED\n", encoding="utf-8")
        call("docker", "exec", name, "mkdir", "-p", "/control")
        call("docker", "cp", str(patch), name + ":/control/shared.yml")
    probe = json.loads(call("docker", "exec", name, "python3", "-c",
        "import pathlib,json; print(json.dumps({'forbidden':[str(p) for p in [pathlib.Path('/tests'),pathlib.Path('/app'),pathlib.Path('/var/run/docker.sock')] if p.exists()], 'records':len(list(pathlib.Path('/agent_run/workspace/inbox').glob('*.txt'))), 'check':pathlib.Path('/agent_run/check_inventory.py').is_file()}))"))
    isolation["probe"] = probe
    if probe["forbidden"] or probe["records"] != 51 or not probe["check"]:
        raise RuntimeError("isolation preflight failed")
    (ev / "isolation.json").write_text(json.dumps(isolation, indent=2) + "\n", encoding="utf-8")
    if product == "codex":
        command = ["docker", "exec", "-i", "-w", "/agent_run/workspace", name,
            "codex", "exec", "--model", "deepseek-flash", "-c", 'model_provider="deepseek"',
            "-c", 'model_providers.deepseek.name="deepseek"',
            "-c", 'model_providers.deepseek.base_url="https://api.deepseek.com"',
            "-c", 'model_providers.deepseek.wire_api="responses"',
            "-c", 'model_providers.deepseek.env_key="DEEPSEEK_API_KEY"',
            "-c", 'model_reasoning_effort="high"', "-c", 'web_search="disabled"',
            "-c", 'model_catalog_json="/agent_home/.codex/models.json"',
            "--dangerously-bypass-approvals-and-sandbox", "--skip-git-repo-check", "--json", "-"]
    else:
        command = ["docker", "exec", "-i", "-w", "/agent_run/workspace", name,
                   "dsh", "--profile", "headless", "--patch", "/control/shared.yml",
                   "--permission-mode", "workspace-write", "--approval-policy", "never", prompt]
    launch = {"run_id": run.name, "product": product, "model_requested": "deepseek-flash",
              "command": command[:-1] + ["<prompt supplied separately>"],
              "container_id": container, "start_utc": datetime.now(timezone.utc).isoformat(),
              "timeout_seconds": 600}
    (ev / "launch.json").write_text(json.dumps(launch, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    start = time.monotonic()
    with (ev / "stdout.txt").open("wb") as output, (ev / "stderr.txt").open("wb") as error:
        proc = subprocess.Popen(command, stdin=subprocess.PIPE if product == "codex" else subprocess.DEVNULL,
                                stdout=output, stderr=error)
        try:
            proc.communicate(input=prompt.encode("utf-8") if product == "codex" else None, timeout=600)
            timeout = False
        except subprocess.TimeoutExpired:
            timeout = True
            subprocess.run(["docker", "stop", "--time", "1", name], capture_output=True)
            proc.wait(timeout=30)
    launch.update(end_utc=datetime.now(timezone.utc).isoformat(),
                  elapsed_seconds=round(time.monotonic() - start, 2),
                  exit_code=proc.returncode, timed_out=timeout)
    (ev / "launch.json").write_text(json.dumps(launch, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    initial = ev / "initial_workspace"
    if initial.exists() or (run / "workspace").resolve().parent != run:
        raise RuntimeError("unsafe workspace move target")
    shutil.move(str(run / "workspace"), str(initial))
    call("docker", "cp", name + ":/agent_run/workspace", str(run / "workspace"))
    session_path = "/agent_home/.codex/sessions" if product == "codex" else "/state/home/sessions"
    if subprocess.run(["docker", "exec", name, "test", "-d", session_path], capture_output=True).returncode == 0:
        call("docker", "cp", name + ":" + session_path, str(ev / "sessions"))
finally:
    subprocess.run(["docker", "rm", "-f", name], capture_output=True)

for filename in ("result.json", "output.json"):
    if (run / filename).exists():
        shutil.copy2(run / filename, ev / filename.replace(".json", ".first.json"))
score = subprocess.run(["python", str(root / "judge/benchmark/run_task.py"), "score", str(run)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
(ev / "score.stdout.txt").write_text(score.stdout, encoding="utf-8")
(ev / "score.stderr.txt").write_text(score.stderr, encoding="utf-8")
context = {}
if product == "dsh":
    session_logs = list((ev / "sessions").rglob("session.v4.jsonl.zstd"))
    if len(session_logs) == 1:
        sys.path.insert(0, r"F:\for-project-new\harness-competitor-eval\scripts")
        import cli_batch
        context = cli_batch._dsh_request_context(session_logs[0])
        context["source"] = str(session_logs[0].relative_to(run))
else:
    sessions = list((ev / "sessions").rglob("*.jsonl"))
    if len(sessions) == 1:
        for line in sessions[0].read_text(encoding="utf-8").splitlines():
            event = json.loads(line)
            if event.get("type") == "session_meta":
                context["provider"] = (event.get("payload") or {}).get("model_provider")
            if event.get("type") == "turn_context":
                context["model"] = (event.get("payload") or {}).get("model")
        context["source"] = str(sessions[0].relative_to(run))
(ev / "native-context.json").write_text(json.dumps(context, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
result = json.loads((run / "result.json").read_text(encoding="utf-8")) if (run / "result.json").exists() else {}
status = {"run_id": run.name, "product": product, "model_requested": "deepseek-flash",
          "model_observed": context.get("model"), "provider_observed": context.get("provider"),
          "execution_exit_code": launch["exit_code"], "timed_out": launch["timed_out"],
          "official_scorer_exit_code": score.returncode, "native_score": result.get("structure_score"),
          "valid_output": result.get("valid_output"), "unplaced": result.get("unplaced"),
          "adjudication": "pending_review", "comparison_admission": "exploratory_only"}
(run / "run-status.json").write_text(json.dumps(status, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
files = [{"path": p.relative_to(run).as_posix(), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
         for p in sorted(run.rglob("*")) if p.is_file() and p.name != "artifact-manifest.json"]
(ev / "artifact-manifest.json").write_text(json.dumps({"files": files}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(status, ensure_ascii=False))
