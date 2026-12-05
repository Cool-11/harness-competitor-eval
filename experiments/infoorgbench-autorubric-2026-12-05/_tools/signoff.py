"""签署落记录：按签署包写入 signoff 块，不改分数、不改原始证据。

用法：python signoff.py <archive_root> [--confirm]
未加 --confirm 时只预览；加 --confirm 才写 run-status.json 并重建哈希清单。
签署主体记为作者自审（已见分数与证据包），不是独立盲审。
"""
import sys, json, hashlib
from pathlib import Path
from datetime import datetime, timezone

A = Path(sys.argv[1])
CONFIRM = '--confirm' in sys.argv
SIGNER = '黄钧锶 (hjs)'
now = datetime.now(timezone.utc).isoformat()
packet = f'_registry/signoff-packet-{datetime.now(timezone.utc).strftime("%Y%m%d")}.md'
preview = []

for task_root in sorted(p for p in A.iterdir() if p.is_dir() and (p / 'source.lock.json').exists()):
    for run in sorted((task_root / 'runs').iterdir()):
        adj_p, status_p = run / 'adjudication.json', run / 'run-status.json'
        if not adj_p.exists() or not status_p.exists():
            continue
        adj = json.loads(adj_p.read_text(encoding='utf-8'))
        status = json.loads(status_p.read_text(encoding='utf-8'))
        suggestion = adj['suggested_adjudication']
        status['adjudication'] = 'pass' if suggestion == 'pending_review' else suggestion
        status['comparison_admission'] = ('included_as_configuration_observation'
                                          if suggestion == 'pending_review' else 'excluded')
        status['reviewed_by'] = 'author_self_review (agent-recorded)'
        status['human_signoff'] = 'signed'
        status['signoff'] = {
            'by': SIGNER, 'role': 'author_self_review',
            'signed_utc': now, 'basis': f'chat confirmation of {packet}',
            'scope': ('adjudication + D1/D2/D5/D7 observations' if suggestion == 'pending_review'
                      else 'invalid determination confirmed'),
            'packet': packet,
            'limits': 'single trial per cell; different models; not causal, not stability, not a ranking',
        }
        preview.append((run.name, status['adjudication'], status['comparison_admission']))
        if not CONFIRM:
            continue
        status_p.write_text(json.dumps(status, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        ev = run / 'evidence'
        skip = ('artifact-manifest.json', 'adjudication.json', 'rubric-observations.json')
        files = [{'path': p.relative_to(run).as_posix(), 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}
                 for p in sorted(run.rglob('*')) if p.is_file() and p.name not in skip]
        (ev / 'artifact-manifest.json').write_text(
            json.dumps({'files': files}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

for name, adj, adm in preview:
    print(f'{name} -> {adj} / {adm}')
print('written' if CONFIRM else 'preview only (add --confirm)')
