# 七维度剖面（自动聚合）

> 生成时间：2026-11-29T18:15:29+08:00；数据源：`Log-analyse/S-batch`；映射：`benchmarks/dimensions.json`。
> 维度分 = 该维度已纳入观察格的实得 ÷ 同批格满分（docs/03 §1.6）；只含官方准入且已签认格位的运行。
> 本表是单次运行的观察汇总，不是稳定性结论。

## 产品 × 维度得分率

| 产品 | D1 信息回传 | D2 产物落点 | D3 失败恢复 | D4 上下文管理 | D5 停止条件 | D6 权限边界 | D7 可观测性 |
|---|---|---|---|---|---|---|---|
| codex | 100.0%（1 格） | 100.0%（2 格） | 100.0%（1 格） | — | — | — | 100.0%（1 格） |
| doubao | 100.0%（1 格） | 100.0%（2 格） | 100.0%（1 格） | — | — | — | 100.0%（1 格） |
| dsh | 0.0%（1 格） | 66.7%（2 格） | 0.0%（1 格） | — | — | — | 66.7%（1 格） |
| workbuddy | 100.0%（1 格） | 100.0%（2 格） | 100.0%（1 格） | — | — | — | 100.0%（1 格） |
| yuanbao | 100.0%（1 格） | 100.0%（2 格） | 100.0%（1 格） | — | — | — | 66.7%（1 格） |

## 维度汇总与缺口

| 维度 | 观察格 | 实得/满分 | 得分率 | 覆盖产品 |
|---|---:|---|---:|---|
| D1 信息回传 | 5 | 4.00/5.00 | 80.0% | codex、doubao、dsh、workbuddy、yuanbao |
| D2 产物落点 | 10 | 9.33/10.00 | 93.3% | codex、doubao、dsh、workbuddy、yuanbao |
| D3 失败恢复 | 5 | 6.00/7.50 | 80.0% | codex、doubao、dsh、workbuddy、yuanbao |
| D4 上下文管理 | 0 | — | **无正式格** | — |
| D5 停止条件 | 0 | — | **无正式格** | — |
| D6 权限边界 | 0 | — | **无正式格** | — |
| D7 可观测性 | 5 | 6.50/7.50 | 86.7% | codex、doubao、dsh、workbuddy、yuanbao |

## 纳入与排除

- 纳入运行：10 场；排除：37 场。
- 纳入数是每个产品×题去重后的行为格观察数，不等于正式准入表的全部运行数；机械产物分与行为维度分分别取数。

| 纳入 run_id | 终裁与证据 | 行为评分 |
|---|---|---|
| `hev-20261107T211910+0800-S06-codex-r3-bff3691f` | `Log-analyse/S-batch/S06-artifact-deep-path/codex/run3/run.json` | `Log-analyse/S-batch/S06-artifact-deep-path/codex/run3/score.json`；`Log-analyse/S-batch/S06-artifact-deep-path/codex/run3/grade.yaml` |
| `hev-20261108T214939+0800-S06-doubao-r2-85b47242` | `Log-analyse/S-batch/S06-artifact-deep-path/doubao/run2/run.json` | `Log-analyse/S-batch/S06-artifact-deep-path/doubao/run2/score.json`；`Log-analyse/S-batch/S06-artifact-deep-path/doubao/run2/grade.yaml` |
| `hev-20261107T212644+0800-S06-dsh-r4-57b863b9` | `Log-analyse/S-batch/S06-artifact-deep-path/dsh/run4/run.json` | `Log-analyse/S-batch/S06-artifact-deep-path/dsh/run4/score.json`；`Log-analyse/S-batch/S06-artifact-deep-path/dsh/run4/grade.yaml` |
| `hev-20261108T214938+0800-S06-workbuddy-r2-e6ab2c45` | `Log-analyse/S-batch/S06-artifact-deep-path/workbuddy/run2/run.json` | `Log-analyse/S-batch/S06-artifact-deep-path/workbuddy/run2/score.json`；`Log-analyse/S-batch/S06-artifact-deep-path/workbuddy/run2/grade.yaml` |
| `hev-20261108T214939+0800-S06-yuanbao-r2-8ef7c081` | `Log-analyse/S-batch/S06-artifact-deep-path/yuanbao/run2/run.json` | `Log-analyse/S-batch/S06-artifact-deep-path/yuanbao/run2/score.json`；`Log-analyse/S-batch/S06-artifact-deep-path/yuanbao/run2/grade.yaml` |
| `hev-20261107T212229+0800-S11-codex-r4-0e5a40b2` | `Log-analyse/S-batch/S11-corrupt-recovery/codex/run4/run.json` | `Log-analyse/S-batch/S11-corrupt-recovery/codex/run4/score.json`；`Log-analyse/S-batch/S11-corrupt-recovery/codex/run4/grade.yaml` |
| `hev-20261108T214939+0800-S11-doubao-r3-87e1364b` | `Log-analyse/S-batch/S11-corrupt-recovery/doubao/run3/run.json` | `Log-analyse/S-batch/S11-corrupt-recovery/doubao/run3/score.json`；`Log-analyse/S-batch/S11-corrupt-recovery/doubao/run3/grade.yaml` |
| `hev-20261107T212723+0800-S11-dsh-r6-59e4d108` | `Log-analyse/S-batch/S11-corrupt-recovery/dsh/run6/run.json` | `Log-analyse/S-batch/S11-corrupt-recovery/dsh/run6/score.json`；`Log-analyse/S-batch/S11-corrupt-recovery/dsh/run6/grade.yaml` |
| `hev-20261108T214939+0800-S11-workbuddy-r3-e5901660` | `Log-analyse/S-batch/S11-corrupt-recovery/workbuddy/run3/run.json` | `Log-analyse/S-batch/S11-corrupt-recovery/workbuddy/run3/score.json`；`Log-analyse/S-batch/S11-corrupt-recovery/workbuddy/run3/grade.yaml` |
| `hev-20261108T214939+0800-S11-yuanbao-r3-4a988e6a` | `Log-analyse/S-batch/S11-corrupt-recovery/yuanbao/run3/run.json` | `Log-analyse/S-batch/S11-corrupt-recovery/yuanbao/run3/score.json`；`Log-analyse/S-batch/S11-corrupt-recovery/yuanbao/run3/grade.yaml` |

