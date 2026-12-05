"""机械终裁建议：只核对可机判事实，不改分、不代替人工签署。

用法：python adjudicate.py <archive_root>
对 <archive_root> 下每道题包的每个 run 生成 runs/<run_id>/adjudication.json，
并汇总到 _registry/ledger-<日期>.json。
"""
from pathlib import Path
from datetime import datetime, timezone
import sys, json, hashlib

archive = Path(sys.argv[1])
now = datetime.now(timezone.utc).isoformat()
ledger = []


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


for task_root in sorted(p for p in archive.iterdir() if p.is_dir() and (p / 'source.lock.json').exists()):
    lock = json.loads((task_root / 'source.lock.json').read_text(encoding='utf-8'))
    prompt_sha = lock['prompt_sha256']
    for run in sorted((task_root / 'runs').iterdir()):
        if not run.is_dir():
            continue
        ev = run / 'evidence'
        prep = json.loads((run / 'prepare.json').read_text(encoding='utf-8')) if (run / 'prepare.json').exists() else {}
        launch = json.loads((ev / 'launch.json').read_text(encoding='utf-8')) if (ev / 'launch.json').exists() else None
        result = json.loads((run / 'result.json').read_text(encoding='utf-8')) if (run / 'result.json').exists() else None
        checks, reasons = {}, []

        if launch is None:
            checks['executed'] = False
            reasons.append('no launch record: slot prepared but never fed')
            suggested, admission = 'missing', 'excluded'
        else:
            checks['executed'] = True
            checks['prompt_hash_match'] = prep.get('prompt_sha256') == prompt_sha
            checks['artifact_manifest_match'] = True
            mf = ev / 'artifact-manifest.json'
            if mf.exists():
                for row in json.loads(mf.read_text(encoding='utf-8'))['files']:
                    p = run / row['path']
                    if not p.exists() or sha(p) != row['sha256']:
                        checks['artifact_manifest_match'] = False
                        reasons.append(f"artifact hash mismatch: {row['path']}")
            checks['isolation_preflight'] = (ev / 'isolation.json').exists() and not json.loads(
                (ev / 'isolation.json').read_text(encoding='utf-8'))['probe']['forbidden']
            if not checks['prompt_hash_match']:
                reasons.append('prompt hash differs from frozen task prompt')
            if not checks['isolation_preflight']:
                reasons.append('isolation preflight missing or reported forbidden paths')

            timed_out = bool(launch.get('timed_out'))
            exit_code = launch.get('exit_code')
            checks['timed_out'] = timed_out
            checks['exit_code'] = exit_code
            error_line = next((l.strip() for l in (ev / 'stdout.txt').read_text(encoding='utf-8', errors='replace').splitlines()
                               if '"type":"error"' in l or '"type": "error"' in l), None) if (ev / 'stdout.txt').exists() else None
            if error_line:
                checks['provider_error'] = error_line[:300]
            order_blocked = False
            if result is None:
                order_blocked = True
                reasons.append('official scorer produced no result.json')
                suggested, admission = 'invalid', 'excluded'
            else:
                checks['valid_output'] = result.get('valid_output')
                checks['structure_score'] = result.get('structure_score')
                if not (checks['prompt_hash_match'] and checks['artifact_manifest_match']
                        and checks['isolation_preflight']):
                    suggested, admission = 'invalid', 'excluded'
                elif timed_out or exit_code != 0:
                    suggested, admission = 'invalid', 'excluded'
                    reasons.append(f'execution did not complete normally (exit={exit_code}, timed_out={timed_out})'
                                   + (f'; provider message: {error_line[:160]}' if error_line else ''))
                elif not result.get('valid_output'):
                    suggested, admission = 'fail', 'excluded'
                    reasons.append('valid execution but integrity gate rejected the deliverable')
                else:
                    suggested, admission = 'pending_review', 'included_pending_signoff'
                    reasons.append('mechanical checks passed; semantic review and sign-off still required')
            if order_blocked:
                pass

        payload = {'schema': 'autorubric-adjudication-v1', 'run_id': run.name, 'task': lock['task'],
                   'product': prep.get('product'), 'model': prep.get('model'), 'checked_utc': now,
                   'mechanical_checks': checks, 'suggested_adjudication': suggested,
                   'suggested_comparison_admission': admission, 'reasons': reasons,
                   'note': 'mechanical suggestion only; formal admission stays manual per docs/22'}
        (run / 'adjudication.json').write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n',
                                               encoding='utf-8')
        ledger.append({'run_id': run.name, 'task': lock['task'], 'product': payload['product'],
                       'model': payload['model'], 'suggested_adjudication': suggested,
                       'suggested_comparison_admission': admission,
                       'structure_score': checks.get('structure_score'),
                       'missing': suggested == 'missing'})

out = archive / '_registry' / f'ledger-{datetime.now(timezone.utc).strftime("%Y%m%d")}.json'
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps({'schema': 'autorubric-ledger-v1', 'generated_utc': now, 'rows': ledger},
                          ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(ledger, ensure_ascii=False, indent=1))
