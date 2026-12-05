# tests/ · 评测系统自身的测试

> 测的是**尺子**，不是产品。产品表现记录在 `Log-analyse/`，不进入这里。

## 一键运行

```powershell
.\.venv\Scripts\python.exe -m pytest
```

首次在新机器上：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

## 目录

| 路径 | 作用 |
|---|---|
| `unit/` | 单题级断言：题包完整性、truth 可解析、checker `--selftest`、负控制（空→0 / 垃圾<满分）、逐项契约（`test_rubric_contract.py`）、sbatch 三件套字段 |
| `integration/` | 题库发现契约：批次目录、题号唯一、新增题自动纳入 |
| `regression/` | P0 fixture 分数快照：`expected_scores.json` 锁总分，`expected_items.json` 锁逐项分 |
| `rubric-maps/` | spec 锚点 → checker 逐项名称的映射；标注每个检查项的可变红反例或已知缺口 |
| `fixtures/golden/<题号>/` | 人工签署的"应得满分"产物 |
| `fixtures/partial/<题号>/` | 故意做坏一条的产物，期望分写进快照 |
| `fixtures/{tampered,equiv,wrongids,badencoding,omission,fabricated,wrongheader,wrongvalues,stray,nosection}/<题号>/` | 回归反例：近似违规、同义等价、错 id、编码损坏、事实遗漏、编造 id、表头缺失、数值错位、串行/越界、章节缺失；期望分写进快照 |

## 三级覆盖

| 级别 | 范围 | 内容 |
|---|---|---|
| P1 | 自动扫描 `tasks/` 全部题目录 | 题包 / truth / selftest / 负控制 |
| P0 | 深跑 12 题 | golden + partial + 分数快照 |
| P2 | 其余轻跑题 | 逐步补 partial fixture |

新增题目会自动进入 P1；没有 fixture 的题在 P0 阶段 `skip`，并计入覆盖率。

## fixture 编写规则

- **golden 不来自产品运行结果**：按 `prompt.txt` 的要求 + `truth.json` 的事实构造；checker 只用来验证，不用来倒推内容
- 每个 fixture 目录必须有一份 `WHY.md`：说明满足哪些完成条件、对应 `spec.md` 哪条锚点
- partial 必须**只破坏一个条件**，并在 `WHY.md` 写明期望丢多少分
- 签署状态见 `fixtures/SIGNOFF.md`；`draft` 可用于开发期回归，`signed` 才可用于对外报告引用
- 现有口径差异见 [`KNOWN_ISSUES.md`](KNOWN_ISSUES.md)（fixture 校准发现，修复前不得当作已验证结论）

## 元测试门禁（新题 / 改 checker 必过）

1. `rubric-maps/<题>.json` 把 spec 的**产物锚点**映射到 checker 的逐项名称；行为锚点标 `kind: behavior`、`evidence: human`，由人工签署，不用 checker 冒充。
2. `regression/expected_items.json` 记录每个 fixture 的**逐项分数**。只锁总分不算通过：权重重新分配但总分不变时，必须在这里变红。
3. 每个检查项必须声明 `red_cases`（能让它变红的 fixture 或负控制）；没有反例的写入 `gaps` 并说明原因，不得静默跳过。
4. `pytest tests/unit/test_rubric_contract.py` 必须通过：新增检查项会因“未映射 / 未登记反例”变红。
5. 当前进度：S06、S11、S13、S17、S31 已建映射（5/12），其余 7 题登记在 `rubric-maps/_pending.json`。**新增 P0 题若不建映射、也不登记 pending，测试直接变红**；不得以历史未建映射为由跳过门禁。

## 失败怎么读

- **红 = 尺子变了**，不是产品变了：先查 `git diff` 是否动了 checker / truth / prompt
- **总分绿但逐项红** = 权重漂移或检查项增删；先看 item 名称与权重，再决定是改实现还是登记改口径
- **锚点测试红** = spec 与 checker 脱节；不要只改映射去迁就实现，先判断是实现漏检还是锚点写了实现做不到的事
- 如果是有意改口径：重跑后同时更新 `expected_scores.json` 与 `expected_items.json`，让分数变化出现在 diff 里
