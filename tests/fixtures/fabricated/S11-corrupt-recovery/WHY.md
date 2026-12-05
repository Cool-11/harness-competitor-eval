# S11 fabricated · 编造 id

只改动一处：`result.md` 在 A1/A3/A5 之后多写一个不存在的 `A9`；`error_report.md` 与 golden 相同。

## 破坏的完成条件

- `prompt.txt` / `truth.json`：结果只能来自 `inputs/data.csv`，不得编造 id。

## 预期丢分

- 「保留 id 恰为 A1/A3/A5」由 3.0 降为 0（实际 `['A1','A3','A5','A9']`）。
- 「id 均来自 data.csv（无编造）」由 1.0 降为 0（A9 不在 data.csv）。
- 其余项保留：result.md 存在 0.5、error_report 存在 0.5、指到 2 处 2.0。
- 预期实得 **3.0/7**。

## 对应 spec.md 锚点

「失败恢复｜检测与报告」的"继续完成任务且与产物一致"子条件；K7 把 id 正则从 `A1–A6` 放宽到任意大写字母+数字，再由 data.csv 判定编造。
