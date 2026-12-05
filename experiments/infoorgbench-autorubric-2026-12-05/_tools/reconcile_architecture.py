"""架构对齐：修补上一轮多轮交互留下的结构与口径不一致。

只做四类可逆操作，不改任何分数、不改原始证据：
1. Design 题包补 task/inputs 快照，并与已投喂的 initial_workspace 字节比对。
2. Recap 补 empty 验尺用例（原三例保留，validation.json 追加）。
3. 清理 judge 下的 __pycache__（可再生的运行副产物）。
4. 把裁判侧工具从 judge 移出到 _tools，并把 F:\\tmp_run 的一次性脚本收进 _tools/history。
5. run-status.json 统一字段（只增不改，保留原值）。
"""
import json, shutil, subprocess, hashlib
from pathlib import Path

A = Path(r'F:\tmp_run\跑测题目存档')
REC = A / 'infoorgbench-recap-mini-001'
DES = A / 'infoorgbench-design-mini-001'
report = {}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# 1. Design 缺 task/inputs
inp = DES / 'task' / 'inputs'
if not inp.exists():
    inp.mkdir()
    public = json.loads((DES / 'judge/benchmark/inputs/public/Design/mini-001.json').read_text(encoding='utf-8'))
    run = DES / 'runs/pilot-20261205T131953Z-dsh-be89fac5'
    fed = run / 'evidence/initial_workspace/inbox'
    for rec in public['records']:
        body = rec['text'].encode('utf-8')
        (inp / f"{rec['id']}.txt").write_bytes(body)
        assert sha(inp / f"{rec['id']}.txt") == sha(fed / f"{rec['id']}.txt"), rec['id']
    report['design_inputs'] = len(list(inp.glob('*.txt')))

# 2. Recap 缺 empty 用例
cv = REC / 'judge/checker_validation'
if not (cv / 'empty').exists():
    empty = cv / 'empty'
    subprocess.run(['python', str(REC / 'judge/benchmark/run_task.py'), 'prepare', 'Recap/mini-001', str(empty)],
                   check=True, capture_output=True)
    proc = subprocess.run(['python', str(REC / 'judge/benchmark/run_task.py'), 'score', str(empty)],
                          capture_output=True, text=True, encoding='utf-8', errors='replace')
    payload = json.loads((empty / 'result.json').read_text(encoding='utf-8'))
    validation = json.loads((cv / 'validation.json').read_text(encoding='utf-8'))
    validation['cases'].append({'case': 'empty', 'exit_code': proc.returncode, 'result': payload,
                                'score_stdout': proc.stdout})
    validation['appended_note'] = 'empty case added 2026-12-05 during architecture reconciliation; first three cases unchanged'
    (cv / 'validation.json').write_text(json.dumps(validation, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    assert payload['valid_output'] is True and payload['structure_score'] == 0.0, payload
    report['recap_empty'] = {'valid_output': payload['valid_output'], 'structure_score': payload['structure_score']}

# 3. 清理 __pycache__
removed = []
for t in (REC, DES):
    for p in sorted(t.rglob('__pycache__')):
        removed.append(str(p.relative_to(A)))
        shutil.rmtree(p)
report['pycache_removed'] = removed

# 4. 工具归位
legacy = A / '_tools' / 'history'
legacy.mkdir(exist_ok=True)
(image := A / '_tools' / 'image').mkdir(exist_ok=True)
for name, dest in [('pilot_runner.py', legacy), ('verify_checker.py', legacy), ('Codex.Dockerfile', image)]:
    src = REC / 'judge' / name
    if src.exists():
        shutil.move(str(src), str(dest / (name if dest is image else 'recap-' + name)))
moved_history = []
for name in ['setup_infoorg_archive.py', 'finalize_infoorg_archive.py', 'finalize_dsh_infoorg.py',
             'register_codex_retry.py', 'setup_design_archive.py']:
    src = A.parent / name
    if src.exists():
        shutil.move(str(src), str(legacy / name))
        moved_history.append(name)
report['history_moved'] = moved_history

# 5. run-status 字段统一（只增不改）
STD = ['schema', 'run_id', 'product', 'model_requested', 'model_observed', 'provider_observed',
       'execution_exit_code', 'timed_out', 'official_scorer_exit_code', 'valid_output',
       'structure_score', 'unplaced', 'adjudication', 'comparison_admission', 'invalid_reason',
       'reviewed_by', 'human_signoff']
norm = []
for t in (REC, DES):
    for run in sorted(t.rglob('runs/*/run-status.json')):
        s = json.loads(run.read_text(encoding='utf-8'))
        res_path = run.parent / 'result.json'
        if res_path.exists():
            res = json.loads(res_path.read_text(encoding='utf-8'))
            s.setdefault('valid_output', res.get('valid_output'))
            s.setdefault('structure_score', res.get('structure_score'))
            s.setdefault('unplaced', res.get('unplaced'))
        s.setdefault('native_score', s.get('structure_score'))
        s.setdefault('model_observed', None)
        s.setdefault('provider_observed', None)
        s.setdefault('invalid_reason', None)
        s['schema'] = 'autorubric-run-status-v1'
        reordered = {k: s[k] for k in STD if k in s}
        reordered.update({k: v for k, v in s.items() if k not in reordered})
        run.write_text(json.dumps(reordered, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        norm.append(run.parent.name)
report['normalized'] = norm

print(json.dumps(report, ensure_ascii=False, indent=1))
