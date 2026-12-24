# 跑测题目存档 · Auto-Rubric 架构（v1）

> **归档说明（2026-12-05）**：本目录原建于 `F:\tmp_run\跑测题目存档`，2026-12-05 整体复制入仓，原件保留在原处。文件内容未改，仅追加本说明；文内 `F:\tmp_run` 绝对路径是当时的现场记录，不随复制改写。本批 5 场由作者自审签署，**不是独立复核**，也不属于正式准入口径。

> **补录（2026-12-07）**：`Design/mini-001` 的 Codex 场因旧场额度失败而使用新 `run_id` 补跑，证据和用户以 `hjs` 签署的[确认表](_registry/确认表-2026-12-07-Design-Codex补跑.md)单独入库。原 5 场和 12 月 5 日批次账不回写；[增补报告](_registry/addendum-2026-12-07-design-codex-retry.md)列出第 6 场。此补录仍是不同模型配置观察，不进入 S 批正式准入或 Harness 因果分母。

> **同模型探索（2026-12-07）**：`Recap/mini-001` 的 [Codex/DSH × `deepseek-flash` 配对](../infoorg-match-20261207/review.json) 各运行一次，先预注册、后投喂，保留冻结来源包、原生会话、完整产物和隔离副本复算。调用协议与内部权限不同，终裁仍待复核，**不计入**原批次或 Harness 因果分母；参见 [Issue #17 复核报告](../../docs/reports/52-Issue17整改复核与归因边界-2026-12-07.md)。

本目录存放"题包 + 判卷器 + 运行现场 + 终裁"四类材料，目标是让每一个分数都能沿证据链回放到：**上游来源 → 投喂正文 → 初始输入 → 唯一运行身份 → 原始日志/产物 → 官方评分器输出 → 终裁状态**。

## 1. 目录分层

```
跑测题目存档/
├─ README.md                     本文件：架构与判卷口径
├─ _registry/                    批次层：预注册、臂、停止线、缺失分母口径
│   └─ batch-<日期>-<名称>.json
├─ _tools/                       裁判侧工具（不进入被测容器）
│   ├─ pilot_runner.py           单场运行器：prepare → 投喂 → 收件 → 官方评分
│   ├─ verify_checker.py         验尺器：golden / near_miss / tampered / empty
│   ├─ finalize_dsh.py           DSH 场次收口：复算官方分、抽原生请求上下文、刷新哈希清单
│   ├─ adjudicate.py             机械终裁建议：票据、哈希、隔离、官方分 → 建议状态
│   ├─ verify_rubric.py          D1/D2/D5/D7 机判断言 → evidence/rubric-observations.json
│   ├─ signoff_packet.py         生成供签署人确认的逐场事实清单
│   ├─ signoff.py                签署落记录（未加 --confirm 只预览）
│   ├─ adapt_prompt.py           题面适配留痕：上游 TASK.md → prompt.txt 的可复算 diff
│   ├─ close_batch.py            批次收口：落 run-status、重建哈希清单、生成批次账
│   ├─ reconcile_architecture.py 结构对齐（一次性维护脚本，保留可复跑）
│   ├─ image/Codex.Dockerfile    Codex 容器镜像配方（运行环境溯源）
│   └─ history/                  上一轮一次性脚本原件（只留档，不再执行）
└─ <benchmark>-<family>-<id>/    每题一个自包含题包
    ├─ source.lock.json          来源锁：commit、judge 文件哈希、prompt 哈希、许可
    ├─ task/                     题包层
    │   ├─ prompt.txt            唯一投喂正文（哈希前置于 prepare.json）
    │   ├─ prompt-adaptation.json 适配留痕：上游哈希、两条替换规则、unified diff、结果哈希
    │   ├─ inputs/               初始输入只读快照
    │   ├─ 任务要求.md            裁判侧执行合同（绝不投喂）
    │   └─ rubric_contract.json  机读合同：原生分、完整性门、七维观察与 NA 条件
    ├─ judge/                    判卷层（只放冻结评分器与验尺现场，不放工具）
    │   ├─ benchmark/            冻结的上游评分器原样副本
    │   ├─ LICENSE / NOTICE.md   来源与授权
    │   └─ checker_validation/   四例验尺现场 + validation.json
    └─ runs/<run_id>/            运行层（每个 run_id 唯一，禁止覆盖）
        ├─ prepare.json          投喂前字段：身份、模型、prompt 哈希、题包版本
        ├─ run-status.json       终裁：adjudication / comparison_admission / 原因
        ├─ workspace/            最终磁盘状态（答案真源）
        ├─ result.json output.json  官方评分器输出
        └─ evidence/             launch、isolation、stdout/stderr、原生会话、首判原件、哈希清单
```

## 2. Auto-Rubric 的七条硬规则

1. **单一评分真源**：`judge/benchmark/` 是冻结的上游评分器，`structure_score` 等原生指标只由它产出；本方脚本只做汇总与派生，不改分、不重算成第二套分数。
2. **先验尺、后跑产品**：每题必须跑完 `checker_validation` 四例——`golden`（应为满分）、`near_miss`（应为部分分）、`tampered`（字节被改必须 0 且 `valid_output=false`）、`empty`（未搬动必须 0）。缺一例的题不得进入产品运行分母。
3. **完整性门先于分数**：记录数量或字节不符时，原生分直接为 0 并标 `valid_output=false`；这类场不参与"部分分高低"比较。
4. **身份不可复用**：`prepare` 先于投喂，`run_id` 全局唯一；重跑必须新建槽位，禁止补造运行前字段或把旧场改写为有效场。
5. **五态分离**：`pass` / `fail` / `invalid`（发射但无效，保留现场）/ `unknown`（证据不足）/ `missing`（未发射）。`missing` 与 `invalid` 都不进分母、不折 0。
6. **维度与分数分账**：D1–D7 只记录题面真实触发且能由外部证据核对的观察项；未测一律 `NA`，禁止按原生分推算，禁止把"题面写了不要做"当作 D6 得分。
7. **机械终裁 + 人工签署**：哈希一致性、投喂票据、官方分数、隔离预检、D1/D2/D5/D7 断言由脚本机判并生成终裁建议；语义争议、评分器版本变化、证据不足进入人工队列。准入状态只有人工签署后才写入（`human_signoff=signed`），正式准入口径仍遵循仓库 `docs/22`。

## 3. 单题 rubric 项的结构

`rubric_contract.json` 每条维度固定五个字段，其中 `judge` 已落地为可执行断言：

| 字段 | 含义 | 现状 |
|---|---|---|
| `id` | 维度/项编号（D1–D7 或子项） | 已有 |
| `trigger` | 原题里触发该观察的原文句 | 部分（间接） |
| `evidence` | 可外部核对的证据文件与字段路径 | 已有 `source` |
| `judge` | 机判入口：`verify_rubric:D1/D2/D5/D7`；无触发写 `NA_no_trigger` | **已落地** |
| `na_when` | 何情况记 NA 而非 0 | 已有 `reason` |

机判产物是每场的 `evidence/rubric-observations.json`（D1/D2/D5/D7 逐条断言，D3/D4/D6 显式 NA），重算入口 `python _tools/verify_rubric.py <存档根> --strict`；有效场只要出现 D1/D2/D7 断言失败即非 0 退出。该文件与 `adjudication.json` 不进哈希清单，避免每次重算制造哈希漂移。

## 4. 证据形态

- **CLI 场次**（Codex / DSH）：证据 = 原生日志（Codex `sessions/*.jsonl`、DSH `session.v4.jsonl.zstd`）+ `stdout/stderr` + 最终 `workspace/` + `artifact-manifest.json` 哈希清单 + `isolation.json` 预检 + `rubric-observations.json` 机判结果。**不要求截图**。
- **桌面场次**：另需发送前/完成截图与产物可达性证据，本目录当前不涉及。
- 所有原件只增不改；派生文件（summary、批次账）必须能指回上述来源路径。

## 5. 本批（2026-12-05）状态

| 题 | 记录数 | 验尺 | DSH × DeepSeek V4.1 Flash | Codex × gpt-6-sol |
|---|---|---|---|---|
| Recap/mini-001 | 51 | golden 1.0 / near_miss 0.9501 / tampered 0.0 / empty 0.0 | 1 场 **0.4395**，已签 pass / 配置观察 | run1 invalid（路由超时，已签无效认定）；run2 **0.5739**，已签 pass / 配置观察 |
| Design/mini-001 | 36 | golden 1.0 / near_miss 0.9307 / tampered 0.0 / empty 0.0 | 1 场 **0.9491**，已签 pass / 配置观察 | invalid（`usage limit`，已签无效认定；额度恢复后按新 run_id 补跑） |

派生账：`_registry/ledger-20261205.json`；签署包：`_registry/signoff-packet-20261205.md`（签署人 黄钧锶 (hjs)，角色作者自审，非独立盲审）。口径：每题每臂 1 次，模型不同，只作**产品配置下的单次观察**，不构成 Harness 因果差异、稳定性或排行；`invalid` 与 `missing` 不进分母。

## 6. 2026-12-05 架构复审记录

多轮交互留下的漂移已逐项对齐，处置与遗留如下。

| 复审发现 | 影响 | 处置 |
|---|---|---|
| Design 题包缺 `task/inputs/`，与"自包含题包"合同不符 | 初始输入只能从 run 现场反推 | 已从公开题包重建 36 条快照，并逐条与投喂前 `initial_workspace` 字节比对一致 |
| Recap 验尺只有 3 例，缺 `empty` | 与第 2 条硬规则不一致 | 已补 `empty` 用例（0.0 且 `valid_output=true`），原三例现场未改 |
| 两个题包的 `judge/` 目录结构不同：Recap 内还混放运行器、验尺器和 Dockerfile | 工具与冻结评分器同目录，存在"两套真源"和误改风险 | 工具统一移到 `_tools/`，镜像配方移到 `_tools/image/`，旧件以 `history/` 前缀留档、不删除 |
| `judge/` 下残留 `__pycache__` | 冻结判卷树混入可再生副产物 | 已清理（不在哈希清单内，不影响既有分数） |
| 五个 `run-status.json` 字段集不一致（Codex 场缺 `model_observed`/`valid_output` 等） | 跨场读取需按产品分支判断 | 统一为 `autorubric-run-status-v1`：只增字段不改原值，Codex 未观测项显式 `null` |
| `F:\tmp_run` 根目录散落 5 个一次性脚本 | 与存档内工具重复 | 收进 `_tools/history/`，`F:\tmp_run` 根只留存档与两个历史实验目录 |
| 终裁建议与哈希清单互相覆盖（先写状态后建清单） | 首次跑出现 `artifact hash mismatch: run-status.json` 假告警 | 收口顺序固定为"先状态、后清单"；复跑确认 5 场 `artifact_manifest_match=true` |
| 题面适配只存在于历史脚本的正则里 | 无法证明"只改了两处、没动别的" | 固化 `_tools/adapt_prompt.py`；两题各生成 `task/prompt-adaptation.json`（上游哈希、两条规则、unified diff、结果哈希、白名单校验），重算结果与既有 `prompt.txt` 逐字节一致 |
| D1/D2/D5/D7 只有人工观察 | 无法自动复核，口径随人漂移 | 新增 `_tools/verify_rubric.py` 逐场断言：3 场有效场四维全 pass，2 场 invalid 如实记 fail；`--strict` 下有效场断言失败即非 0 退出 |
| 5 场终裁未签署 | 结论不可引用 | 生成签署包并由签署人确认后落 `signoff` 块：3 场 `pass` + 配置观察，2 场无效认定；`human_signoff=signed` |

仍开放的事：Codex Design 臂待额度恢复后按新 `run_id` 补跑（现记 `invalid`，不进分母，也不记 `missing`）；`trigger` 字段仍只到间接映射，逐项回指原题句需再补；本批签署是作者自审（已见分数与证据包），若要对外表述为"独立复核"须按仓库 `reviews/` 流程另请第三方签署。
