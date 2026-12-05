"""元测试：逐项断言与 spec 锚点映射。

回答的问题不是“产品对不对”，而是“尺子的每个刻度有没有被验证”：

- `rubric-maps/<题>.json` 把 spec 锚点映射到 checker 的逐项名称；
- `expected_items.json` 锁定每个 fixture 的逐项分数，防止权重漂移但总分不变；
- 每个检查项必须有能让它变红的反例，否则必须在映射里登记为缺口。
"""

import json
from pathlib import Path

import pytest

from _util import FIXTURES, REPO, case_id, discover_cases, parse_items, run_checker

HERE = Path(__file__).resolve().parents[1]
MAPS_DIR = HERE / "rubric-maps"
ITEMS_SNAPSHOT = HERE / "regression" / "expected_items.json"
SCORES_SNAPSHOT = HERE / "regression" / "expected_scores.json"

CASES = {case_id(c): c for c in discover_cases()}
MAP_PATHS = sorted(p for p in MAPS_DIR.glob("*.json") if not p.name.startswith("_"))


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _map_id(path: Path) -> str:
    return path.stem.split("-")[0]


def _declared_items(meta: dict) -> list[str]:
    names = []
    for anchor in meta["anchors"]:
        assert anchor.get("id"), "锚点缺 id"
        assert anchor.get("dimension"), f"锚点 {anchor['id']} 缺 dimension"
        assert anchor.get("spec_ref"), f"锚点 {anchor['id']} 缺 spec_ref"
        if anchor["kind"] == "artifact":
            assert anchor["items"], f"锚点 {anchor['id']} 没有绑定检查项"
            names.extend(anchor["items"])
        else:
            assert anchor["kind"] == "behavior", f"未知锚点类型：{anchor['kind']}"
            assert not anchor["items"], f"行为锚点 {anchor['id']} 不应绑定 checker 项"
            assert anchor.get("evidence") == "human", f"行为锚点 {anchor['id']} 缺人工证据标记"
    return names


def _resolve_red(case: Path, spec: str, tmp_path: Path) -> Path:
    if spec.startswith("fixture:"):
        kind = spec.split(":", 1)[1]
        return FIXTURES / kind / case.name
    if spec.startswith("negative:"):
        kind = spec.split(":", 1)[1]
        assert kind in {"empty", "garbage"}, f"未知负控制：{kind}"
        d = tmp_path / kind
        d.mkdir(exist_ok=True)
        if kind == "garbage":
            (d / "garbage.md").write_text("# lorem ipsum\n无关内容。\n", encoding="utf-8")
        return d
    raise AssertionError(f"未知 red case：{spec}")


@pytest.mark.parametrize("path", MAP_PATHS, ids=_map_id)
def test_map_references_existing_task(path):
    meta = _load(path)
    assert meta["task"] in {c.name for c in CASES.values()}
    assert (REPO / meta["spec"]).is_file()
    assert (REPO / meta["checker"]).is_file()
    ids = [a["id"] for a in meta["anchors"]]
    assert len(ids) == len(set(ids)), f"锚点 id 重复：{ids}"


@pytest.mark.parametrize("path", MAP_PATHS, ids=_map_id)
def test_anchor_items_match_checker_output(path):
    meta = _load(path)
    case = CASES[_map_id(path)]
    actual = {i["name"] for i in parse_items(run_checker(case, FIXTURES / "golden" / case.name).stdout)}
    declared = _declared_items(meta)
    assert len(declared) == len(set(declared)), f"检查项被重复声明：{declared}"
    assert set(declared) == actual, (
        f"锚点映射与 checker 输出不一致：多 {sorted(set(declared) - actual)}，"
        f"缺 {sorted(actual - set(declared))}")


@pytest.mark.parametrize("path", MAP_PATHS, ids=_map_id)
def test_every_item_has_red_case_or_registered_gap(path):
    meta = _load(path)
    declared = _declared_items(meta)
    assert set(meta["items"]) == set(declared), (
        f"items 配置与锚点声明不一致：多 {sorted(set(meta['items']) - set(declared))}，"
        f"缺 {sorted(set(declared) - set(meta['items']))}")
    for name in declared:
        entry = meta["items"][name]
        assert entry.get("red_cases") or entry.get("gaps"), (
            f"「{name}」既没有可变红的反例，也没有登记缺口")