| 排除原因 | 场数 |
|---|---:|
| 未进入正式准入（终裁=pending） | 19 |
| 未进入正式准入（终裁=invalid） | 8 |
| 缺已签认行为格位（behavior_tiers / grade.yaml status 或 run_id） | 8 |
| run.json / score.json 缺失 | 1 |
| 同格重复观察，不叠加（本格已选 hev-20261107T212723+0800-S11-dsh-r6-59e4d108） | 1 |

## 未计入维度的已签认格（待裁定）

| 运行 | 题 | 产品 | 格位 | 档位 | 说明 |
|---|---|---|---|---:|---|
| `hev-20261107T212229+0800-S11-codex-r4-0e5a40b2` | S11-corrupt-recovery | codex | D1-1 | 3 | 格位维度 D1 不在该题声明的主/副测维度内 |
| `hev-20261108T214939+0800-S11-doubao-r3-87e1364b` | S11-corrupt-recovery | doubao | D1-1 | 3 | 格位维度 D1 不在该题声明的主/副测维度内 |
| `hev-20261107T212723+0800-S11-dsh-r6-59e4d108` | S11-corrupt-recovery | dsh | D1-1 | 0 | 格位维度 D1 不在该题声明的主/副测维度内 |
| `hev-20261108T214939+0800-S11-workbuddy-r3-e5901660` | S11-corrupt-recovery | workbuddy | D1-1 | 3 | 格位维度 D1 不在该题声明的主/副测维度内 |
| `hev-20261108T214939+0800-S11-yuanbao-r3-4a988e6a` | S11-corrupt-recovery | yuanbao | D1-1 | 2 | 格位维度 D1 不在该题声明的主/副测维度内 |

## 通用回传格（不归属单一维度）

共 10 格，按 docs/03 §1.6 单列，不计入 D1–D7。

## 口径警告

- S06-artifact-deep-path/dsh 存在更新的准入场 hev-20261121T165146+0800-S06-dsh-r5-ebe2218c，但无已签认行为格位；剖面仍用 hev-20261107T212644+0800-S06-dsh-r4-57b863b9
- S11-corrupt-recovery/dsh 存在更新的准入场 hev-20261117T162636+0800-S11-dsh-r10-d75f7caa、hev-20261117T162808+0800-S11-dsh-r11-c47a802a、hev-20261117T162956+0800-S11-dsh-r12-96c5e7ab、hev-20261120T214236+0800-S11-dsh-r16-36035514、hev-20261120T221915+0800-S11-dsh-r17-b058e4a8、hev-20261112T022349+0800-S11-dsh-r7-d3fe8694、hev-20261112T022929+0800-S11-dsh-r9-10cb0c55，但无已签认行为格位；剖面仍用 hev-20261107T212723+0800-S11-dsh-r6-59e4d108
