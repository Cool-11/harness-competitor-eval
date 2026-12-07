# InfoOrgBench Recap/mini-001 同模型探索配对

原始存档仍在 `F:\tmp_run\跑测题目存档\infoorgbench-recap-mini-001\controlled-pairs\matchpair-20261207T153812Z-aa6e7d`。仓库使用较短目录名，避免 Windows 检出时路径过长；`study_id` 和两个 `run_id` 保留原值。

先看 [preregistration.json](preregistration.json)，再看 [review.json](review.json) 和 `runs/<run_id>/evidence/`。`control/frozen-source.zip` 保存当时投喂的题面、51 个原始输入及官方 checker，共 65 个文件。`control/` 中的脚本是本次裁判侧执行原件，路径参数保留当时本机值；公开仓库复核入口是从仓库根目录运行 `python scripts/issue17_audit.py`。它验证冻结文件、全部运行证据哈希和隔离副本上的官方评分复算。

Codex 与 DSH 均调用 `deepseek-flash`，每臂仅一次。Codex 使用 Responses API 与容器外层隔离，DSH 使用原生 Messages 调用与 `workspace-write`；工具集也不同。两场均为 `pending_review`，本配对只记录配置观察，不构成 Harness 因果结论或稳定性估计。
