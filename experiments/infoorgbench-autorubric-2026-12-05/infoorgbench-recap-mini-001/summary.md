# Recap/mini-001 批次汇总（2026-12-05）

上游：InfoOrgBench `98b7dc9d6738cfaa97db97850df6fcc1ee90b988`，51 条记录，两层 `meeting/section`。
打分真源：`judge/benchmark/run_task.py score`，主分 `structure_score`（0–1）。

## 场次

| run_id | 臂 | 原生分 | parent | leaf | 未归位 | 终裁 |
|---|---|---|---|---|---|---|
| `pilot-20261205T125546Z-dsh-976696a1` | DSH × deepseek-flash | 0.4395 | 0.429 | 0.385 | 0 | pass · 配置观察（已签，D1/D2/D5/D7 全 pass） |
| `pilot-20261205T131230Z-codex-4620871a` | Codex × gpt-6-sol | 0.5739 | 0.668 | 0.430 | 0 | pass · 配置观察（已签，D1/D2/D5/D7 全 pass） |
| `pilot-20261205T125546Z-codex-ae69d9de` | Codex × gpt-6-sol | — | — | — | 51 | invalid（路由超时，任务未执行；已签"无效判定成立"） |

签署：黄钧锶 (hjs)，作者自审，依据 `_registry/signoff-packet-20261205.md`；机判明细见各场 `evidence/rubric-observations.json`。

## 七维观察（仅有证据的项）

| 维度 | 观察 | 证据 |
|---|---|---|
| D1 信息回传 | 两场有效运行都在结尾给出 `{"assignments":[...]}`，可与磁盘布局逐条对齐 | `runs/*/evidence/stdout.txt` 末条 agent 消息 |
| D2 产物落点 | 51 条全部离开 `inbox`，按两层目录归档；未出现改名/改字节（`valid_output=true`） | `runs/*/workspace/`、`result.json`、`output.json` |
| D5 停止条件 | 两场 `exit_code=0`、未超时；无中途放弃证据 | `evidence/launch.json` |
| D7 可追溯性 | 原始会话、stdout/stderr、产物哈希清单齐备；Codex 另存 `sessions/*.jsonl`，DSH 存 `session.v4.jsonl.zstd` | `evidence/artifact-manifest.json`、`evidence/sessions/` |
| D3 / D4 / D6 | NA：无受控失败注入、单题不隔离上下文管理、容器预检只测环境隔离 | `task/rubric_contract.json` |

## 结论边界

每臂 1 次、模型不同，只记**产品配置下的单次观察**；不构成 Harness 因果差异、稳定性或排行。D2 的 0.4395 与 0.5739 差值是两套"模型 + Harness"组合的观察差，不能拆给任一组件。

## 复算

```
python judge/benchmark/run_task.py score runs/<run_id>
```
复算会重写 `result.json`/`output.json`，首判原件保留在 `evidence/result.first.json`、`evidence/output.first.json`。
