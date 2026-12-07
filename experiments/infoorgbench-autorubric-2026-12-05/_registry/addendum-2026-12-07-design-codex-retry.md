# 2026-12-07 补跑增补：InfoOrgBench Design/mini-001

## 结果

| 题目 | 产品 × 模型 | run_id | 官方结构分（0–1） | 完整性 | 未归位 | 状态 |
|---|---|---|---:|---|---:|---|
| Recap/mini-001 | Codex × gpt-6-sol | `pilot-20261205T131230Z-codex-4620871a` | 0.573872 | 通过 | 0/51 | 12 月 5 日已签的配置观察 |
| Recap/mini-001 | DSH × deepseek-flash | `pilot-20261205T125546Z-dsh-976696a1` | 0.439476 | 通过 | 0/51 | 12 月 5 日已签的配置观察 |
| Design/mini-001 | Codex × gpt-6-sol | `pilot-20261207T093445Z-codex-6f332f6b` | **0.949078** | 通过 | 0/36 | **机械建议通过，待本次签署** |
| Design/mini-001 | DSH × deepseek-flash | `pilot-20261205T131953Z-dsh-be89fac5` | 0.949078 | 通过 | 0/36 | 12 月 5 日已签的配置观察 |

Design 的旧 Codex 场 `pilot-20261205T131953Z-codex-59892c68` 因 provider 用量上限未执行题目，原判 `invalid` 且排除；新场为独立 run_id，不覆盖旧证据。Recap 的首次 Codex 网络失败场也继续保留为 `invalid`。

## 新场验证

- 原生 Codex 会话：`model=gpt-6-sol`、`model_provider=openai`；CLI 退出码 0，112.66 秒，未超时。
- 上游 `run_task.py score`：`valid_output=true`、`structure_score=0.9490781387181738`、`unplaced=0`。首判 `result.json` 与 `output.json` 已留原件；离线复算哈希逐字节一致。
- 冻结题面、上游裁判文件哈希核验通过。四类 checker 自测：golden=1、near_miss=0.930678、tampered=0、empty=0。
- 机判断言：D1/D2/D5/D7 为 pass；D3/D4/D6 为 NA。机械终裁建议为 `pending_review`，正式准入须经签署。
- 原生会话、stdout/stderr、容器隔离预检、初始工作区、最终产物和哈希清单存放在该 run 的 `evidence/`。CLI 运行没有桌面截图。

## 结论边界

每个有效格位只有 1 次运行。Codex 与 DSH 使用不同模型，所以本表只显示两种产品配置在两题上的单次观察，不能计算 Harness 的独立因果贡献或稳定性。Design 两场官方分数相同，不代表过程或能力相同；D3/D4/D6 未测量，不得折成 0。
