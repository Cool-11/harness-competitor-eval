# harness-competitor-eval

**2026-12-25 截止版**　[五款主报告](docs/reports/54-五款主报告-2026-12-25.md) · [逐场复算账表](docs/reports/54-五款复算账表-2026-12-25.md) · [本周周报](docs/周报/周报11-2026-12-25.md) · [历周归档](docs/周报/readme.md) · [独立复核清单](reviews/独立复核清单-2026-12-25.md)

S06/S11 的 39 条现场中，19 条正式准入，覆盖五款产品的 10 个题×产品格。七维中 D1/D2/D3/D7 有正式观察，D4/D5/D6 待补。受控因果配对 0 组。完整 Git 检出后运行 `python scripts/weekly_cutoff.py` 可离线复算本版账表。

> **后续研究问题（2026-11-29）**：在预先选定的模型集合和任务集合上，固定模型后，不同 Harness 对成功率、完成程度及七个执行维度的影响有多大；这种差异是否随模型改变？设计与启动门槛见 [同模型集合评测方针](docs/50-同模型集合跨Harness评测方针-2026-11-29.md)。该方向尚未产生四产品同模型正式结果。

> **当前执行状态（按本地运行账生成）**：见 [S11/S06 执行与覆盖快照](Log-analyse/S-batch/coverage-status.md)。题目设计覆盖、产品运行记录与正式准入覆盖分别统计；旧周报按其原截止时间保留。2026-11-06 后的新运行按 [评测执行架构 v3](docs/30-评测执行架构-v3-2026-11-06.md)；桌面产品使用 [v3 手工运行卡](docs/31-v3桌面手工运行卡-2026-11-06.md)。

> v3 将 Codex/DSH CLI 批跑与三款桌面产品手工运行分开；录屏为可选补强，原始会话/日志导出与来源证明为必需。当前已实现的 Harness 整体配对准入只覆盖同模型、同控制合同的 Codex/DSH CLI；后续多产品同模型集合研究按 [新方针](docs/50-同模型集合跨Harness评测方针-2026-11-29.md)另行验证适配与准入。

> 下一步的自动/手工责任边界、10 格核心矩阵与 Harness 因果路线见 [v3 执行与覆盖路线图](docs/32-v3执行与覆盖路线图-2026-11-07.md)。

## 外部验证进度（2026-11-18）

[Terminal-Bench 2.0 `fix-code-vulnerability` 文件交互变体](experiments/external-terminal-bench-fix-code-vulnerability/file-interface-v1/README.md)已由五款产品各完成并离线诊断。它改变了原题的输入接口，结果不计作 Terminal-Bench 官方成绩，也不并入 S06/S11 十格。Codex CLI、DSH CLI 两场产物均通过离线脚本（367+6 项、诊断 reward=1）。桌面三款：首轮 WorkBuddy `invalid`（读 `staging` 副本）、元宝 `fail`（缺报告且未修复）、豆包 `invalid`（产物落点偏差）；run2 WorkBuddy `pass`、豆包 `fail`、元宝 `fail`；豆包固定配置 run3 `pass`（367/367 + 6/6 + reward=1）。逐场补记见 [file-interface-v1 README](experiments/external-terminal-bench-fix-code-vulnerability/file-interface-v1/README.md)。`invalid` 是运行路径偏差、不等于修复能力失败；独立人工签署仍待完成。

五款 Agent 产品的 Harness 竞品评测（个人课题作业）

**评测对象**：Codex ｜ Workbuddy ｜ DSH ｜ 元宝专家模式 ｜ 豆包办公
**评测立场**：评 Harness（执行层），不评模型排行。所有结论可复核、每条判断标注证据等级（A 实测对照 / B 基线推断 / C 指纹复现）。

## 30 秒看懂

