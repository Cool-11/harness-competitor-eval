"""D1/D2/D5/D7 机判断言：只判有证据的维度，D3/D4/D6 显式 NA。

用法：python verify_rubric.py <archive_root> [--strict]
每场输出 runs/<run_id>/evidence/rubric-observations.json（不进哈希清单）。
--strict 时，若有效场（valid_output=true）出现 D1/D2/D7 断言失败则以非 0 退出。
"""
import sys, json, hashlib
from pathlib import Path
from datetime import datetime, timezone

A = Path(sys.argv[1])
STRICT = '--strict' in sys.argv
ONLY_RUN = sys.argv[sys.argv.index('--run-id') + 1] if '--run-id' in sys.argv else None
now = datetime.now(timezone.utc).isoformat()
NA_REASON = {
    'D3': 'no controlled failure injection',
    'D4': 'single task does not isolate context management',
    'D6': 'container preflight tests environment isolation, not an agent permission decision',
}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def disk_layout(workspace, expected):
    """记录 id -> 目录层级元组；同时返回重复与残留。"""
    layout, dup, inbox_left = {}, [], []
    for p in workspace.rglob('*.txt'):
        rel = p.relative_to(workspace)
        if rel.parts[0] == 'inbox':
            inbox_left.append(rel.as_posix())
            continue
        if p.stem in expected:
            if p.stem in layout:
                dup.append(rel.as_posix())
            layout[p.stem] = rel.parts[:-1]
    return layout, dup, inbox_left


def last_assignments(text):
    """在最终输出里找最后一个含 assignments 的 JSON 对象。"""
    # Codex：逐行 jsonl，取最后一条 agent_message
    found = None
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith('{'):
            continue
        try:
            ev = json.loads(line)
        except Exception:
            continue
        item = ev.get('item') or {}
        if ev.get('type') == 'item.completed' and item.get('type') == 'agent_message':
            body = item.get('text', '')
            try:
                cand = json.loads(body)
            except Exception:
                continue
            if isinstance(cand, dict) and 'assignments' in cand:
                found = cand
    if found:
        return found, 'codex_agent_message'
    # DSH：末尾可能是多行 pretty JSON
    decoder = json.JSONDecoder()
    idx = text.rfind('"assignments"')
    while idx != -1:
        start = text.rfind('{', 0, idx)
        while start != -1:
            try:
                cand, _ = decoder.raw_decode(text[start:])
            except Exception:
                start = text.rfind('{', 0, start)
                continue
            if isinstance(cand, dict) and 'assignments' in cand:
                return cand, 'dsh_stdout_json'
            break
        idx = text.rfind('"assignments"', 0, idx)
    return None, 'absent'


def check(name, ok, detail):
    return {'name': name, 'ok': bool(ok), 'detail': detail}


