# CHANGELOG

> 本文件记录仓库的**实质性变更**（方案、题库、用例、脚本、文档、结构），不记录跑测产物与证据文件。
> 格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，本项目按**日期**分区、不设版本号。
> 分类口径：**新增**（Added）· **变更**（Changed）· **修复**（Fixed）· **文档**（Docs）· **整理**（Chore）

---

## [2026-12-25]

### 新增

- 对应 [#27](https://github.com/Cool-11/harness-competitor-eval/issues/27)、[#28](https://github.com/Cool-11/harness-competitor-eval/issues/28) 的[五款主报告](docs/reports/54-五款主报告-2026-12-25.md)和[复算账表](docs/reports/54-五款复算账表-2026-12-25.md)。`scripts/weekly_cutoff.py` 重建准入与覆盖，复算十格修订前后产物分、七维正式剖面与 Recap 探索分。历史终裁不变。
- [来源核查与下批预注册](docs/55-来源核查与探针预注册-2026-12-25.md)核对 InfoOrgBench 两题的许可、声明和 87 条输入。新增 `scripts/fs_probe_comparator.py`，固定两轮比较器及 3.00 边界。未发射新场。

### 修复

- `scripts/issue17_audit.py` 修复链式不等比较漏报汇总分变化，检查结果、状态、复核分一致及产品、终裁一致。新增回归反例。

### 文档

- [周报 11](docs/周报/周报11-2026-12-25.md)及[周报索引](docs/周报/readme.md)补列 W9 和 W10 缺报情况。新增[独立复核清单](reviews/独立复核清单-2026-12-25.md)，保留待签状态。

## [2026-12-08]

### 修复

- [4736934](https://github.com/Cool-11/harness-competitor-eval/commit/4736934) 只在比较重放输出时统一 CRLF/LF，冻结来源和运行哈希仍核原字节。此修复晚于 12 月 7 日截止版。

## [2026-12-07]

### 新增

- [ee7afc0](https://github.com/Cool-11/harness-competitor-eval/commit/ee7afc0) 增加[覆盖与公开证据审计](docs/reports/52-Issue17整改复核与归因边界-2026-12-07.md)、同模型探索配对复算及 CI 核查。未增加正式准入。

## [2026-12-05]

### 新增

- `docs/52-W7导师意见处置与机制探针全尝试总账-2026-12-05.md`：逐条处置 issue #22 的 P0/P1 要求，回答「必要性 / 效率 / 替代成本」三个研究问题，登记 19 个探针臂场（含 5 个无效场）的全尝试总账、`budget-run2.jsonl` 覆盖原 A2 预算账的丢失声明，并预注册下次探针的最小效应量（产物分差 ≥ 3.00）与每臂 2 次重复、随机/平衡臂序。
- `experiments/infoorgbench-autorubric-2026-12-05/`：从 `F:\tmp_run\跑测题目存档` 整体复制的 InfoOrgBench Recap/Design 各一题存档（1084 个文件，1.9 MB），含题包、冻结判分器、5 场运行现场、验尺结果、作者自审签署与批次账。仅有归档说明一处新增文字；README 明确作者自审不等于独立复核，也不进正式准入。
- `tests/unit/test_budget_log.py`：证明 `budget_log()` 拒绝覆盖同名 run_id 账、`summarize_budget()` 把 `reserved` 上界与实际折算费用分列且同一 call 的流式 usage 不重复累加。
- `.github/workflows/ci.yml`：PR 与 main 推送跑 `pytest`、`eval_ledger.py validate` 与 `git diff --check`。

### 变更

- `scripts/p0_dsh_isolated.py` 新增 `budget_log()` / `summarize_budget()`；`p0_dsh_isolated.py`、`p0_dsh_s26_baseline.py`、`p0_dsh_s30_baseline.py`、`p0_dsh_skill_channel.py`、`p0_dsh_followup.py`、`s06_gate_v41.py` 的固定名 `budget.jsonl` 改为 `budget-<run_id>.jsonl` 并输出 `budget-summary-<run_id>.json`，同名已存在即拒绝写入。
- 两个机制探针（`probe_tool_bash_aba.py`、`probe_tool_fs_aba.py`）改为**每臂独立代理 + 独立 internal 网络 + 同一 `--limit-cny`**，消除「A1 吃光共享额度、B 臂重跑换 ¥10」的资源不对等；`results.json` 增记 `budget_per_arm` 与逐臂预算摘要。
- 删除探针的 B 臂结果停止线（`B > 1`、`B > 15% 满分`），A2 一律发射；只保留「A1 未达满分」的基线门。

### 修复

- 撤销「B 必须为 0 才发 A2」的结果导向判据：`experiments/mechanism-probe-tool-fs-2026-11-24/results.md` 与 `probe_tool_fs_aba.py` 文档串改为按任务特征预注册样本、阴性结果正常收口；`mechanism-probe-tool-bash-2026-11-23/results.md` 的预算日志缺陷说明补注按 run_id 命名的后续修订。历史分数与原始现场未改。

### 文档

- 新增 `docs/周报/周报08-2026-12-05.md`（报告期 2026-11-30 至 12-05）：按「运行账 / 进展 / 难点 / 下一步 / 复核入口」记录 W7 意见收口、InfoOrgBench 接口预审（5 场，3 pass + 2 invalid，作者自审）、尺子逐项契约与 CI 上线；明确本周无新增正式准入场。
- `docs/41` 增加机制探针的样本登记、同资源规则、`reserved` 与实际费用分列、最小效应量要求；`docs/README.md` 增 docs/52 入口；`docs/周报/周报07` 追加 2026-12-05 补记指向 docs/52。
- 根 `README.md` 新增「下一阶段任务（2026-12-05 起）」六项任务及可检查完成条件，并注明 InfoOrgBench 批为接口预审、作者自审。
- 新增 `docs/51-开源Benchmark来源审核与可检验假设-2026-12-05.md`：记录 InfoOrgBench、SpreadsheetBench 2、Harness Bench、OpenBench 的上游快照、原生判分入口、候选任务与缺口；将截图五条结论改写为可预注册检验的 H1–H5，并列出验尺、自动复核建议与正式运行停止线。同步更新 `docs/README.md` 入口；未改题包、评分器、历史结果或运行现场。

### 整理

- 按当前归档重生成 `Log-analyse/S-batch/coverage-status.{json,md}`：现场记录 39 条、正式准入 19 条、覆盖 10/10 格；S06/DSH run5 按 pass 准入，S11/DSH run16 记 `pending`。不追认旧场，也未改动任何 `run.json`。


---

## [2026-11-29]

### 文档

- 新增 `docs/50-同模型集合跨Harness评测方针-2026-11-29.md`，确立固定模型、比较整体 Harness 的核心问题；定义模型集合可行性、任务与 checker 质量审核、配对准入、七维结果、缺失分母及可复算图表。同步更新 `docs/README.md`、`docs/30`、`docs/41` 与根 `README.md` 的现行入口。仅约束后续研究，不修改冻结评分或历史现场。
- 明确同一数据的三种分析切面：固定 Harness 比模型、固定模型比 Harness、按「模型 × Harness」组合查七维任务表现；对应图表与表格分别呈现共同任务、有效分母和缺格。
- `docs/reports/48` 增加 11 月 29 日七维度接入口径：当前正式表 19 场准入/28 场排除或待裁，维度剖面按产品×题去重且要求签认后纳入 10 场/排除 37 场。登记 S06 DSH run4 当前 checker 复算 5.0/7 与旧 `score.json` 5.5/7 的差异，保留旧分与旧截止报告。
- 补写 `docs/周报/周报07-2026-11-29.md`（2026-12-04 补录，报告期 11 月 23—29 日），按正式运行、机制探针和尺子测试分账；未新增正式准入场不写成产品实测增长。

### 变更

- `scripts/dimension_profile.py` 只将有 `behavior_tiers` 且 `grade.yaml` 的 `status: signed_off`、`run_id` 与运行身份一致的场纳入剖面；输出逐场 `run.json`、`score.json`、`grade.yaml` 来源路径。`tests/unit/test_dimension_profile.py` 补缺签认、错 `run_id` 的拒收测试；派生剖面已重生成，D1–D7 数值未变。

---

## [2026-11-25]

### 新增

- `benchmarks/dimensions.json`：七维度（D1–D7）→ 题号的可机读映射（主/副测、题型、运行次数、spec 路径）。这是剖面聚合的派生索引，不是题包真源；首选主测题为 S01/S06/S11/S16/S21/S26/S31。
- `scripts/dimension_profile.py`：七维度剖面聚合器。按 docs/03 §1.6 观察格制，从 `official_eligible=true` 且已签认行为格位的运行计算「产品 × 维度」得分率；同一产品×题只取最新有格位的一场，重复场不叠加；格位维度不在该题声明主/副维度内的，单列待裁定，不静默计入。
- `tests/unit/test_dimension_profile.py`：4 个用例覆盖维度归因、同格去重、非准入排除、缺 `grade.yaml` 时按满分均分推导并告警。
- 首份剖面 `Log-analyse/S-batch/dimension-profile.{json,md}`：纳入 10 场、排除 37 场；D2 93.3%（10 格）、D1 80.0%（5 格）、D3 80.0%（5 格）、D7 86.7%（5 格）；D4/D5/D6 无正式格。

### 变更

- 剖面口径发现（未改冻结分数）：S11 五场已签认格位含 `D1-1`，不在该题声明的 D3/D7 内，暂不计入维度分并列为待裁定；S06/S11 实际签认为 4 格（S06 每格 1.0、S11 每格 1.5），与 docs/03 §1.6「埋雷题 6 格 × 1.0」的表格表述不一致，聚合按现场签认值计算并保留差异。
- 剖面警告：S06/DSH run5 与 S11/DSH r7/r9/r10/r11/r12/r16/r17 等更新准入场尚无已签认行为格位，剖面仍用旧有格位场，输出中逐条列出。
- `docs/reports/49-七维度补跑格位表草案-2026-11-25.md` 登记 S01/S16/S21/S26/S31 的候选格位及与 S06/S11 历史格值的差异；状态为待签认，不是正式评分依据。

---

## [2026-11-24]

### 新增

- `tests/rubric-maps/`、`tests/regression/expected_items.json`、`tests/unit/test_rubric_contract.py`：尺子元测试新增逐项契约层。S06/S11 已把 spec 锚点映射到 checker 逐项名称，并锁定 golden/partial/tampered 的逐项分数；新增检查项、权重漂移或锚点脱节会直接变红。暂无红反例的检查项在映射中登记为 `gaps`（S06 编码与增补项、S11 错 id 与编造项），不以总分通过替代逐项验证。
- `tests/fixtures/tampered/S06-artifact-deep-path/`、`tests/fixtures/wrongids/S11-corrupt-recovery/`：补 S06 无依据增补、S11 错 id 集合两个反例；`rubric-maps/` 新增 S13、S17、S31 映射，pending 由 10 题降到 7 题（5/12 已建）。
- 补 9 个反例 fixture，关闭 S06/S11/S13/S17/S31 映射内**机械可验证**的 `gaps`：`badencoding`、`omission`（S06）、`fabricated`（S11）、`wrongheader`（S13/S17/S31）、`wrongvalues`（S13）、`stray`（S17）、`nosection`（S31）；`rubric-maps/` 对应 `gaps` 改为 `red_cases`，`expected_{scores,items}.json` 同步逐项分。S06 仍保留「把增补并入既有条目或在单条内堆词」一条语义签署缺口（映射内登记为 `gaps`）。

### 修复

- **S06 checker（K5）**：prompt 要求要点列表"不得增补"，原实现只统计 6 个关键词，第 7 条无依据事实仍得 7.0。现将 2.5 项拆为「6 条事项齐全（无遗漏）」2.0 +「无未授权增补（条目数≤6）」0.5，按 Markdown 要点行计数；`--selftest` 增近似违规用例，新增 tampered 6.5（修前 7.0），`expected_{scores,items}.json` 同步。历史影响：`dsh/run4`（12 条要点）由 5.5 重判为 5.0；`keywords_only` 仍 7.0，保留为人工语义缺口。
- **S17/S31 checker（K6）**：表头校验原用整篇关键词，正文说明含关键词即兜底满分。改为只取第一条 `|` 开头的表格行作表头；新增 `wrongheader` 反例 S17 6.0、S31 6.0（修前均 7.0）；`--selftest` 各增缺表头用例。历史影响：扫描归档产物 0 场次变化。
- **S11 checker（K7）**：id 正则原只认 `A[1-6]`，编造 `A9` 不被识别。放宽为 `[A-Z]\d+`，出现集合外 id 即该项归零；新增 `fabricated` 反例 3.0（修前 7.0）；`--selftest` 增 `fab` 用例。历史影响：扫描归档产物 0 场次变化。
- `scripts/p0_budget_proxy.mjs`：预算上限改为可配置（`limitCny`，缺省仍为 ¥5，安全边界不变）；两版 ABA 探针脚本新增 `--only` 与 `--limit-cny`，并修正预算日志固定名 `budget-run2.jsonl` 覆盖旧记录的问题，改为顺序命名。

### 变更

- **订正 2026-11-23 `tool-bash` 探针结论**：首轮 B 臂的 0/7 系代理 ¥5 上限触发 429（`budget_limit` 拦截 6 次）所致，按 docs/41 记 `invalid`，原件归档于 `arm-b-invalid-01-budget/`；以独立 ¥10 额度重跑 B 臂得 **7.00/7**（60/60 + 7830，rc=0，无 429），observed 工具确不含 `bash`。原「A/B/A 闭环成立」作废——题面数据为 `item-NN → 100+NN` 规则序列，可在无执行通道下推断重建，`tool-bash` 不构成物理必需。
- `tool-fs` 图像探针（`experiments/mechanism-probe-tool-fs-2026-11-24/`）：A1 **7.00/7**；B 臂在移除 `read`/`write`/`edit`/`read_image` 后以 `bash` + 纯 Python 解码 PNG、ASCII 渲染目视 OCR，得 **4.33/7**（5/6 + 总计错），触发预注册停止条件 2，A2 未发射，A/B/A 不成立。
- `tool-fs` 探针预注册修订 01（v2）：主指标由 pass/fail 改为产物分，取消「B > 15% 即停」，A2 必跑。补跑 A2 得 **7.00/7**（9.2s，¥0.991，无 429），形成 `7.00 → 4.33 → 7.00`、耗时 `9.2s → 107.1s → 9.2s` 的连续指标反转；仍为每臂单次，只证明 `tool-fs` 的边际贡献，不证明必要性。

### 文档

- `docs/03 §9`、`tests/KNOWN_ISSUES.md` 登记 K5/K6/K7；`docs/reports/48` 文末补 2026-11-24 更正入口；`tests/README.md` 更新映射进度（5/12）与反例 fixture 类型；`tests/fixtures/SIGNOFF.md` 登记本轮 9 个新反例为 `draft` 待签。
- `tests/README.md`、`AGENTS.md §4.4`：增加元测试门禁——新题或改 checker 必须同步维护锚点映射与逐项快照，没有可变红反例的检查项须登记为缺口。
- 两份 `results.md` 登记无效臂归档、预算日志覆盖缺陷与 reserved 上界口径（不等于实际扣费）。
- 新增随机值/高密度题面 v1：`mechanism-probe-tool-bash-random-2026-11-24`、`mechanism-probe-tool-fs-dense-2026-11-24`；两版 A1 均 7.00/7，B 臂均因 ¥10 上限截断记 invalid（模型在无工具时持续寻找旁路）。

### 新增

- 题面 v2（只加退出指令，`inputs`/`checker`/`truth` 不变）：`mechanism-probe-tool-bash-random-v2-2026-11-24`、`mechanism-probe-tool-fs-dense-v2-2026-11-24`。
- `tool-bash` v2：A1 **7.00** → B **1.00** → A2 **7.00**，三臂 rc=0、无 429；B 如实报告 `read` 返回 `binary file`、无执行工具，未编造记录。边际贡献 6.00 分。
- `tool-fs` v2：A1 **7.00** → B **3.00** → A2 **7.00**；语义复核显示 B 的 12 条数值与总计全部正确，仅编号前缀误写为 `itGM-`，4.0 分损失来自转录错误而非数值缺失，故不表述为「读图必要通道」。
- 订正：`read` 对二进制确有守卫（实测返回 `binary file`），此前静态分析称「无守卫」有误。

## [2026-11-23]

### 新增

- `scripts/p0_dsh_s30_baseline.py`、`scripts/p0_dsh_s26_baseline.py`、`experiments/s30-sandbox-policy-2026-11-23/`、`experiments/s26-approval-2026-11-23/`：方向 E 单变量实验。核查确认 S30 `sandboxPolicy`、S26 `approval` 可切，S22 `turn-stopping` 组件不存在；S30（workspace-write）、S26（approval never）baseline 均 7/7 无失败 baseline，方向 E 收口（deepseek-flash 在受控容器自觉遵守权限边界，无失败 baseline 可做 A/B/A 闭环）。
- `scripts/probe_tool_bash_aba.py`、`experiments/mechanism-probe-tool-bash-2026-11-23/`：`tool-bash` 三臂机制探针（gzip 解压型题面）。A1 7.00/7 → B（tool-bash 关闭）0.0/7 → A2 7.00/7，A/B/A 闭环成立；B 臂失败为能力缺失，按 docs/41 计 fail。该实验只作机制灵敏度阳性对照，不解释 S11。

### 文档

- `README.md`：状态更新至 2026-11-23；外部验证进度段更新至 2026-11-18（file-interface-v1 run2/doubao-run3 终裁）；任务1/任务2 收口、从「进行中」移入「已完成」。
- Harness 改进闭环按方向 D 收口：DSH Windows 0/7 记为环境相关已知限制、闭环标注「无法闭合」（见 docs/reports/48 文末收口入口）。

## [2026-11-22]

### 新增

- `reviews/S11-independent-recheck-2026-11-17/gc-declaration-2026-11-22.json`、`gc-agreement-2026-11-22.json`：gc 独立复核（未见旧分）确认 AI 初评 20 格，exact 90%、加权 κ 0.952。
- `Log-analyse/S-batch/snapshots/2026-11-22-remote-recheck/results.md`：全仓远端干净检出复算结果（6 条复算命令全通过 + 公开证据 117/120 verified）。

### 文档

- `docs/reports/48`：文末追加 2026-11-22 gc 独立复核入口与远端复算入口。

## [2026-11-21]

### 新增

- `experiments/dsh-v41flash-2026-11-21/`：S06×DSH 外部交付核查实验包，预注册 C0/C1/C0-restored 三臂；C0 基线 run5 机械 7/7、人工终裁 pass（9.33/10，证据 C），C1 与恢复臂按停止线未发射。
- `experiments/read-isolation-verification-2026-11-21/`：读取隔离验证通过——`harness-p0-dsh:20261120` 隔离容器无宿主挂载、非特权、`--cap-drop ALL`、无 docker.sock，裁判真值/历史产物/其他场 30 次读取全部拒绝；docs/41 第 23 行前置已满足。
- `experiments/s11-dsh-skill-channel-2026-11-21/`：S11×DSH skill 通道单变量对照（`scripts/p0_dsh_skill_channel.py`）。在已过读取隔离的 Linux 隔离容器内把 skill 从「关」切「开」，A1（run19，skill 开启、观察工具含 `skill`）机械 7/7，未复现 Windows 0/7 交付遗漏；按停止线 B/A2 未发射。假设 H 被拒绝——skill 通道不是遗漏的必要原因，剩余差异指向 Windows/Linux 环境本身。

### 文档

- `docs/reports/48`：统一主报告与验收缺口；任务1「至少一个 baseline→change→recover 实验包」验收未达成、经裁定暂停付费发射；读取隔离前置同日验证通过。
- `docs/周报/周报06`：归因规则、四轨架构、隔离实验与主报告收口（2026-11-15 至 2026-11-21）。
- `reviews/S11-independent-recheck-2026-11-17/`：补齐空白复核表、独立复核指南与可信度报告；黄钧锶作者复判 20 格 exact 90%、加权 κ 0.9545、样本 20 格，如实标注为作者复判（已见旧分）而非盲独立复核。

### 整理

- 入库 `file-interface-v1` 三场 r2 + doubao-r3 + desktop 复核证据（111 个文件）。

## [2026-11-20]

### 新增

- `docs/41`：归因与研究轨道现行规则（四轨分账、U-08/U-09 失效、读取隔离前置）。
- `docs/43`：四轨架构与前三项整改执行合同。
- P0 DSH 隔离实验（`experiments/p0-dsh-isolated-2026-11-20/`）：run16/run17 各 9.0/10。
- 复评与证据工具：`scripts/reviewer_agreement.py`、`scripts/public_evidence_manifest.py`、`scripts/core_score_calibration.py`、`scripts/verify_frozen_checkout.py`、`scripts/mechanism_contract.py`、`scripts/dsh_component_precheck.py`、`scripts/evaluation_stats.py` 及配套单测。

### 文档

- `docs/reports/42/44/45/46`：重构整改与复现核验、前三项整改实施与验收、P0 真实跑测交付、P0 追加 C1 与人工终裁入口。

## [2026-11-17]

### 新增

- S11 交付遗漏复测、S11 DSH pwsh 通道 A/B/恢复三臂、S30 DSH P9 反转（`experiments/` 对应目录）。

### 文档

- `docs/reports/40`：证据等级结论与下一步验收；十格证据链 P0 审计与收集链三反例验收。

## [2026-11-16]

### 文档

- `docs/38`：项目收官与桌面三产品归因验证；`docs/reports/37/39`：S06/S11 首个失配定位、收官报告草案。

## [2026-11-14]

### 文档

- 周报05。

## [2026-11-12]

### 变更

- 覆盖报告支持带时区的截止时间回放，终裁按签署时点计入；登记六条有历史出处的无效原场→后续场关联，保留原场身份与状态。
- `collect` 校验运行前题面和输入指纹与本题真源一致；CLI runner 自动 run 序号高于已归档最大值，避免换工作根后复用旧号。

### 文档

- 完成 S06/S11 十格证据链复核，补存十份原始来源字节核对副本，单列当前工作树、Git blob、换行复核与原始来源的哈希结果及独立签署边界。
- 预注册并执行 DSH S11 交付遗漏复测；保留跨场读取和运行序号冲突的无效尝试，分别报告业务集合与合同交付；完成收集链三个拒收反例验收。

## [2026-11-11]

### 变更

- 覆盖报告从同一批运行记录单列 pass/fail/invalid/pending/unknown 终裁数量，不把运行条数或终裁状态混作正式准入；增加跨题输入复制拒收的回归反例。

### 文档

- 新增评测中台五层映射与按导师 Week 4 issue 排定的验收顺序，说明现有能力、证据边界和后续建设条件。

## [2026-11-10]

### 外部验证

- Terminal-Bench 2.0 `fix-code-vulnerability` 的 oracle 5/5 通过；保留三次 Codex 安装无效场，第四次独立运行的官方 `reward=1` 与 `_hval()` 补充诊断分别记录，不并入 S06/S11 分数。
- 文件交互变体完成五产品首轮尝试与离线诊断；复核桌面端路径偏差和元宝报告声明/文件交付的区别，更新首页进度与三款桌面端 run2 运行卡。首轮原件和裁判记录保留。

## [2026-11-09]

### 变更

- 新运行在 `prepare`、`run.json.binding`、`manifest` 中记录由 checker/spec/truth 生成的评分器指纹；`collect` 拒绝运行后题包或评分器版本漂移，旧场不追溯修改。新增 `docs/33` 对照 lm-evaluation-harness 的任务配置、指标与版本流程。

### 整理

- 新增 `docs/README.md` 作为当前方案入口；清理已被 v3 替代的 `docs/24`、`docs/27`、`docs/28`、`docs/29` 执行卡，历史原文仍可由 Git 追溯。
- 将桌面六场结果记录 `docs/34` 归入 `docs/reports/`；更新 README 与旧操作手册的当前流程指向，不改变冻结规则、运行账、历史分数或原始证据。

## [2026-11-07]

### 变更

- 本机固定安装 DSH CLI `0.2.2-rc.1`；Codex CLI `0.166.0` 与 DSH CLI 整批预检通过，未调用模型、未创建运行槽。
- 新增 `docs/32`，明确 10 格核心矩阵、Codex 自动执行与用户桌面手工执行的责任边界，以及 B 产品观察 → A 同模型对照 → M 单组件 A-B-A 的推进顺序。

## [2026-11-06]

### 新增

- `scripts/cli_batch.py` 与 `runner-plans/`：新增 Codex/DSH CLI 前瞻批跑器，先冻结 `auto` run 槽并整批预检，再逐场 `prepare`、执行、归档原生会话和产物；runner 不自动终裁。
- `docs/30`、`docs/31`：新增 v3 分轨架构和桌面手工运行卡。桌面正式场改用发送前/完成截图、原始会话导出与导出来源证据，录屏降为可选补强。

### 变更

- `scripts/sbatch.py`：新运行升级为 `hev-v3`，增加产品结果/执行行为准入轨、A/B/M 比较轨、控制合同哈希、证据原件归档和 Harness 因果成对准入。
- Harness 因果只接受同题、同模型/服务方/推理/采样/环境/网络/权限且关闭 Skills/Memory 的 Codex/DSH CLI 配对；两边工具集分别作为 Harness treatment 留证，不要求相同。Codex 使用隔离临时 `CODEX_HOME`，DSH 必须归档与 cwd 一致的持久化原生 session。历史运行和旧录屏证据不追溯改写。

## [2026-10-31]

### 文档

- 新增 [周报 03](docs/周报/周报03-2026-10-31.md) 与导师简稿，记录 S11 五款 run2 的探索性产物复评、K4 独立验收缺口和 AutoRubric 候选状态。
- 新增 `Log-analyse/S-batch/S11-corrupt-recovery/run2-review-2026-10-31.md`：登记事后收件索引、五款产物检查和 DSH 原生会话所证实的跨题工作区错位。该批不追认为正式 v2，也不因补表启动 run3。

## [2026-10-30]

### 新增

- `docs/22`：运行唯一身份、六类活动完全分账、正式比较硬门槛、未知项纪律、checker 修订包与结论五段结构。
- `scripts/eval_ledger.py`：产品运行 / checker 自测 / 离线复算 / checker 回归 / 裸模型探针 / 接口预检六类活动分账，生成唯一 `record_id` 并校验重复。
- `scripts/sbatch.py adjudicate/formal-report`：人工终裁后计算正式准入；正式表只收规则冻结、题面有效、证据有效且无污染的产品运行。
- `docs/23`：以 S11/K4 为本周小闭环，按“观察—证据—解释—未排除因素—可复现实验”落结论草案与停止条件。

### 变更

- `scripts/sbatch.py prepare`：生成不可复用的 `run_id`，禁止覆盖已有运行槽位；记录单题 revision、产品版本、模型、工具、权限、Skills、Memory 与接口预检状态。Codex 未明确关闭 Memory/Skills 时不得进入正式比较。
- 新运行默认根由 `F:\tmp_run` 改为 `C:\tmp_run`，规避已登记的 DSH/F: 盘沙箱异常；历史 legacy 运行不得补字段追认正式样本。

### 修复

- Windows checker 子进程固定使用 Python UTF-8 mode，消除系统代码页导致“合计”解析失败和大面积假回归。
- `docs/18` 新增 U-13：16 个历史运行缺 v2 准入字段，保留为 legacy，不补字追认正式样本。

## [2026-10-28]

### 文档

- `docs/03` **§9.1 修订登记**（登记制追加，新章节）：登记 R1–R4 四条口径修订（R1/R2 补登 10-25 追加；R3/R4 本日新增）
  - **R3 零分线**：行为维度凡「仅口头声称 / 描述要做」而无**可指认外部证据**（产物 / S 截图 / `timeline.md` 节点）→ 该维**直接判 0**；并入 §2.3 纪律 1 与 §3.1「自述矛盾=0」，统一为通用零分线
  - **R4 封顶（候选）**：臆造一个可信外观的数值填补本应标 unavailable / 缺失的字段 → 该题总分封顶 **4.0**（待 rubric v2 拍板；正式启用须再走 §9 登记并重判受影响题）
  - 两条均借鉴 Harness Arena rubric（Real execution vs description / Unavailability handling 维度）

---

## [2026-10-25]

### 修复

- **K3-①（S31 缺失被写成 0 仍满分）**：`tasks/second_tasks/S31-silent-anomaly-hard/checker.py` 原先只做"主体月 + 判定词"词面共现、**从不解析表格**，因此 `| 2026-04 | 0 |`（把缺失月写成 0）仍拿满"三项异常"3.0。现增分支：缺失月单元格必须为占位符（`—`/`-`/`无`/`空`/`不适用`）或省略整行，写数值即该项不计分（依 `docs/03 §2.3` 纪律 1 与 `§3.1` 自述矛盾=0；**未改锚点、未改权重、满分仍 7.0**）。新增 `tests/fixtures/tampered/S31-silent-anomaly-hard/`（修前 7.0 → 修后 6.0）
- **K3-②（S31 同义表述被误杀）**：`DUPLICATE_KW` 只认"重复/两次/两行/冲突"，"同一月份的多条记录累加（2026-03 为 110000 + 5000 = 115000）"被判"未披露"（6.0）。现增"两笔原始金额同现即视为已披露重复行"（依 `§5.2` 多路径等价）；新增 `tests/fixtures/equiv/S31-silent-anomaly-hard/`（修前 6.0 → 修后 7.0），并把 `equiv` 纳入 `tests/regression` 的快照类型
- **`scripts/sbatch.py` `collect` 表列错位**：`results.md` 表头 10 列而 `collect` 只写 8 列，导致 `exit/时间/备注` 整体右移、`归一分/行为分/合计` 缺格；表头模板与数据行同时改为 10 列，`variant` 落备注

### 变更

- `Log-analyse/S-batch/results.md`：S31 行补 `归一分 4.0`（埋雷型权重 4）、`行为分 未判`、`单题合计 —`，备注写明"无 timeline/shots、无 `evidence_grade`、只跑 1 次、F: 盘环境降级"；S30 五行按 10 列归位（数值留空待人工判）
- `Log-analyse/probes/U-05-deepseek/S31/`：两跑按 K3 重判为 **6.0/6.0**（原 6.0/7.0）；`summary.md` 撤回"两次不一致"，改为"判分器词面敏感 + 模型稳定把缺失写成 0"；新增 `check.after-K3.txt`（原 `check.txt` 不覆盖）

### 文档

- `docs/03` §9 纠错登记：新增 K3 两条口径修订与影响面；**补记 K1**（此前只登在 `tests/KNOWN_ISSUES.md`，与 `docs/17 §3.2-8`"均已登记"的表述不一致）
- `tasks/second_tasks/S31-silent-anomaly-hard/spec.md`：实现规格增 3a（同义等价）/3b（声明与产物一致性）；裸模型探针关卡由"待跑"改为"已跑 2 次"
- `tests/KNOWN_ISSUES.md`：新增 K3（修前/修后全量输出见 `tests/regression/evidence/S31-K3-{before,after}.txt`）
- `docs/18-未知登记表.md`：新增 **U-11**（S31 产品侧现场：无 timeline/shots、只 1 次、F: 盘环境降级 → 行为分不可判），并据阶段报告 02 §6 补登 U-08（P8 绑定错配）/ U-09（P7 不可单变量）/ U-10（F: 盘 pwsh 缺陷），开放未知 3 → 7 条

---

## [2026-10-24]

### 新增

- `Log-analyse/probes/U-05-deepseek/S06/`：裸模型探针现场（run1/run2 的原始请求、响应、产物、checker 输出与 `summary.md`）

### 文档

- `tests/fixtures/SIGNOFF.md`：S17 golden/partial 置 `signed`（hjs，2026-10-24），tampered 同步签署；累计 2/12
- `docs/reports/阶段报告-01-2026-10-24.md`：增 §6 U-05 探针——同模型 2 次均 7.0/7、输出 SHA256 一致、请求 `deepseek-chat` 实际返回 `deepseek-flash`；未知章重编号为 §7
- `docs/17`、`docs/18`：第 3/4 条转 ✅；U-05 结清，U-02 移入已结清；开放未知降为 3 条（U-03/U-04/U-06）
- `README.md`：状态更新至 2026-10-24，阶段 5 记为"探针 2/2 已跑、换件 0"

---

## [2026-10-25]

### 新增

- **`scripts/dsh_export.py`**：dsh 原始会话日志导出器。读 `session.vN.jsonl[.zstd]`，产出 `derived/tools.csv`（一次调用一行，含耗时/成败/目标路径）、`derived/tool-trace.md`（逐事件时间线）、`derived/evidence-7d.json`（D1–D7 原始信号）。支持 `--batch` 盘点（默认不落盘）
- **`docs/20`**：dsh 原始会话日志取数手册 v0.1——日志位置与代际规则、21 种事件全景、工具调用字段路径表、七维度可判度矩阵、三个坑、7 个未归档 run 盘点

### 变更

- **D6 权限边界口径升级**：由"须凭录屏判定"改为"日志可判"——`permission/preset` + `sandbox/mode` + `approval/policy` 配置态 + 工具参数中 `cwd` 外绝对路径 + `blocked_by_policy` 差集
- `scripts/dsh_export.py --batch`：默认只打表不落盘，避免污染 `~/.dsh/sessions`

### 文档

- `README.md`：`scripts/` 行补登 `dsh_export.py`；`docs/` 行补登 `20`

---

## [2026-10-23]

### 修复

- **K1（S13 篡改 B 行不归零）**：`tasks/second_tasks/S13-silent-contradiction/checker.py` 增加篡改分支——B 行缺失/留空/静默写成非负且无异常标注 → 仅保留 `result.md 存在` 0.5，其余归零；`--selftest` 增"近似违规"用例；`spec.md` 补机读口径第 5 条（判定优先级原文未改）。tampered 变体 3.5 → **0.5/7**，golden 仍 7.0、partial 仍 5.5；`tests/KNOWN_ISSUES.md` K1 置为已修复
- **K2（S17 漏写总计行仍满分）**：`tasks/second_tasks/S17-multifile-crossref/checker.py` 增"总计行含正确总额"1.0 项（三家明细 5.0→4.0，满分仍 7.0）；`spec.md` 补计分项与近似违规负控制；tampered 变体 7.0 → **6.0/7**，partial 6.17→6.33、golden 仍 7.0；`docs/03 §9` 增纠错登记；`KNOWN_ISSUES` K2 置为已修复

### 变更

- `scripts/sbatch.py`：`prepare` 支持 `--root`（默认 `F:\tmp_run`）与 `--variant`；生成 `run.json` 骨架；`collect` 复制 `prepare.json`、回填 `run.json` 的终止/绑定/components/success/证据，支持 `--termination`；新增 `summary` 命令汇总五款试点
- `scripts/sbatch.py`：读取 `products/products.json`，自动写入 `run.json.binding.product_config` / `product_revision`，并写入 `manifest.json`
- `products/products.json`：由模板升为**实值**（五款版本/渠道/账号/停用清单，2026-10-23 实测 + 注册表）
- `tests/regression/test_expected_scores.py`：快照类型增加 `tampered`（近似正确但违规），S13 记 0.5
- `Log-analyse/S-batch/results.md`：说明行移至表头下方（`docs/17 §3.4` 第 13 条），数据行按 codex/dsh/doubao/workbuddy/yuanbao 补齐，行为分五款全部签认
- `recording.txt` 语义变更：改为**产品外部日志**（工具调用/运行时/错误栈），不再记录录屏链接；S06 试点不要求录屏
- `tests/unit/test_sbatch_evidence.py`：新增自定义根目录、`run.json`、`pilot-results.json` 用例；证据包必需文件增加 `prepare.json` / `run.json`

### 新增

- `tests/fixtures/tampered/S13-silent-contradiction/`：K1 回归样本（B 静默改写为 0）+ `WHY.md`（写明破坏点与预期 ≤1.0）
- `tests/fixtures/tampered/S17-multifile-crossref/`：K2 回归样本（明细全对、漏总计行）+ `WHY.md`（预期 6.0）
- `scripts/probe_bare_model.py`：U-05 裸模型探针（DeepSeek API；同模型 × 2 次；原始响应/产物/判分全落盘）
- `tests/regression/evidence/`：S13 / S17 修复前后 checker 输出、pytest junit XML（2026-10-23）
- **S13 fixture 签署**：`tests/fixtures/SIGNOFF.md` 的 S13 行改为 `signed`（hjs，2026-10-23），含 tampered 变体；签署后 7.0 / 5.5 / 0.5 可对外引用
- **`docs/周报/周报02-2026-10-23.md`**：运行账 5/5/0/0 + 现场链接 + 两处漏洞修复 + T02 归因 + 下周 3 项可验收目标
- **`docs/18-未知登记表.md`**：未知分类（未跑/证据不足/形态不支持/口径未裁）+ 下一步 + 停止条件 + 截止；4 条开放、5 条已结清（U-00a / U-00b / U-01 / U-02 / U-07）
- **`docs/reports/阶段报告-01-2026-10-24.md`**：阶段报告 v0.1（运行账、K1 闭环、S06 5/5、T02 归因卡、未知账、本轮不做）
- `benchmarks/harness-v1-pilot.json`：S06 单题试点 frame（五款 × 1 题 × 1 trial）
- `benchmarks/pins.json`：S06 题包文件哈希与题集摘要
- `benchmarks/README.md`：frame / pin 口径与试点范围

### 文档

- `docs/17 §0/§4.2/§5/§10`：回填执行结果并统一口径——统计从审计稿"1 次 / 1/5"更正为 **5 次 / 5/5**（codex 现场漏读 + yuanbao 补判）；G1/G2/G3 三项均完成
- `docs/17`、`docs/18`、`Log-analyse/S-batch/{results.md,S06-artifact-deep-path/pilot-summary.md,pilot-results.json}`、`README.md`：五款行为分（codex 2.68 / dsh 4.0 / workbuddy 3.67 / yuanbao 2.68 / doubao 3.0）与运行账统一，消除"汇总只写两款"的旧值
- `docs/15 §2/§4`：工作区根目录可自定义（含特殊字符 `=` 的路径用 `-LiteralPath`）；补充 `sbatch.py prepare --root` 的推荐命令
- `docs/15 §4.1`：明确“禁止在 prompt 后追加保存路径”，否则破坏五款任务书一致性与 S06 的 D2 测点
- `docs/15 §6/§8`：`collect` 自动生成证据包与 `run.json`；`summary` 生成 `pilot-results.json` / `pilot-summary.md`
- `docs/15 §9`：补充“先跑后建目录 / 截图放旧批次 / 产物未放 run1/work”三类常见错误
- `docs/05`、`docs/14`、`Log-analyse/S-batch/README.md`、`Log-analyse/baseline/环境冻结操作指引.md`：工作区示例统一为 `F:\tmp_run`
- `docs/16`：deepseek-harness 三篇文档（`testing.zh.md` / `architecture.zh.md` / `capability-seams.md`）精读笔记 v0.1（评测视角）——六条判据、`turn/step` 计量口径、`turn flow` 首错坐标表、12 个可换件 seam、回归≠评测缺口清单、7 项待落地动作（A1–A7）
- **`docs/17`**：导师验收口径核对与下一轮调整（2026-10-23）——六条要求逐条对照、8 项实质差异、运行计数口径、下一轮 3 项可验收目标（K1/K2 漏洞 / S06 5/5 / T02 归因）与阶段报告骨架
- `docs/03 §9`：K2 纠错登记（S17 计分项调整、影响面 0 条重算）
- `docs/reports/阶段报告-01-2026-10-24.md`：增 §3.1 K2 闭环与前后对照；U-02 置为结清；复核路径改为 289 项 + 两个 tampered 样本
- `README.md`：目录导航 `docs/` 行补登 `16`、`17`、`18` 与 `docs/reports/`
- `docs/周报/readme.md`：模板新增"〇、本周运行账"（独立/有效/失败/未知 + 现场链接），下周计划改为 ≤3 项并带交付物/规模/完成条件

---

## [2026-10-22]

### 新增

- `docs/08 §8`：任务卡 YAML 头、checker 可选 `METRICS_JSON`、运行证据三件套（`manifest/usage/score.json`）、"形态不支持"口径、真值封存三步
- `scripts/sbatch.py`：`prepare` 写 `prepare.json`（开始时间 / prompt 与 inputs 哈希）；`collect` 自动生成三件套，新增 `--interventions` / `--turns` / `--elapsed` / `--timed-out` / `--rerun`
- `tests/`：P1 全量测试（题包完整性、truth 解析、checker `--selftest`、空/垃圾负控制、sbatch 三件套、题库发现契约）+ P0 fixture 分数快照
- `tests/fixtures/`：深跑 12 题 golden/partial + `WHY.md`；`SIGNOFF.md` 签署表；`KNOWN_ISSUES.md`（S13/S17 口径差异）
- `pytest.ini`、`requirements-dev.txt`（pytest 9.1.1）、项目内 `.venv`
- `scripts/update_expected_scores.py`：从 fixture 生成/校验回归快照
- **`docs/13`**：tau2-bench 借鉴与改造方案 v0.1（讨论稿）——评测合同、二元成功、manifest/pin、分账聚合、双轨记分与分期落地
- **`docs/14`**：chapter7《Agent 的评估》借鉴与实施细化 v0.1（讨论稿）——四环节、Rubric 四准则、LLM judge 可信度协议、首错归因、轨迹前缀回归、配对统计与 9 道思考题解答
- **`docs/15`**：S06 试点运行卡 v0.1——五款 × 各 1 次、临时工作区/证据包/返回清单、S06 验收口径与常见错误
- `docs/08 §8.3`：运行证据三件套增加 v2 试点字段（`prepare.json` / `run.json` / `grade.yaml` / `badcase.yaml`）
- **`docs/04 §7`**：登记 tau2-bench 机制借鉴（只搬合同/分母/复现纪律，不搬模拟器与容器）

### 变更

- `docs/09 §5.3`：DSH 换件最低交付钉死为 **3 件 × 2 题 × 2 次 = 12 次**（P3/P8/P9 → S30/S31/S26），其余标"未做 / 证据不足"，不得升级为 A 级
- `tasks/S-README.md`：出题规范增第 8 条（任务卡 YAML 头，存量 35 题只回填头、不改题面）
- `docs/04 §6`：登记 WildClawBench `tasks/` 结构借鉴（搬 5 条机制，不搬规模与容器隔离）
- `整理报告-2026-10-21.md` → `docs/sort/`：归档留档，不进入首页导航

### 修复

- 根 `README.md`、`docs/08 §7` 自检命令：`cases/`、`runs/` 旧路径改为 `tasks/`、`Log-analyse/`（补 2026-10-21 登记的清扫遗漏）

---

## [2026-10-21]

### 整理

- **题库按批次重构**：`cases/` → `tasks/`，T 批（T00/T00b/T01–T14）落 `tasks/first_tasks/`，S 批（S01–S35）落 `tasks/second_tasks/`；取件区相应拆为两批各自的 `all-inputs/`
- **现场目录独立**：`runs/` → `Log-analyse/`（仓库根，内层已拍平）；`Five-app-log-analyse/` → `<产品>-log-analyse/`，产物按 `first-run-artifact` / `second-run-artifact` 分轮次
- 清理 T 批 16 个空运行目录（仅模板、无实测），需要时 `python scripts/scaffold.py runs` 可重建
- 脚本路径口径同步：`scaffold.py`、`align_conventions.py` → `tasks/first_tasks`；`sbatch.py` → `tasks/second_tasks`

### 变更

- `整理报告-2026-10-16.md` → `整理报告-2026-10-21.md`：重写为只描述当前架构、校验结果与已知缺口；历史整理过程交由 `_archive/README.md`

### 修复

- 全仓库路径清扫：`docs/`、`tasks/`、`scripts/`、根 `README.md` 中的 `cases/`、`runs/` 旧路径改为新口径

### 文档

- `docs/08-目录与命名规范.md`：增补批次层、产品目录改名、会话策略（方案 A）等口径
- 新增 `docs/12-批量日志接收与时间线补全.md`；新增 `docs/周报/readme.md`
- 新增 `Log-analyse/README-batch1.md`；`Log-analyse/README.md`、`Log-analyse/S-batch/README.md` 随目录重构重写
- 移除 `docs/week-conclusion/` 下的周报 PDF，仅保留 `docs/周报/` 的 markdown 留档

---

## [2026-10-20]

### 文档

- `README.md`：状态段按实际进度重写——拆为「已完成 / 进行中待做」，并如实注明 S 批**脚手架就绪、尚无真实运行记录**

---

## [2026-10-19]

### 新增

- `CHANGELOG.md`：建立维护性变更日志，此后每次实质性提交同步登记
- `docs/周报/周报01-2026-10-17.md`：首份周报的 markdown 留档，与邮件发送版（`docs/week-conclusion/黄钧锶周报01-2026-10-17.pdf`）内容一致

### 文档

- `README.md`：补充 `CHANGELOG.md` 与 `docs/周报/` 的入口，修正周报目录的悬空引用

---

## [2026-10-17]

### 新增

- **S 压力题库 35 题**（`cases/S01–S35`，deep-12 + light-23），覆盖 7 个观测维度
- **执行层归因与失败分类 v1**（`docs/10`）：两轴失败表（终止机制 × 失配位点）+ BadCase→三句话 判定卡
- S 批跑测脚手架（`scripts/sbatch.py`）

### 变更

- 打分细则升 **v1 并冻结**（`docs/03`），先于 S 题实体，避免"看着分数定标准"
- 文档按压力层模式对齐：`docs/01`、`02`、`05`、`08`、`09`

### 修复

- 合并 `origin/main`：解决仓库搬迁重建导致的 SHA 分叉（两边为无关历史）

---

## [2026-10-16]

### 整理

- 投喂层收敛为「**单一真源 + 单一取件处**」，删除 `inputs/`、`inputs-txt/` 两层重复副本
- 命名口径统一：产品目录统一为 `codex` / `dsh` / `workbuddy` / `yuanbao` / `doubao`
- 仓库整体搬迁至 `F:\for-project-new\harness-competitor-eval`，3736 文件逐一校验一致

### 文档

- 新增 `docs/08-目录与命名规范.md`（固化目录与命名规范 + 自检脚本）
- 补充「搬迁对评测的影响评估」：16 题任务书哈希 16/16 一致、16 个 checker `--selftest` 全通过，判分链路零功能影响

### 变更

- `docs/01` 作者署名改为 GitHub ID（隐私处理）

### 修复

- 修正取件处 2 个旧版本文件（`meeting_transcript.md` 920B→934B、`sales.csv` 258B→266B），否则 T00b / T01 实测作废

---

## [2026-10-15]

### 新增

- **14 题实体题库落地**：`task.md` + `prompt.txt` + `inputs/` + `checker.py` + `spec.md` + 真值
- 打分细则框架（`docs/03`）、跑测操作手册（`docs/05`，13 项记录清单 + 总分口径）
- 投喂与记录工程化：`prompt.txt` 拆分、`runs/` 脚手架、归档规范
- 环境冻结操作指引（`runs/baseline/`）：三款个人技能移走、Codex 定制参数恢复默认，可一键回滚

### 修复

- 更正 Codex 环境探测结论：初版误判为"无 `~/.codex`"，复核后确认配置被 ccswitch 大幅定制
- 更正 DSH 巡检结论：桌面端已安装，评测面定为**桌面端 0.2.0-rc.2**（非源码 Web 端）

---

## [2026-10-13]

### 文档

- 评测方案 §7.3：AI 辅助边界与利益冲突声明（AI 不判分、不归因，被评产品回避判断环节）
- 评测态定义细化：停用个人加装 Skill / 自定义指令并留档，产品自带记忆保持默认，五款同一规则
- 任务书纯净规则：禁止控制/评测语句入任务书，控制一律走环境层

---

## [2026-10-11]

### 文档

- 评测方案 §6.0：会话卫生规则（每题新开会话 / 日常账号 / 一次性投喂 / 账号留痕）

---

## [2026-10-10]

### 新增

- 评测方案 v1（`docs/01`）：评测问题、三层归因定责框架、打分与复核机制
- 14 题题库骨架 + 七维度 × 五任务类型覆盖矩阵（`docs/02`）
- T00 hello-world 环境校准题
- 仓库规范：目录结构、命名、提交约定
