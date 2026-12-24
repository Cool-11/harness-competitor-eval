"""2026-12-25 tool-fs 预注册比较器。输入按臂身份排列，非实际发射顺序。"""
from decimal import Decimal


def classify(repeats: list[list[float | int | None]]) -> str:
    """两组 [A1, B, A2] 原分。无效、缺账或未跑的臂必须传 None。"""
    if len(repeats) != 2 or any(len(row) != 3 for row in repeats):
        return "incomplete"
    if any(type(x) not in (int, float) or not 0 <= x <= 7 for row in repeats for x in row):
        return "incomplete"
    if any(row[0] != 7 for row in repeats):
        return "baseline_stop"
    differences = [Decimal(str(a)) - Decimal(str(b))
                   for a1, b, a2 in repeats for a in (a1, a2)]
    return "reversal" if min(differences) >= 3 else "negative"