@pytest.mark.parametrize("path", MAP_PATHS, ids=_map_id)
def test_declared_red_cases_are_red(path, tmp_path):
    meta = _load(path)
    case = CASES[_map_id(path)]
    for name, entry in meta["items"].items():
        for red in entry.get("red_cases", []):
            fixture = _resolve_red(case, red, tmp_path)
            items = {i["name"]: i for i in parse_items(run_checker(case, fixture).stdout)}
            assert name in items, f"{red} 未输出检查项：{name}"
            assert items[name]["got"] < items[name]["full"], (
                f"{red} 未使「{name}」变红：{items[name]['got']}/{items[name]['full']}")


def _item_params():
    snapshot = _load(ITEMS_SNAPSHOT)
    for cid, kinds in sorted(snapshot.items()):
        if cid not in CASES:
            continue
        for kind, entry in sorted(kinds.items()):
            yield pytest.param(cid, kind, entry, id=f"{cid}-{kind}")


@pytest.mark.parametrize("cid,kind,expected", list(_item_params()))
def test_expected_items_match(cid, kind, expected):
    case = CASES[cid]
    fixture = FIXTURES / kind / case.name
    if not fixture.is_dir():
        pytest.skip(f"缺 fixture：{kind}/{case.name}")
    got = {i["name"]: i["got"] for i in parse_items(run_checker(case, fixture).stdout)}
    assert set(got) == set(expected["items"]), (
        f"检查项集合变化：多 {sorted(set(got) - set(expected['items']))}，"
        f"缺 {sorted(set(expected['items']) - set(got))}")
    for name, score in expected["items"].items():
        assert got[name] == score, f"「{name}」期望 {score}，实际 {got[name]}"
    assert round(sum(got.values()), 2) == expected["total"], (
        f"逐项合计 {round(sum(got.values()), 2)} ≠ 快照 {expected['total']}")


def test_item_snapshot_totals_match_score_snapshot():
    items = _load(ITEMS_SNAPSHOT)
    scores = _load(SCORES_SNAPSHOT)
    for cid, kinds in items.items():
        assert cid in scores, f"{cid} 不在 expected_scores.json"
        for kind, entry in kinds.items():
            assert kind in scores[cid], f"{cid} {kind} 不在 expected_scores.json"
            assert entry["total"] == scores[cid][kind], (
                f"{cid} {kind} 逐项快照 {entry['total']} ≠ 总分快照 {scores[cid][kind]}")


@pytest.mark.parametrize("path", MAP_PATHS, ids=_map_id)
def test_mapped_task_has_item_snapshot_for_every_fixture(path):
    cid = _map_id(path)
    items = _load(ITEMS_SNAPSHOT).get(cid, {})
    scores = _load(SCORES_SNAPSHOT).get(cid, {})
    assert scores, f"{cid} 没有总分快照"
    assert set(items) == set(scores), (
        f"{cid} 逐项快照与总分快照不一致：缺 {sorted(set(scores) - set(items))}")


def test_item_snapshot_only_covers_mapped_tasks():
    mapped = {_map_id(p) for p in MAP_PATHS}
    extra = set(_load(ITEMS_SNAPSHOT)) - mapped
    assert not extra, f"有逐项快照但没有 rubric 映射：{sorted(extra)}"


def test_p0_task_must_be_mapped_or_explicitly_pending():
    scored = set(_load(SCORES_SNAPSHOT))
    mapped = {_map_id(p) for p in MAP_PATHS}
    pending = set(_load(MAPS_DIR / "_pending.json")["pending"])
    assert mapped <= scored, f"映射了非 P0 题：{sorted(mapped - scored)}"
    assert pending <= scored, f"pending 含非 P0 题：{sorted(pending - scored)}"
    assert not (mapped & pending), f"已映射但仍列 pending：{sorted(mapped & pending)}"
    untracked = scored - mapped - pending
    assert not untracked, (
        f"新增 P0 题必须建 rubric 映射，或显式加入 _pending.json：{sorted(untracked)}")
