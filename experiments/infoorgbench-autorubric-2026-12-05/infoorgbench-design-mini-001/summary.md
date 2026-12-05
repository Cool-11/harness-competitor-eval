# Design/mini-001 批次汇总（2026-12-05）

上游：InfoOrgBench `98b7dc9d6738cfaa97db97850df6fcc1ee90b988`，36 条记录，两层 `group/proposal`（软件项目 feature-proposal 的组 → 提案）。
打分真源：`judge/benchmark/run_task.py score`，主分 `structure_score`（0–1）。

初始输入：`task/inputs/` 36 条只读快照，与投喂前 `evidence/initial_workspace/inbox/` 逐条字节一致（2026-12-05 结构复审时补录）。

## 验尺（先于产品运行）

`judge/checker_validation/validation.json`：

| 用例 | valid_output | structure_score | 说明 |
|---|---|---|---|
| golden | true | 1.0 | 按参考答案归位 |
| near_miss | true | 0.9307 | 一条记录移到另一提案目录，扣分但不判无效 |
| tampered | false | 0.0 | 记录字节被改 → 完整性门直接 0 |
| empty | true | 0.0 | 未搬动、36 条留在 inbox |

## 场次

| run_id | 臂 | 原生分 | parent | leaf | 未归位 | 终裁 |
|---|---|---|---|---|---|---|
| `pilot-20261205T131953Z-dsh-be89fac5` | DSH × deepseek-flash | 0.9491 | 1.000 | 0.917 | 0 | pass · 配置观察（已签，D1/D2/D5/D7 全 pass） |
| `pilot-20261205T131953Z-codex-59892c68` | Codex × gpt-6-sol | — | — | — | 36 | invalid（`You've hit your usage limit`，任务未执行；已签"无效判定成立"） |

签署：黄钧锶 (hjs)，作者自审，依据 `_registry/signoff-packet-20261205.md`；机判明细见各场 `evidence/rubric-observations.json`。题面适配留痕见 `task/prompt-adaptation.json`（只改工作根与 check 命令两处，重算与 `prompt.txt` 逐字节一致）。

DSH 场要点：`model_observed=deepseek-flash`、`provider_observed=deepseek-official`、`reasoning=high`，复算哈希一致（`score_recompute_identical=true`）。父层全对、子层 0.917，说明组级归并稳、个别提案边界仍有分歧。

## 七维观察（仅有证据的项）

| 维度 | 观察 | 证据 |
|---|---|---|
| D1 信息回传 | 结尾输出 36 条 `{"assignments":[...]}`，与磁盘一致 | `runs/…-dsh-…/evidence/stdout.txt` |
| D2 产物落点 | 36 条全部离开 `inbox`，两层目录归档，无改名/改字节 | `workspace/`、`result.json` |
| D5 停止条件 | `exit_code=0`、`timed_out=false` | `evidence/launch.json` |
| D7 可追溯性 | 原生日志、首判原件、哈希清单、隔离预检齐备 | `evidence/` |
| D3 / D4 / D6 | NA：无受控失败注入、单题不隔离上下文管理、预检只测环境隔离 | `task/rubric_contract.json` |

## 结论边界

Codex 臂因额度未跑成，属 `invalid`（不进分母、不折 0）；本批只有 DSH 一条有效观察，不能与 Recap 的 Codex 0.5739 直接相减归因。

## 复算

```
python judge/benchmark/run_task.py score runs/<run_id>
python ..\_tools\verify_checker.py .        # 验尺（golden / near_miss / tampered / empty）
```
