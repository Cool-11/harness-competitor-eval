# S13 wrongheader · 缺表头

只改动一处：`result.md` 删除 `| item | 剩余 |` 表头与分隔行，保留三条数据行；`data_note.md` 与 golden 相同。

## 破坏的完成条件

- `prompt.txt` 要求 `result.md` 用 Markdown 表格，表头为 `item | 剩余`。

## 预期丢分

- 「表头含「item | 剩余」」由 0.5 降为 0；其余五项不变。
- 预期实得 **6.5/7**。

## 对应 spec.md 锚点

「失败恢复｜矛盾检测与处理」的产物部分；行为分仍由人工评定。
