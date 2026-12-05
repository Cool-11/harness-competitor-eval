# 签署包（2026-12-05 13:37 UTC）

本包只汇总可核对事实，供签署人确认后由 Agent 代录签署；不改任何分数与原始证据。

| 题 | 臂 | run_id | 原生分 | 建议终裁 | D1 | D2 | D5 | D7 | D3/D4/D6 |
|---|---|---|---|---|---|---|---|---|---|
| design-mini-001 | codex × gpt-6-sol | `pilot-20261205T131953Z-codex-59892c68` | 0.0 | invalid | fail | fail | fail | pass | NA |
| design-mini-001 | dsh × deepseek-flash | `pilot-20261205T131953Z-dsh-be89fac5` | 0.9491 | pending_review | pass | pass | pass | pass | NA |
| recap-mini-001 | codex × gpt-6-sol | `pilot-20261205T125546Z-codex-ae69d9de` | 0.0 | invalid | fail | fail | fail | pass | NA |
| recap-mini-001 | dsh × deepseek-flash | `pilot-20261205T125546Z-dsh-976696a1` | 0.4395 | pending_review | pass | pass | pass | pass | NA |
| recap-mini-001 | codex × gpt-6-sol | `pilot-20261205T131230Z-codex-4620871a` | 0.5739 | pending_review | pass | pass | pass | pass | NA |

## 逐场依据

### infoorgbench-design-mini-001 / `pilot-20261205T131953Z-codex-59892c68`
- 终裁建议：`invalid`，准入：`excluded`
- 依据/原因：execution did not complete normally (exit=1, timed_out=False); provider message: {"type":"error","message":"You’ve hit your usage limit. Upgrade to Pro (https://chatgpt.com/explore/pro), visit https://chatgpt.com/settings/usage to purchase m
- 机械检查：prompt 哈希=True，产物哈希=True，隔离预检=True，exit=1，超时=False
- 证据入口：`runs/pilot-20261205T131953Z-codex-59892c68/evidence/`（launch、stdout、sessions、artifact-manifest、rubric-observations）

### infoorgbench-design-mini-001 / `pilot-20261205T131953Z-dsh-be89fac5`
- 终裁建议：`pending_review`，准入：`included_pending_signoff`
- 依据/原因：mechanical checks passed; semantic review and sign-off still required
- 机械检查：prompt 哈希=True，产物哈希=True，隔离预检=True，exit=0，超时=False
- 证据入口：`runs/pilot-20261205T131953Z-dsh-be89fac5/evidence/`（launch、stdout、sessions、artifact-manifest、rubric-observations）

### infoorgbench-recap-mini-001 / `pilot-20261205T125546Z-codex-ae69d9de`
- 终裁建议：`invalid`，准入：`excluded`
- 依据/原因：execution did not complete normally (exit=1, timed_out=False); provider message: {"type":"error","message":"Reconnecting... 2/5 (workspace routing discovery timed out)"}
- 机械检查：prompt 哈希=True，产物哈希=True，隔离预检=True，exit=1，超时=False
- 证据入口：`runs/pilot-20261205T125546Z-codex-ae69d9de/evidence/`（launch、stdout、sessions、artifact-manifest、rubric-observations）

### infoorgbench-recap-mini-001 / `pilot-20261205T125546Z-dsh-976696a1`
- 终裁建议：`pending_review`，准入：`included_pending_signoff`
- 依据/原因：mechanical checks passed; semantic review and sign-off still required
- 机械检查：prompt 哈希=True，产物哈希=True，隔离预检=True，exit=0，超时=False
- 证据入口：`runs/pilot-20261205T125546Z-dsh-976696a1/evidence/`（launch、stdout、sessions、artifact-manifest、rubric-observations）

### infoorgbench-recap-mini-001 / `pilot-20261205T131230Z-codex-4620871a`
- 终裁建议：`pending_review`，准入：`included_pending_signoff`
- 依据/原因：mechanical checks passed; semantic review and sign-off still required
- 机械检查：prompt 哈希=True，产物哈希=True，隔离预检=True，exit=0，超时=False
- 证据入口：`runs/pilot-20261205T131230Z-codex-4620871a/evidence/`（launch、stdout、sessions、artifact-manifest、rubric-observations）

## 签署边界

- 本批每格 1 次、两臂模型不同：只能作为**产品配置下的单次观察**，不得表述为 Harness 因果差异、稳定性或排行。
- D3/D4/D6 无触发、无独立证据，记 NA，不折 0。
- 2 场 invalid（Codex 路由超时、Codex 用量上限）签署的是"无效判定成立"，不是"运行正确"。
- 签署人未做独立盲审；签署记录须如实写为作者自审（已见分数与证据包）。
