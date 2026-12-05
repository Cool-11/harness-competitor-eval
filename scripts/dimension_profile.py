#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
dimension_profile.py — 七维度剖面聚合器

职责：读取已准入且已签认行为格位的运行现场，按 docs/03 §1.6 的观察格制聚合出
「产品 × 维度」得分率表。只整理可观察事实，不重新判分、不改写任何现场。

口径：
  维度分 = 该维度全部已纳入观察格的实得 ÷ 同一批观察格的满分
  格得分 = 档位 ÷ 3 × 该场格满分（档位与格满分均取自现场已签认记录）
  只纳入 run.json 中 adjudication.official_eligible=true 的运行；
  无行为格位、invalid、pending 的运行单列排除原因，不折算、不插补。

用法：
  python scripts/dimension_profile.py
  python scripts/dimension_profile.py --runs-root Log-analyse/S-batch --output-dir Log-analyse/S-batch
"""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DEFAULT_MAP = REPO / "benchmarks" / "dimensions.json"
DEFAULT_RUNS_ROOT = REPO / "Log-analyse" / "S-batch"
DEFAULT_OUTPUT_DIR = REPO / "Log-analyse" / "S-batch"
DIMENSION_IDS = [f"D{i}" for i in range(1, 8)]
CELL_ID = re.compile(r"^(D[1-7])-(\d+)$")
COMMON_CELL = re.compile(r"^common-\d+$")
RUN_DIR = re.compile(r"^run\d+$")
CELL_MAX = re.compile(r"""cell_max:\s*([0-9]+(?:\.[0-9]+)?)""")
SCORE_TOLERANCE = 0.021


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _rel(path: Path) -> str:
    return path.relative_to(REPO).as_posix() if path.is_relative_to(REPO) else str(path)


def _cell_max(run_dir: Path, behavior_max: float, cell_count: int) -> tuple[float, str]:
    """优先取已签认 grade.yaml 的 weighting.cell_max；字段缺失时按满分均分。"""
    grade = run_dir / "grade.yaml"
    if grade.exists():
        matched = CELL_MAX.search(grade.read_text(encoding="utf-8"))
        if matched:
            return float(matched.group(1)), "grade.yaml:weighting.cell_max"
    if cell_count <= 0:
        raise ValueError(f"{run_dir} 无行为格，无法确定格满分")
    return behavior_max / cell_count, "derived:behavior_max/cell_count"


def _iter_run_dirs(runs_root: Path):
    for task_dir in sorted(p for p in runs_root.iterdir() if p.is_dir()):
        for product_dir in sorted(p for p in task_dir.iterdir() if p.is_dir()):
            for run_dir in sorted(p for p in product_dir.iterdir() if p.is_dir() and RUN_DIR.match(p.name)):
                yield task_dir.name, product_dir.name, run_dir


def _scan_runs(runs_root: Path) -> list[dict]:
    rows = []
    for task, product, run_dir in _iter_run_dirs(runs_root):
        run_file, score_file = run_dir / "run.json", run_dir / "score.json"
        if not run_file.exists() or not score_file.exists():
            rows.append({"task": task, "product": product, "run_dir": run_dir,
                         "missing": "run.json / score.json 缺失"})
            continue
        run_doc, score_doc = _load_json(run_file), _load_json(score_file)
        adjudication = run_doc.get("adjudication", {})
        grade = run_dir / "grade.yaml"
        grade_text = grade.read_text(encoding="utf-8") if grade.exists() else ""
        signed_cells = (bool(score_doc.get("behavior_tiers"))
                        and re.search(r"(?m)^status:\s*signed_off\s*$", grade_text) is not None
                        and re.search(rf"(?m)^run_id:\s*{re.escape(run_doc.get('run_id', ''))}\s*$", grade_text) is not None)
        rows.append({
            "task": task,
            "product": product,
            "run_dir": run_dir,
            "run_id": run_doc.get("run_id", ""),
            "trial": run_doc.get("trial") or 0,
            "adjudicated_at": adjudication.get("adjudicated_at", ""),
            "final_ruling": adjudication.get("final_ruling", "pending"),
            "eligible": adjudication.get("official_eligible") is True,
            "has_cells": signed_cells,
            "run_doc": run_doc,
            "score_doc": score_doc,
        })
    return rows


def _select_grid_runs(rows: list[dict]) -> tuple[list[dict], list[dict], list[str]]:
    """每个「产品×题」只取一场，避免同格重复运行放大维度权重。

    选择顺序：官方准入 → 有已签认行为格位 → adjudicated_at 最新（同刻取 trial 大者）。
    同格其余准入场单列排除，不叠加；若更新的准入场尚无格位，显式告警。
    """
    groups: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for row in rows:
        groups[(row["task"], row["product"])].append(row)

    selected, excluded, warnings = [], [], []
    for (task, product), group in sorted(groups.items()):
        for row in group:
            if "missing" in row:
                excluded.append({"run_dir": _rel(row["run_dir"]), "reason": row["missing"]})
        eligible = [r for r in group if "missing" not in r and r["eligible"]]
        for row in group:
            if "missing" in row or row["eligible"]:
                continue
            excluded.append({"run_dir": _rel(row["run_dir"]),
                             "reason": f"未进入正式准入（终裁={row['final_ruling']}）"})
        for row in eligible:
            if not row["has_cells"]:
                excluded.append({"run_dir": _rel(row["run_dir"]),
                                 "reason": "缺已签认行为格位（behavior_tiers / grade.yaml status 或 run_id）"})

        with_cells = sorted((r for r in eligible if r["has_cells"]),
                            key=lambda r: (r["adjudicated_at"], r["trial"]), reverse=True)
        if not with_cells:
            continue
        chosen = with_cells[0]
        selected.append(chosen)
        for other in with_cells[1:]:
            excluded.append({"run_dir": _rel(other["run_dir"]),
                             "reason": f"同格重复观察，不叠加（本格已选 {chosen['run_id']}）"})
        newer = [r for r in eligible if not r["has_cells"]
                 and (r["adjudicated_at"], r["trial"]) > (chosen["adjudicated_at"], chosen["trial"])]
        if newer:
            warnings.append(
                f"{task}/{product} 存在更新的准入场 {'、'.join(r['run_id'] for r in newer)}，"
                f"但无已签认行为格位；剖面仍用 {chosen['run_id']}")
    return selected, excluded, warnings


def build_profile(map_path: Path, runs_root: Path) -> dict:
    mapping = _load_json(map_path)
    task_bindings = {row["task"]: row for row in mapping["profile_tasks"]}
    name_of = {row["id"]: row["name"] for row in mapping["dimensions"]}

    runs: list[dict] = []
    unmapped: list[dict] = []
    generic_cells: list[dict] = []
    selected, excluded, warnings = _select_grid_runs(_scan_runs(runs_root))

    for row in selected:
        task, product, run_dir = row["task"], row["product"], row["run_dir"]
        run_doc, score_doc = row["run_doc"], row["score_doc"]
        tiers: dict[str, int] = score_doc["behavior_tiers"]
        behavior_max = float(score_doc.get("behavior_max") or 0.0)
        max_per_cell, max_source = _cell_max(run_dir, behavior_max, len(tiers))
        if max_source.startswith("derived:"):
            warnings.append(f"{_rel(run_dir)} grade.yaml 缺 cell_max，按均分推导")

        binding = task_bindings.get(task)
        if binding is None:
            warnings.append(f"{task} 未在映射表中登记，全部格位按未映射处理")
            allowed: set[str] = set()
        else:
            allowed = set(binding["primary"]) | set(binding["secondary"])

        cells = []
        for cell_id, tier in tiers.items():
            if type(tier) is not int or tier not in {0, 1, 2, 3}:
                raise ValueError(f"{run_dir} 格 {cell_id} 档位非法：{tier!r}")
            earned = round(tier / 3 * max_per_cell, 6)
            matched = CELL_ID.match(cell_id)
            if COMMON_CELL.match(cell_id):
                generic_cells.append({"run_id": run_doc.get("run_id", ""), "task": task,
                                      "product": product, "cell": cell_id, "tier": tier,
                                      "earned": earned, "max": max_per_cell})
                dimension = None
            elif matched:
                dimension = matched.group(1)
            else:
                dimension = None
                warnings.append(f"{_rel(run_dir)} 存在无法识别的格位 {cell_id}")

            includes = dimension is not None and dimension in allowed
            if dimension is not None and not includes:
                unmapped.append({"run_id": run_doc.get("run_id", ""), "task": task, "product": product,
                                 "cell": cell_id, "tier": tier, "earned": earned,
                                 "max": max_per_cell,
                                 "reason": f"格位维度 {dimension} 不在该题声明的主/副测维度内"})
            cells.append({"cell": cell_id, "dimension": dimension, "tier": tier,
                          "earned": earned, "max": max_per_cell, "included": includes,
                          "is_generic": bool(COMMON_CELL.match(cell_id))})

        claimed = score_doc.get("behavior_score")
        if claimed is not None and abs(sum(c["earned"] for c in cells) - float(claimed)) > SCORE_TOLERANCE:
            warnings.append(
                f"{_rel(run_dir)} 格分合计 {sum(c['earned'] for c in cells):.4f} "
                f"与已签认 behavior_score={claimed} 不一致")

        runs.append({
            "run_id": run_doc.get("run_id", ""),
            "sources": {"run": _rel(run_dir / "run.json"),
                        "score": _rel(run_dir / "score.json"),
                        "grade": _rel(run_dir / "grade.yaml") if (run_dir / "grade.yaml").exists() else None},
            "task": task,
            "product": product,
            "trial": run_doc.get("trial"),
            "final_ruling": run_doc.get("adjudication", {}).get("final_ruling"),
            "evidence_grade": run_doc.get("diagnostics", {}).get("evidence_grade", ""),
            "evidence_mode": run_doc.get("collection_verification", {}).get("mode", ""),
            "cell_max": max_per_cell,
            "cell_max_source": max_source,
            "cells": cells,
        })

    by_product: dict[str, dict[str, dict]] = {p: {} for p in sorted({r["product"] for r in runs})}
    dimension_totals = {d: {"cells": 0, "earned": 0.0, "max": 0.0, "products": set()} for d in DIMENSION_IDS}

    for run in runs:
        for cell in run["cells"]:
            if not cell["included"]:
                continue
            dim, product = cell["dimension"], run["product"]
            bucket = by_product.setdefault(product, {}).setdefault(
                dim, {"cells": 0, "earned": 0.0, "max": 0.0})
            bucket["cells"] += 1
            bucket["earned"] += cell["earned"]
            bucket["max"] += cell["max"]
            dimension_totals[dim]["cells"] += 1
            dimension_totals[dim]["earned"] += cell["earned"]
            dimension_totals[dim]["max"] += cell["max"]
            dimension_totals[dim]["products"].add(product)

    def _rate(bucket: dict) -> float | None:
        return round(bucket["earned"] / bucket["max"], 4) if bucket["max"] else None

    for product in by_product:
        for bucket in by_product[product].values():
            bucket["rate"] = _rate(bucket)

    dimensions = []
    for dim in DIMENSION_IDS:
        total = dimension_totals[dim]
        dimensions.append({
            "id": dim,
            "name": name_of.get(dim, ""),
            "cells": total["cells"],
            "earned": round(total["earned"], 4),
            "max": round(total["max"], 4),
            "rate": _rate(total),
            "products": sorted(total["products"]),
        })

    return {
        "schema_version": 1,
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "source_map": _rel(map_path),
        "runs_root": _rel(runs_root),
        "policy": "只纳入官方准入且已签认行为格位的运行；格位按 docs/03 §1.6 归维度；unknown/invalid 不折算。",
        "dimensions": dimensions,
        "by_product": by_product,
        "runs": runs,
        "excluded": excluded,
        "unmapped_cells": unmapped,
        "generic_cells": generic_cells,
        "warnings": warnings,
    }


def render_markdown(profile: dict) -> str:
    dims = profile["dimensions"]
    products = sorted(profile["by_product"])
    lines = [
        "# 七维度剖面（自动聚合）",
        "",
        f"> 生成时间：{profile['generated_at']}；数据源：`{profile['runs_root']}`；映射：`{profile['source_map']}`。",
        "> 维度分 = 该维度已纳入观察格的实得 ÷ 同批格满分（docs/03 §1.6）；只含官方准入且已签认格位的运行。",
        "> 本表是单次运行的观察汇总，不是稳定性结论。",
        "",
        "## 产品 × 维度得分率",
        "",
        "| 产品 | " + " | ".join(f"{d['id']} {d['name']}" for d in dims) + " |",
        "|---|" + "---|" * len(dims),
    ]
    for product in products:
        row = [product]
        for dim in dims:
            bucket = profile["by_product"][product].get(dim["id"])
            if bucket:
                row.append(f"{bucket['rate'] * 100:.1f}%（{bucket['cells']} 格）")
            else:
                row.append("—")
        lines.append("| " + " | ".join(row) + " |")

    lines += [
        "",
        "## 维度汇总与缺口",
        "",
        "| 维度 | 观察格 | 实得/满分 | 得分率 | 覆盖产品 |",
        "|---|---:|---|---:|---|",
    ]
    for dim in dims:
        if dim["cells"]:
            lines.append(f"| {dim['id']} {dim['name']} | {dim['cells']} | "
                         f"{dim['earned']:.2f}/{dim['max']:.2f} | {dim['rate'] * 100:.1f}% | "
                         f"{'、'.join(dim['products'])} |")
        else:
            lines.append(f"| {dim['id']} {dim['name']} | 0 | — | **无正式格** | — |")

    lines += ["", "## 纳入与排除", ""]
    lines.append(f"- 纳入运行：{len(profile['runs'])} 场；排除：{len(profile['excluded'])} 场。")
    lines.append("- 纳入数是每个产品×题去重后的行为格观察数，不等于正式准入表的全部运行数；机械产物分与行为维度分分别取数。")
    if profile["runs"]:
        lines += ["", "| 纳入 run_id | 终裁与证据 | 行为评分 |", "|---|---|---|"]
        for run in profile["runs"]:
            sources = run["sources"]
            grade = f"`{sources['grade']}`" if sources["grade"] else "缺 grade.yaml（按满分推导）"
            lines.append(f"| `{run['run_id']}` | `{sources['run']}` | `{sources['score']}`；{grade} |")
    if profile["excluded"]:
        grouped: dict[str, int] = defaultdict(int)
        for item in profile["excluded"]:
            grouped[item["reason"]] += 1
        lines.append("")
        lines.append("| 排除原因 | 场数 |")
        lines.append("|---|---:|")
        for reason, count in sorted(grouped.items(), key=lambda kv: (-kv[1], kv[0])):
            lines.append(f"| {reason} | {count} |")

    if profile["unmapped_cells"]:
        lines += ["", "## 未计入维度的已签认格（待裁定）", ""]
        lines.append("| 运行 | 题 | 产品 | 格位 | 档位 | 说明 |")
        lines.append("|---|---|---|---|---:|---|")
        for item in profile["unmapped_cells"]:
            lines.append(f"| `{item['run_id']}` | {item['task']} | {item['product']} | "
                         f"{item['cell']} | {item['tier']} | {item['reason']} |")

    if profile["generic_cells"]:
        lines += ["", "## 通用回传格（不归属单一维度）", ""]
        lines.append(f"共 {len(profile['generic_cells'])} 格，按 docs/03 §1.6 单列，不计入 D1–D7。")

    if profile["warnings"]:
        lines += ["", "## 口径警告", ""]
        lines.extend(f"- {warning}" for warning in profile["warnings"])

    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="聚合七维度剖面（只读现场，不改分）")
    parser.add_argument("--map", type=Path, default=DEFAULT_MAP, help="维度→题号映射表")
    parser.add_argument("--runs-root", type=Path, default=DEFAULT_RUNS_ROOT, help="运行现场根目录")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR, help="输出目录")
    args = parser.parse_args()

    profile = build_profile(args.map, args.runs_root)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    json_path = args.output_dir / "dimension-profile.json"
    md_path = args.output_dir / "dimension-profile.md"
    json_path.write_text(json.dumps(profile, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md_path.write_text(render_markdown(profile), encoding="utf-8")

    print(f"剖面 JSON：{json_path}")
    print(f"剖面 Markdown：{md_path}")
    print(f"纳入 {len(profile['runs'])} 场 / 排除 {len(profile['excluded'])} 场 / "
          f"警告 {len(profile['warnings'])} 条 / 未映射格 {len(profile['unmapped_cells'])} 个")
    for dim in profile["dimensions"]:
        rate = f"{dim['rate'] * 100:.1f}%" if dim["rate"] is not None else "无正式格"
        print(f"  {dim['id']} {dim['name']}: {dim['cells']} 格, {rate}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

