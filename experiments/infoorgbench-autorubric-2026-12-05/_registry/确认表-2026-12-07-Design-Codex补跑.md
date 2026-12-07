# 首批 InfoOrgBench 补跑确认表（待用户签署）

确认对象：`Design/mini-001` 的 Codex × `gpt-6-sol` 新场 `pilot-20261207T093445Z-codex-6f332f6b`。12 月 5 日的签署记录属于历史批次，本表只针对本次补跑，不追认或修改旧场。

| 核对项 | 待确认事实 |
|---|---|
| 运行身份 | 新 run_id；原生会话记录 `gpt-6-sol` / `openai`；容器无宿主目录挂载，隔离预检通过 |
| 上游成绩 | InfoOrgBench 原生 `structure_score=0.9490781387181738`；`valid_output=true`；36 条全部归位，未归位 0 |
| 尺子验证 | golden=1、near_miss=0.930678、tampered=0、empty=0；首判与离线复算哈希一致 |
| 七维观察 | D1/D2/D5/D7 的机械断言通过；D3/D4/D6 为 NA，尚无独立七维数值总分 |
| 旧失败场 | 12 月 5 日 Codex Design 因额度限制记 `invalid`，不折零、不进有效分母；原证据保留 |
| 解释级别 | 每格 1 次且模型不同，仅为产品配置下的单次观察；不得写成 Harness 因果差、稳定性或排行 |

证据入口：`infoorgbench-design-mini-001/runs/pilot-20261207T093445Z-codex-6f332f6b/`。逐场机械建议见 `adjudication.json`；本次增补报告见 `_registry/addendum-2026-12-07-design-codex-retry.md`。

## 签署选择

- [x] **确认**：我认可上述事实、边界和新场的 `pass` 终裁；准许把它纳入“产品配置单次观察”表。
- [ ] **暂不确认**：我要求复核，意见：____________________________

签署人：hjs  日期：2026-12-07

状态：**已由用户在当前对话明确确认**。签署范围仅为本次 Design/Codex 补跑事实、边界和终裁。
