"""批次收口：把机械终裁建议落到 run-status，并重建哈希清单与批次账。

用法：python close_batch.py <archive_root>
不改动任何分数或原始证据；只把 adjudication.json 的建议写入 run-status.json，
并显式标注"人工签署待完成"。
"""
from pathlib import Path
from datetime import datetime, timezone
import sys, json, hashlib

archive = Path(sys.argv[1])
now = datetime.now(timezone.utc).isoformat()
ledger = []

for task_root in sorted(p for p in archive.iterdir() if p.is_dir() and (p / 'source.lock.json').exists()):
    lock = json.loads((task_root / 'source.lock.json').read_text(encoding='utf-8'))
    for run in sorted((task_root / 'runs').iterdir()):
        adj_path = run / 'adjudication.json'
        if not adj_path.exists():
            continue
        adj = json.loads(adj_path.read_text(encoding='utf-8'))
        status_path = run / 'run-status.json'
        status = json.loads(status_path.read_text(encoding='utf-8')) if status_path.exists() else {'run_id': run.name}
        signed = status.get('human_signoff') == 'signed'
        if not signed:
            status['adjudication'] = adj['suggested_adjudication']
            status['comparison_admission'] = adj['suggested_comparison_admission']
            status['reviewed_by'] = 'mechanical_review'
            status['human_signoff'] = 'pending'
            status['invalid_reason'] = (adj['reasons'][0]
                                        if adj['suggested_adjudication'] == 'invalid' and adj['reasons'] else None)
            status_path.write_text(json.dumps(status, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

        ev = run / 'evidence'
        if ev.exists():
            skip = ('artifact-manifest.json', 'adjudication.json', 'rubric-observations.json')
            files = [{'path': p.relative_to(run).as_posix(), 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}
                     for p in sorted(run.rglob('*'))
                     if p.is_file() and p.name not in skip]
            (ev / 'artifact-manifest.json').write_text(
                json.dumps({'files': files}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        obs_p = ev / 'rubric-observations.json'
        dims = ({k: v['status'] for k, v in json.loads(obs_p.read_text(encoding='utf-8'))['dimensions'].items()}
                if obs_p.exists() else {})
        ledger.append({'run_id': run.name, 'task': lock['task'],
                       'product': adj['product'], 'model': adj['model'],
                       'adjudication': status['adjudication'],
                       'comparison_admission': status['comparison_admission'],
                       'valid_output': adj['mechanical_checks'].get('valid_output'),
                       'structure_score': adj['mechanical_checks'].get('structure_score'),
                       'invalid_reason': status.get('invalid_reason'),
                       'human_signoff': status.get('human_signoff'),
                       'dimensions': dims})

cells = {}
for row in ledger:
    cells.setdefault(row['task'], {}).setdefault(row['product'], []).append(row)
summary = {'schema': 'autorubric-ledger-v1', 'generated_utc': now,
           'batch': 'batch-2026-12-05-infoorgbench-pilot',
           'denominator_policy': 'missing 与 invalid 不进分母；pending_review 需人工签署后才进正式准入',
           'rows': ledger}
out = archive / '_registry' / 'ledger-20261205.json'
out.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(ledger, ensure_ascii=False, indent=1))