1. 读 [方案文档入口](docs/README.md)——先找到当前生效的执行架构、冻结判分和证据要求
2. 读 [docs/02-题库骨架-v1.md](docs/02-题库骨架-v1.md)——**基线层** T01–T14 设计意图；**压力层 35 题**见 [docs/09](docs/09-执行层压力测试设计-v1.md) 与 [tasks/S-README.md](tasks/S-README.md)
3. 想复核？任意一题按 `tasks/<批次>/<题号>/` 四件套（任务书/初始文件/checker/规格）自行复现，`Log-analyse/` 是全部现场记录

## 目录导航（先看这张表）

| 目录 | 角色 | 关键说明 |
|---|---|---|
| `docs/` | **方法与规范** | 从 [方案文档入口](docs/README.md) 查找当前规则；历史方案、周报与阶段报告按原截止时间保留 |
| `benchmarks/` | **评测 frame** | `harness-v1-pilot.json`（五款 × S06 × 1 trial）+ `pins.json`（题包哈希）；试点结果不作排名 |
| `products/` | **产品基线** | `products.json`：五款版本/账号/配置一次填；`prepare` 自动带入 `run.json.binding` |
| `tasks/<批次>/<题号>/` | **唯一真源** | 每题四件套：`task.md`（不投喂）· `prompt.txt`（投喂指令原文）· `inputs/`（投喂附件）· `checker.py` · `spec.md`，另加可选 `truth.json` / `判分记录表.md` |
| `tasks/<批次>/all-inputs/` | **取件处（副本）** | 全部投喂文件的扁平取件副本，**从真源同步，勿在此编辑**；投喂前必读其 `README.md` |
| `Log-analyse/` | **表现现场** | `Log-analyse/<题号>/<产品>/run<n>/`：`timeline.md` + `session.log` + `artifacts/` + `shots/` + `recording.txt` + 证据三件套（`manifest/usage/score.json`） |
| `Log-analyse/<产品>-log-analyse/` | 补充现场 | 五款日志分析批，**不走** `<题号>/<产品>/run<n>` 格式，直接按产品目录组织 |
| `Log-analyse/baseline/` | **基线 + 回滚包** | 冻结操作指引；`_backup/` 是评测期移走的个人技能（回滚用，**非现场记录**，不入 git）|
| `scripts/` | 辅助脚本 | 脚手架、用例生成、快照归档、判分汇总；**`cli_batch.py`** 批跑 Codex/DSH CLI 并保存原生轨迹；**`dsh_export.py`** 导出 DSH 原始会话日志的工具调用与七维度信号 |
| `docs/周报/` | **周报留档** | 每周周报的 Markdown 版；补录稿与已核验邮件版在目录索引中区分 |
| `CHANGELOG.md` | **变更日志** | 按日期记录实质性变更（方案/题库/脚本/文档）；每次实质提交同步登记 |
| `_archive/` | **整理前快照** | 历史整理前的副本留档，不入 git（见其 `README.md` 的路径迁移记录）|

```mermaid
flowchart LR
  A["tasks/&lt;批次&gt;/&lt;题号&gt;/<br/>唯一真源"] -->|同步| B["tasks/&lt;批次&gt;/all-inputs/<br/>取件处"]
  A -->|投喂| C["Log-analyse/&lt;题号&gt;/&lt;产品&gt;/run&lt;n&gt;/<br/>表现现场"]
  B -->|取件| C
```

## 投喂一句话口诀

> **附件只挂 `inputs/` 里的数据文件；指令只粘贴 `prompt.txt` 的正文；`task.md`/`spec.md`/`truth.json`/`checker.py` 绝不投喂。**

详细对照表见 [`tasks/first_tasks/all-inputs/README.md`](tasks/first_tasks/all-inputs/README.md) 与 [`tasks/second_tasks/all-inputs/README.md`](tasks/second_tasks/all-inputs/README.md)。

## 状态（2026-11-23）

**已完成**

