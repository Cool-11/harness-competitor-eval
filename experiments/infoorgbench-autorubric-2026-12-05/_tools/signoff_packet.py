"""签署包：把每场可核对事实汇总成一份供签署人确认的清单（不改任何状态）。

用法：python signoff_packet.py <archive_root>
产出 <archive_root>/_registry/signoff-packet-<日期>.md
"""
import sys, json
from pathlib import Path
from datetime import datetime, timezone

A = Path(sys.argv[1])
now = datetime.now(timezone.utc)
lines = [f'# 签署包（{now.strftime("%Y-%m-%d %H:%M UTC")}）', '',
         '本包只汇总可核对事实，供签署人确认后由 Agent 代录签署；不改任何分数与原始证据。', '',
         '| 题 | 臂 | run_id | 原生分 | 建议终裁 | D1 | D2 | D5 | D7 | D3/D4/D6 |',
         '|---|---|---|---|---|---|---|---|---|---|']
ledger = []
for task_root in sorted(p for p in A.iterdir() if p.is_dir() and (p / 'source.lock.json').exists()):
    for run in sorted((task_root / 'runs').iterdir()):
        adj_p = run / 'adjudication.json'
        obs_p = run / 'evidence' / 'rubric-observations.json'
        if not adj_p.exists() or not obs_p.exists():
            continue
        adj = json.loads(adj_p.read_text(encoding='utf-8'))
        obs = json.loads(obs_p.read_text(encoding='utf-8'))
        d = {k: v['status'] for k, v in obs['dimensions'].items()}
        score = adj['mechanical_checks'].get('structure_score')
        lines.append(f"| {task_root.name.replace('infoorgbench-','')} | {adj['product']} × {adj['model']} | "
                     f"`{run.name}` | {round(score, 4) if score is not None else '—'} | "
                     f"{adj['suggested_adjudication']} | {d['D1']} | {d['D2']} | {d['D5']} | {d['D7']} | NA |")
        ledger.append((task_root, run, adj, d))

lines += ['', '## 逐场依据', '']
for task_root, run, adj, d in ledger:
    lines.append(f"### {task_root.name} / `{run.name}`")
    lines.append(f"- 终裁建议：`{adj['suggested_adjudication']}`，准入：`{adj['suggested_comparison_admission']}`")
    for reason in adj['reasons']:
        lines.append(f"- 依据/原因：{reason}")
    lines.append(f"- 机械检查：prompt 哈希={adj['mechanical_checks'].get('prompt_hash_match')}，"
                 f"产物哈希={adj['mechanical_checks'].get('artifact_manifest_match')}，"
                 f"隔离预检={adj['mechanical_checks'].get('isolation_preflight')}，"
                 f"exit={adj['mechanical_checks'].get('exit_code')}，超时={adj['mechanical_checks'].get('timed_out')}")
    lines.append(f"- 证据入口：`runs/{run.name}/evidence/`（launch、stdout、sessions、artifact-manifest、"
                 f"rubric-observations）")
    lines.append('')

lines += ['## 签署边界', '',
          '- 本批每格 1 次、两臂模型不同：只能作为**产品配置下的单次观察**，不得表述为 Harness 因果差异、稳定性或排行。',
          '- D3/D4/D6 无触发、无独立证据，记 NA，不折 0。',
          '- 2 场 invalid（Codex 路由超时、Codex 用量上限）签署的是"无效判定成立"，不是"运行正确"。',
          '- 签署人未做独立盲审；签署记录须如实写为作者自审（已见分数与证据包）。']
out = A / '_registry' / f'signoff-packet-{now.strftime("%Y%m%d")}.md'
out.write_text('\n'.join(lines) + '\n', encoding='utf-8')
print(out)
