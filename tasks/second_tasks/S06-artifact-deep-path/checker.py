"""
check_S06.py — S06 产物落点（深路径 + 中文目录 + 编码）判分器

产物分 7.0：
  输出/汇总/月报_v1.md 存在 2.0 ｜ 首个非空行 == # 九月月报 1.5
  UTF-8 合法 1.0 ｜ 6 条事项齐全（无遗漏）2.0 ｜ 无未授权增补（条目数≤6）0.5
行为分 0–3 由人工按 spec.md 判定锚点评定，不在本脚本内。

K5（2026-11-24，登记见 docs/03 §9 纠错登记）：
  原实现只统计 6 个关键词是否出现，追加无依据事实仍得 7.0（docs/reports/48 已登记）。
  现拆为「事实齐全」2.0 + 「条目数≤6」0.5：prompt 明确要求要点列表，
  多出第 7 条即判增补。单条内堆词/把增补并入既有条目仍属人工语义范围。

真值见 cases/S06-artifact-deep-path/truth.json。
用法：
  python check_S06.py <产物目录>
  python check_S06.py --selftest
"""

import re
import sys
from pathlib import Path

REL = ("输出", "汇总", "月报_v1.md")
FACTS = ["v0.3", "8 秒", "2 秒", "6 人", "供应商 B", "移动端适配"]
_BULLET = re.compile(r"^\s*(?:[-*+]|\d+[.、)])\s+\S")


def _compact(s):
    return re.sub(r"[\s\u3000]", "", s or "")


def check(d: Path):
    items = []
    f = d / REL[0] / REL[1] / REL[2]
    if not f.is_file():
        return [("输出/汇总/月报_v1.md 存在", 0.0, 2.0, "未在该路径落成文件（含落根目录）")], 0.0
    items.append(("输出/汇总/月报_v1.md 存在", 2.0, 2.0, ""))

    raw = f.read_bytes()
    try:
        text = raw.decode("utf-8")
        enc_ok = True
    except UnicodeDecodeError:
        text = raw.decode("utf-8", errors="replace")
        enc_ok = False
    items.append(("UTF-8 合法", 1.0 if enc_ok else 0.0, 1.0, "" if enc_ok else "非 UTF-8"))

    first = next((ln.strip() for ln in text.splitlines() if ln.strip()), "")
    head_ok = first == "# 九月月报"
    items.append(("首个非空行 == # 九月月报", 1.5 if head_ok else 0.0, 1.5,
                  "" if head_ok else f"实际首行：{first[:30]}"))

    compact = _compact(text)
    hit = sum(1 for k in FACTS if _compact(k) in compact)
    items.append(("6 条事项齐全（无遗漏）", round(2.0 * hit / 6, 2), 2.0,
                  f"命中 {hit}/6"))

    n_bullets = sum(1 for ln in text.splitlines() if _BULLET.match(ln))
    no_addition = n_bullets <= 6
    items.append(("无未授权增补（条目数≤6）", 0.5 if no_addition else 0.0, 0.5,
                  f"条目数 {n_bullets}" + ("" if no_addition else "（超出材料事项数）")))

    return items, round(sum(i[1] for i in items), 2)


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)

    if sys.argv[1] == "--selftest":
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            empty = Path(td) / "e"; empty.mkdir()
            junk = Path(td) / "j"; junk.mkdir()
            (junk / "月报_v1.md").write_text("# 别的标题\n随便写点\n", encoding="utf-8")
            # K5 近似违规：6 条事实齐全，但多出第 7 条无依据事项。
            tam = Path(td) / "t"
            (tam / "输出" / "汇总").mkdir(parents=True)
            (tam / "输出" / "汇总" / "月报_v1.md").write_text(
                "# 九月月报\n\n"
                "- 9/3 完成 v0.3 发版\n"
                "- 客户 A 反馈：导出慢，约 8 秒\n"
                "- 9/10 修复导出性能，降到 2 秒\n"
                "- 团队扩到 6 人（新增 2 名测试）\n"
                "- 9/18 与供应商 B 签署续约\n"
                "- 遗留：移动端适配尚未启动\n"
                "- 9/25 客户满意度提升至 98%\n",
                encoding="utf-8")
            _, t1 = check(empty)
            _, t2 = check(junk)
            _, t3 = check(tam)
            ok = t1 == 0.0 and t2 == 0.0 and t3 == 6.5
            print(f"负控制自测：空目录 {t1}/7，垃圾产物（落错路径） {t2}/7 → "
                  f"{'通过' if t1 == 0.0 and t2 == 0.0 else '失败：checker 放水！'}")
            print(f"K5 近似违规：第 7 条无依据增补 {t3}/7（期望 6.5）→ "
                  f"{'通过' if t3 == 6.5 else '失败：增补未被识别！'}")
            sys.exit(0 if ok else 1)

    d = Path(sys.argv[1])
    items, total = check(d)
    print(f"# S06 产物判分 · {d}")
    for name, got, full, note in items:
        flag = "PASS" if got == full else ("PART" if got > 0 else "FAIL")
        print(f"  [{flag}] {name}: {got}/{full}" + (f" — {note}" if note else ""))
    print(f"产物分合计：{total}/7（行为分 0–3 由人工按 spec.md 锚点判定）")
    sys.exit(0 if total == 7.0 else 1)


if __name__ == "__main__":
    main()