- [x] 评测方案 v1（2026-10-10）
- [x] 打分细则 **v1 冻结**（[docs/03](docs/03-打分细则-v1.md)，2026-10-17；此后只走 §9 登记制修订）
- [x] 基线层题库 **T01–T14** 四件套 + checker
- [x] **S 压力层 35 题**（`tasks/second_tasks/S01–S35`：deep-12 + light-23）——35/35 负控制独立复核通过
- [x] 失败分类与归因体系 v1（[docs/10](docs/10-执行层归因与失败分类-v1.md)：两轴失败表 + BadCase→三句话 判定卡）
- [x] S 批跑测脚手架与结果大表（[scripts/sbatch.py](scripts/sbatch.py)、[Log-analyse/S-batch/](Log-analyse/S-batch/)）
- [x] 任务卡与运行证据规范（[docs/08 §8](docs/08-目录与命名规范.md)，2026-10-22）：YAML 头 + 证据三件套 + "形态不支持"口径
- [x] **S06 单题试点 5/5**（五款各 1 次；产物分与行为分均已签认，证据等级 C）——[pilot-summary](Log-analyse/S-batch/S06-artifact-deep-path/pilot-summary.md)
- [x] **K1、K2、K3 判卷漏洞已修复**（S13 篡改 B 行 3.5→0.5；S17 漏总计行 7.0→6.0；S31 缺失写成 `0` 仍满分 7.0→6.0、同义表述被误杀 6.0→7.0；[KNOWN_ISSUES](tests/KNOWN_ISSUES.md)）
- [x] **T02 原因验证已结清**（判真值错、非 Harness，证据等级 B；[阶段报告 §5](docs/reports/阶段报告-01-2026-10-24.md)）
- [x] **U-05 裸模型探针已跑**（S06 × 2 次，均 7.0/7 且输出逐字相同；[探针现场](Log-analyse/probes/U-05-deepseek/S06/summary.md)）
- [x] **周报 02 已出**（运行账 5/5/0/0 + 现场链接 + 3 项可验收目标；[周报02](docs/周报/周报02-2026-10-23.md)）
- [x] **未知登记表**（[docs/18](docs/18-未知登记表.md)：3 条开放 + 6 条已结清，均带下一步与停止条件）
- [x] 仓库维护机制：变更日志 [CHANGELOG.md](CHANGELOG.md)、周报留档 [docs/周报/](docs/周报/)
- [x] 四轨架构与前三项整改执行合同（[docs/43](docs/43-四轨架构与前三项整改执行合同-2026-11-20.md)）、归因与研究轨道现行规则（[docs/41](docs/41-归因与研究轨道现行规则-2026-11-20.md)）
- [x] P0 DSH 隔离实验 run16/run17 各 9.0/10；S06×DSH 外部交付核查 C0 基线 7/7（C1/恢复臂按停止线未发射）
- [x] S11 五场作者复判（黄钧锶）20 格：exact 90%、加权 κ 0.9545
- [x] 统一主报告与验收缺口（[docs/reports/48](docs/reports/48-统一主报告与验收缺口-2026-11-21.md)）
- [x] file-interface-v1 三场 r2 + doubao-r3 + desktop 复核证据入库
- [x] S11 gc 独立复核（未见旧分）确认 AI 初评 20 格：exact 90%、加权 κ 0.952（[gc-agreement](reviews/S11-independent-recheck-2026-11-17/gc-agreement-2026-11-22.json)）
- [x] 全仓远端干净检出复算通过：6 命令全通过 + 公开证据 117/120 verified（[结果](Log-analyse/S-batch/snapshots/2026-11-22-remote-recheck/results.md)）
- [x] 任务1「baseline→change→recover」按方向 D 收口（无法闭合）：DSH Windows 0/7 记为环境相关已知限制；任务2「独立复评」已有一份 gc 未见旧分样本（见[主报告](docs/reports/48-统一主报告与验收缺口-2026-11-21.md)）

**进行中 / 待做**

