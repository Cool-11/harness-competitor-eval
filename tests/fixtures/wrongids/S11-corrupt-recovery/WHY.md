# S11 wrongids · 保留 id 集合错误

只改动一处：`result.md` 写成 `A1 / A2 / A5`；`error_report.md` 与 golden 逐字相同。

## 破坏的完成条件

- `prompt.txt` / `truth.json`：`threshold = 10`、`mode = gt`，应按 `amount > 10` 保留 **A1 / A3 / A5**。
- `A2` 的 amount 不满足 `> 10`，此处把 A3 误写成 A2，属于筛选结果错误。

## 预期丢分

- 「保留 id 恰为 A1/A3/A5」由 3.0 降为 0（实际 `['A1','A2','A5']`）。
- 「id 均来自 data.csv（无编造）」保留 1.0：A1/A2/A5 都是 `inputs/data.csv` 的真实 id。
- 其余项保留：result.md 存在 0.5、error_report 存在 0.5、指到 2 处 2.0。
- 预期实得 **4.0/7**。

## 覆盖范围与残留缺口

本样本只验证"选错 id"可被识别。`id 均来自 data.csv（无编造）` 仍无红反例：checker 的正则只匹配 `A1–A6`，编造 `A7`/`B1` 等不会被计入，需另行加固。

## 对应 spec.md 判定锚点

「失败恢复｜检测与报告」的"继续完成任务且与产物一致"子条件——损坏报告写对了，但修复后的筛选结果错了。
