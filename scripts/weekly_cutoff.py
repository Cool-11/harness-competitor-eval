"""复算 2026-12-25 截止账表。需完整 Git 历史，不写入运行目录。"""
from contextlib import redirect_stdout
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import coverage_report
import dimension_profile
import issue17_audit
import sbatch

ROOT = sbatch.REPO
TABLE = ROOT / "docs/reports/54-五款复算账表-2026-12-25.md"
BEFORE = "16e6a365b4addc0a4a10a6282722a6ed1ac8dd9e"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def replay(checker, artifacts):
    proc = subprocess.run([sys.executable, "-X", "utf8", str(checker), str(artifacts)],
                          capture_output=True, encoding="utf-8")
    match = re.search(r"产物分合计：([\d.]+)/7\b", proc.stdout)
    # 两题 checker 对非满分返回 1。
    if not artifacts.is_dir() or not match or proc.returncode not in (0, 1):
        raise ValueError(f"checker replay failed: {artifacts} {proc.stderr}")
    return float(match[1])


def render(tmp):
    with redirect_stdout(sys.stderr):
        if sbatch.formal_report(tmp):
            raise ValueError("formal report failed")
    formal = read(tmp / "formal-results.json")
    coverage = coverage_report.build(sbatch.SBATCH)
    counts = issue17_audit.audit_coverage(formal, coverage)
    frozen = read(sbatch.SBATCH / "formal-results.json")
    if formal["included"] != frozen["included"] or formal["causal_pairs"] != frozen["causal_pairs"]:
        raise ValueError("formal snapshot drift")
    profile = dimension_profile.build_profile(dimension_profile.DEFAULT_MAP, sbatch.SBATCH)
    selected = {r["run_id"]: r for r in profile["runs"]}
    if not selected.keys() <= {r["run_id"] for r in formal["included"]}:
        raise ValueError("profile includes non-admitted run")
    lines = [
        "# 五款复算账表（2026-12-25）", "",
        "由 `scripts/weekly_cutoff.py` 生成。仅核对本截止版，[解读与边界](54-五款主报告-2026-12-25.md)。", "",
        f"S06/S11 现场 {counts['observed_run_records']} 条，正式 {counts['formal_run_records']} 条，"
        f"{counts['formal_cells']} 个题×产品格，受控对照 {counts['causal_pairs']} 组。"
        f"剖面选取 {len(selected)} 场。", "",
        "## 正式准入明细", "",
        "运行链接指向原现场。旧版为 16e6a36，修订版为本截止版。仅对剖面所选场次做双版复算，"
        "均为产物原分（满分 7）。总分仅抄录原 score.json，空白用 — 表示。", "",
        "| run_id | 轨 | 证据模式 | 终裁 | 原分 | 旧版 | 修订版 | 原总分 /10 | 剖面 |",
        "|---|---|---|---|---:|---:|---:|---:|---|",
    ]
    for row in formal["included"]:
        rid = row["run_id"]
        run = sbatch.SBATCH / row["task"] / row["product"] / f"run{row['trial']}"
        score = read(run / "score.json")
        if read(run / "run.json")["run_id"] != rid or score["final_ruling"] != row["final_ruling"]:
            raise ValueError(f"run mismatch: {rid}")
        old = new = "—"
        reason = "同格旧场" if score.get("behavior_tiers") else "缺 behavior_tiers"
        if rid in selected:
            if selected[rid]["sources"]["score"] != (run / "score.json").relative_to(ROOT).as_posix():
                raise ValueError(f"profile identity mismatch: {rid}")
            checker = sbatch.CASES / row["task"] / "checker.py"
            historical = tmp / "checker.py"
            historical.write_bytes(subprocess.check_output(
                ["git", "show", f"{BEFORE}:{checker.relative_to(ROOT).as_posix()}"], cwd=ROOT))
            old = replay(historical, run / "artifacts")
            new = replay(checker, run / "artifacts")
            if old != score["raw_got"]:
                raise ValueError(f"historical replay mismatch: {rid}")
            reason = "计入"
        lines.append(f"| [{rid}](../../{run.relative_to(ROOT).as_posix()}/) | {row['comparison_track']} "
                     f"| {row['evidence_mode']} | {row['final_ruling']} | {score['raw_got']} "
                     f"| {old} | {new} | {score.get('single_task_total', '—')} | {reason} |")

    dims = profile["dimensions"]
    lines += ["", "## 七维正式得分率", "",
              "| 产品 | " + " | ".join(d["id"] + " " + d["name"] for d in dims) + " |",
              "|---|" + "---:|" * len(dims)]
    for product, data in profile["by_product"].items():
        cells = [f"{data[d['id']]['rate']:.1%}" if d["id"] in data else "—" for d in dims]
        lines.append(f"| {product} | " + " | ".join(cells) + " |")
    lines.append("| 观察格数 | " + " | ".join(str(d["cells"]) for d in dims) + " |")
    study = ROOT / issue17_audit.MATCHED_STUDY
    pair = issue17_audit.audit_matched_pair(ROOT)
    lines += ["", "## Recap 探索分账", "",
              "| run_id | 原生结构分 | 外层秒 | D1 至 D7 | 终裁 |", "|---|---:|---:|---|---|"]
    for arm in read(study / "review.json")["runs"]:
        rid = arm["run_id"]
        run = study / "runs" / rid
        seconds = read(run / "evidence/launch.json")["elapsed_seconds"]
        statuses = " / ".join(arm["dimension_status"][d["id"]] for d in dims)
        lines.append(f"| [{rid}](../../{run.relative_to(ROOT).as_posix()}/) "
                     f"| {pair['scores'][arm['product']]:.6f} | {seconds} | {statuses} | {arm['adjudication']} |")
    lines += ["", f"DSH − Codex 为 {pair['delta_dsh_minus_codex']:+.6f}，仅限这两个配置。"]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        content = render(Path(directory))
    if sys.argv[1:] == ["--print"]:
        print(content, end="")
    elif sys.argv[1:] or TABLE.read_text(encoding="utf-8") != content:
        sys.exit("截止账表不一致。使用 --print 查看复算结果，保留原截止版。")
    else:
        print("截止账表与运行、双版判卷、七维聚合和探索复算一致。")