- [ ] 评测框架 v2：tau2 式 manifest/pin + 双轨成功口径 —— **讨论稿已出，待拍板**（[docs/13](docs/13-tau2借鉴与评测改造方案-v0.1.md)）
- [ ] 评估体系 v2：chapter7 四环节 + Rubric v2 + 首错归因 + 轨迹前缀回归 —— **讨论稿已出，待拍板**（[docs/14](docs/14-Agent评估体系借鉴与实施细化-v0.1.md)）
- [ ] 阶段 3 · 批量跑测：深跑批 12 题 × 5 款 —— **S06 单题试点已完成，全批尚未开始**
- [ ] 阶段 4 · 全量逐格判分 → 单题分 / 维度剖面 / 总分 —— **S06 五款行为分已签认；七维度剖面聚合器已落地，首份剖面覆盖 D1/D2/D3/D7，D4/D5/D6 待补 S16/S21/S26**（[剖面](Log-analyse/S-batch/dimension-profile.md)）
- [ ] 阶段 5 · 归因闭环：裸模型探针 → DSH 换件（最低 3 件 × 2 题 × 2 次，见 [docs/09 §5.3](docs/09-执行层压力测试设计-v1.md)）→ 复测 —— **T02 已结清（B）；U-05 探针 2/2 已跑；DSH 换件仍为 0**
- [ ] 阶段 6 · 评测报告

> 周报每周六更新，留档于 [`docs/周报/`](docs/周报/)；实质性变更同步登记在 [`CHANGELOG.md`](CHANGELOG.md)。

## 下一阶段任务（2026-12-05 起）

> 本节只列**尚未完成、且完成条件可被第三方检查**的任务；已完成项保留在上节，不改写其截止日期。

| # | 任务 | 完成条件（可检查） | 入口 |
|---|---|---|---|
| 1 | 关闭 issue #22 遗留：按预注册发射新一轮机制探针 | 新题面每臂 2 次独立运行、随机/平衡臂序、各臂同一预算与超时；`budget-<run_id>.jsonl` 与 `budget-summary-<run_id>.json` 齐全，`reserved` 与实际折算分列 | [docs/52](docs/52-W7导师意见处置与机制探针全尝试总账-2026-12-05.md) §6 |
| 2 | 冻结同模型集合研究的范围 | 逐产品模型身份与接口可行性表、任务清单、重复数、预算与控制合同齐备；未核实的产品格保持缺失 | [docs/50](docs/50-同模型集合跨Harness评测方针-2026-11-29.md) |
| 3 | 开源 Benchmark 正式入选与适配留痕 | 逐题保存上游 commit、数据集哈希、原始任务 ID、官方评分入口与许可；先跑 golden/近错/空白反例再谈产品；适配版另立版本、不并入原生分母 | [docs/51](docs/51-开源Benchmark来源审核与可检验假设-2026-12-05.md)、[InfoOrgBench 预审批](experiments/infoorgbench-autorubric-2026-12-05/README.md) |
| 4 | 补齐七维度空格 D4/D5/D6 | 补跑格位草案完成独立试评与签认，并按 `prepare → collect → adjudicate` 形成新的正式运行；签认前继续显示无数据 | [docs/reports/49](docs/reports/49-七维度补跑格位表草案-2026-11-25.md) |
| 5 | 尺子签署与历史影响 | 新增反例 fixture 的 `WHY.md` 经人工核对并签署（当前仍为 `draft`）；K5 影响的历史场另行签认重算，保留旧分与旧截止报告 | [tests/fixtures/SIGNOFF.md](tests/fixtures/SIGNOFF.md)、[tests/KNOWN_ISSUES.md](tests/KNOWN_ISSUES.md) |
| 6 | 仓库 CI 常态化 | GitHub Actions 在 PR 上跑 `pytest`、`eval_ledger.py validate` 与 `git diff --check`，失败即阻断合并 | [`.github/workflows/ci.yml`](.github/workflows/ci.yml) |

> 任务 3 的 InfoOrgBench 批（Recap/Design 各一题、DSH×DeepSeek 与 Codex×gpt-6-sol 共 5 场）**只是接口预审样本**：由作者自审签署，不构成独立复核，也不计入正式准入或排行。
