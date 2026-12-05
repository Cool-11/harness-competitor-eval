# InfoOrgBench Recap/mini-001 首题存档

## 目录与投喂边界

- `task/prompt.txt`：实际发送给两款 CLI 的同一题面。相对于上游 `TASK.md`，只把运行路径适配为容器内 `/agent_run/workspace` 和 `/agent_run/check_inventory.py`。
- `task/inputs/`：51 条初始记录的只读归档。每场运行的 `workspace/inbox/` 由上游 `run_task.py prepare` 独立生成。
- `task/任务要求.md`、`task/rubric_contract.json`：裁判侧执行合同和七维观察范围，不进入被测容器。
- `judge/benchmark/`：固定版本上游 scorer、公开任务包和参考答案；`judge/checker_validation/`：golden、near_miss、tampered、empty 四类 checker 自测（empty 于 2026-12-05 架构对齐时补录，前三例现场未改）。`judge/` 只放冻结评分器与验尺现场，裁判侧工具已统一到存档根 `_tools/`。整个 `judge/` 不挂载到被测容器。
- `runs/<run_id>/`：每场独立保存 `prepare.json`、最终 `workspace/`、官方 `result.json`/`output.json`、`evidence/` 原始日志、会话轨迹、初始文件副本、容器预检和哈希清单。

## 评分口径

官方主分是 `result.json.structure_score`，原始范围 0–1，展示时乘 100。`valid_output`、`unplaced`、`exact_tree` 和其他指标保留原值。七维观察独立记录，未测或无证据时为 `NA`，不能折成 0；不得用自己写的七维脚本替换官方成绩。

复算：`python judge/benchmark/run_task.py score runs/<run_id>`。复算会重写 `result.json`/`output.json`，所以每场的 `evidence/result.first.json` 与 `evidence/output.first.json` 保留首判原件。验尺现场保留在 `judge/checker_validation/`；重跑验尺用存档根 `_tools/verify_checker.py <题包根>`。

本题每配置一次运行，且两臂模型不同。只报告 **Codex × gpt-6-sol** 与 **DSH × deepseek-flash** 的配置观察，不给出 Harness 因果差异、稳定性或正式排行。CLI 场次以原生日志和磁盘产物取证；没有桌面截图。

来源：InfoOrgBench commit `98b7dc9d6738cfaa97db97850df6fcc1ee90b988`。代码依 MIT；Recap 记录来自 AMI Meeting Corpus，按 CC BY 4.0 署名与复用。详细来源与条款见 `judge/LICENSE`、`judge/NOTICE.md`。
