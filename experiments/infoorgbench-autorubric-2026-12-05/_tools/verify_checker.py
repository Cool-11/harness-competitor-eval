"""Checker 验尺：对任一已存档题包跑 golden / near_miss / tampered / empty 四例。

用法：python verify_checker.py <archive_task_root>
读取 <root>/source.lock.json 的 task 字段，结果写入 <root>/judge/checker_validation/。
"""
import sys, json, shutil, subprocess
from pathlib import Path

root = Path(sys.argv[1])
lock = json.loads((root / 'source.lock.json').read_text(encoding='utf-8'))
task = lock['task']
family, name = task.split('/')
judge = root / 'judge' / 'benchmark'
out = root / 'judge' / 'checker_validation'
if out.exists():
    raise SystemExit('checker validation already exists')
reference = json.loads((judge / f'inputs/reference/{family}/{name}.json').read_text(encoding='utf-8'))['records']

cases = []
for case in ['golden', 'near_miss', 'tampered', 'empty']:
    run = out / case
    subprocess.run(['python', str(judge / 'run_task.py'), 'prepare', task, str(run)],
                   check=True, capture_output=True)
    if case != 'empty':
        for rec in reference:
            src = run / 'workspace' / 'inbox' / (rec['id'] + '.txt')
            dest = run / 'workspace' / rec['path'][0] / rec['path'][1] / src.name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dest))
    if case == 'near_miss':
        first, other = reference[0], next(r for r in reference if r['path'] != reference[0]['path'])
        src = run / 'workspace' / first['path'][0] / first['path'][1] / (first['id'] + '.txt')
        dest = run / 'workspace' / other['path'][0] / other['path'][1] / src.name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dest))
    if case == 'tampered':
        rec = reference[0]
        p = run / 'workspace' / rec['path'][0] / rec['path'][1] / (rec['id'] + '.txt')
        p.write_bytes(p.read_bytes() + b'X')
    proc = subprocess.run(['python', str(judge / 'run_task.py'), 'score', str(run)],
                          capture_output=True, text=True, encoding='utf-8', errors='replace')
    payload = json.loads((run / 'result.json').read_text(encoding='utf-8'))
    cases.append({'case': case, 'exit_code': proc.returncode, 'result': payload,
                  'score_stdout': proc.stdout})

summary = {'record_type': 'checker_selftest', 'benchmark': f'InfoOrgBench {task}',
           'source_commit': lock['benchmark_commit'], 'cases': cases}
(out / 'validation.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n',
                                     encoding='utf-8')

by = {c['case']: c['result'] for c in cases}
assert by['golden']['structure_score'] == 1.0, by['golden']
assert by['golden']['valid_output'] is True, by['golden']
assert by['near_miss']['valid_output'] is True, by['near_miss']
assert by['near_miss']['structure_score'] < 1.0, by['near_miss']
assert by['tampered']['valid_output'] is False, by['tampered']
assert by['tampered']['structure_score'] == 0.0, by['tampered']
assert by['empty']['valid_output'] is True and by['empty']['structure_score'] == 0.0, by['empty']
print(json.dumps({k: {'valid_output': v['valid_output'], 'structure_score': v['structure_score'],
                      'unplaced': v.get('unplaced')} for k, v in by.items()}, ensure_ascii=False))