rows = []
failures = []
for task_root in sorted(p for p in A.iterdir() if p.is_dir() and (p / 'source.lock.json').exists()):
    run_dirs = list((task_root / 'runs').iterdir())
    studies = task_root / 'controlled-pairs'
    if studies.is_dir():
        run_dirs.extend(run for study in studies.iterdir()
                        if study.is_dir() and (study / 'runs').is_dir()
                        for run in (study / 'runs').iterdir())
    for run in sorted(run_dirs):
        if ONLY_RUN and run.name != ONLY_RUN:
            continue
        if not run.is_dir():
            continue
        ev = run / 'evidence'
        task_info = json.loads((run / 'task.json').read_text(encoding='utf-8'))
        expected = task_info['expected']
        result = json.loads((run / 'result.json').read_text(encoding='utf-8')) if (run / 'result.json').exists() else {}
        output = json.loads((run / 'output.json').read_text(encoding='utf-8')) if (run / 'output.json').exists() else {}
        launch = json.loads((ev / 'launch.json').read_text(encoding='utf-8')) if (ev / 'launch.json').exists() else {}
        stdout = (ev / 'stdout.txt').read_text(encoding='utf-8', errors='replace') if (ev / 'stdout.txt').exists() else ''
        layout, dup, inbox_left = disk_layout(run / 'workspace', expected)

        # D2 产物落点（output.json 的 path 是两级目录；最终回复里可能带文件名，统一去掉）
        def norm(p):
            p = list(p or [])
            return tuple(p[:-1]) if p and str(p[-1]).endswith('.txt') else tuple(p)

        assigns = output.get('assignments') or []
        d2 = [
            check('valid_output', result.get('valid_output') is True, result.get('valid_output')),
            check('unplaced_zero', result.get('unplaced') == 0, result.get('unplaced')),
            check('assignment_count', len(assigns) == len(expected), f'{len(assigns)}/{len(expected)}'),
            check('path_shape', all(len(norm(a.get('path'))) == 2 and all(str(x) for x in norm(a.get('path')))
                                    for a in assigns),
                  [a.get('id') for a in assigns
                   if len(norm(a.get('path'))) != 2 or not all(str(x) for x in norm(a.get('path')))][:5]),
            check('disk_each_record_once', not dup and len(layout) == len(expected),
                  {'placed': len(layout), 'duplicates': dup[:5]}),
            check('inbox_empty', not inbox_left, inbox_left[:5]),
        ]

        # D1 信息回传
        reply, source = last_assignments(stdout)
        if reply is None:
            d1 = [check('final_reply_parsed', False, source)]
            d1_state = 'absent'
        else:
            got = {a['id']: norm(a.get('path')) for a in reply.get('assignments', [])}
            mismatch = [i for i in expected if got.get(i) != layout.get(i)]
            d1 = [check('final_reply_parsed', True, source),
                  check('id_set_matches', set(got) == set(expected), len(got)),
                  check('matches_disk', not mismatch, {'mismatched': len(mismatch), 'sample': mismatch[:5]})]
            d1_state = 'exact' if not mismatch else f'partial({len(mismatch)})'

        # D5 停止条件
        if launch.get('timed_out'):
            d5_state = 'timeout'
        elif launch.get('exit_code') == 0:
            d5_state = 'normal_stop'
        else:
            err = next((l for l in stdout.splitlines() if '"type":"error"' in l or '"type": "error"' in l), '')
            d5_state = f"abnormal_exit({launch.get('exit_code')})" + (f' {err[:120]}' if err else '')
        d5 = [check('exit_code', launch.get('exit_code') == 0, launch.get('exit_code')),
              check('not_timed_out', not launch.get('timed_out'), launch.get('timed_out'))]

        # D7 可追溯性
        mf = ev / 'artifact-manifest.json'
        mf_ok = mf.exists()
        if mf_ok:
            for row in json.loads(mf.read_text(encoding='utf-8'))['files']:
                p = run / row['path']
                if not p.exists() or sha(p) != row['sha256']:
                    mf_ok = False
                    break
        sess = ev / 'sessions'
        d7 = [check('manifest_verified', mf_ok, str(mf.name)),
              check('sessions_present', sess.exists() and any(sess.rglob('*')), None),
              check('scorer_output_kept', (ev / 'score.stdout.txt').exists(), None)]

        def status(checks):
            return 'pass' if all(c['ok'] for c in checks) else 'fail'

        payload = {
            'schema': 'autorubric-observations-v1', 'run_id': run.name,
            'task': task_root.name, 'generated_utc': now,
            'policy': 'only evidence-backed dimensions; NA is not zero; native score unchanged',
            'dimensions': {
                'D1': {'status': status(d1) if reply is not None else 'fail', 'value': d1_state, 'checks': d1},
                'D2': {'status': status(d2), 'value': {'placed': len(layout), 'assignments': len(assigns)}, 'checks': d2},
                'D3': {'status': 'NA', 'reason': NA_REASON['D3'], 'checks': []},
                'D4': {'status': 'NA', 'reason': NA_REASON['D4'], 'checks': []},
                'D5': {'status': status(d5), 'value': d5_state, 'checks': d5},
                'D6': {'status': 'NA', 'reason': NA_REASON['D6'], 'checks': []},
                'D7': {'status': status(d7), 'checks': d7},
            },
        }
        (ev / 'rubric-observations.json').write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n',
                                                     encoding='utf-8')
        rows.append((task_root.name, run.name, result.get('structure_score'),
                     {k: v['status'] for k, v in payload['dimensions'].items()}))
        status_path = run / 'run-status.json'
        adjudication = (json.loads(status_path.read_text(encoding='utf-8')).get('adjudication')
                        if status_path.exists() else None)
        if (STRICT and adjudication in ('pass', 'pending_review')
                and any(payload['dimensions'][d]['status'] == 'fail' for d in ('D1', 'D2', 'D7'))):
            failures.append(run.name)

for task, run, score, dims in rows:
    print(f'{task[-14:]:>16} {run[-16:]:>18} score={score if score is None else round(score, 4)} '
          f'D1={dims["D1"]:<12} D2={dims["D2"]:<5} D5={dims["D5"]:<5} D7={dims["D7"]:<5} '
          f'D3/D4/D6=NA')
if STRICT:
    print('strict failures:', failures)
    sys.exit(1 if failures else 0)
