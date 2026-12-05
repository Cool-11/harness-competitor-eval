"""DSH 场次收口：复算官方分、抽取原生请求上下文、刷新哈希清单。

用法：python finalize_dsh.py <archive_task_root> [<run_id>]
"""
import sys, json, hashlib, subprocess, shutil
from pathlib import Path

sys.path.insert(0, r'F:\for-project-new\harness-competitor-eval\scripts')
import cli_batch

root = Path(sys.argv[1])
run = next(x for x in (root / 'runs').iterdir()
           if '-dsh-' in x.name and (len(sys.argv) < 3 or x.name == sys.argv[2]))
ev = run / 'evidence'
for name in ['result.json', 'output.json']:
    src = run / name
    if src.exists() and not (ev / name.replace('.json', '.first.json')).exists():
        shutil.copy2(src, ev / name.replace('.json', '.first.json'))
before = hashlib.sha256((run / 'result.json').read_bytes()).hexdigest()
score = subprocess.run(['python', str(root / 'judge' / 'benchmark' / 'run_task.py'), 'score', str(run)],
                       capture_output=True)
(ev / 'score.stdout.txt').write_text(score.stdout.decode('utf-8', 'replace'), encoding='utf-8')
(ev / 'score.stderr.txt').write_text(score.stderr.decode('utf-8', 'replace'), encoding='utf-8')
after = hashlib.sha256((run / 'result.json').read_bytes()).hexdigest()

log = next((ev / 'sessions').rglob('session.v*.jsonl.zstd'), None)
context = cli_batch._dsh_request_context(log) if log else {}
if log:
    context['source'] = str(log.relative_to(run))
(ev / 'native-context.json').write_text(json.dumps(context, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

files = [{'path': p.relative_to(run).as_posix(), 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}
         for p in sorted(run.rglob('*'))
         if p.is_file() and p.name not in ('artifact-manifest.json', 'adjudication.json')]
(ev / 'artifact-manifest.json').write_text(json.dumps({'files': files}, ensure_ascii=False, indent=2) + '\n',
                                          encoding='utf-8')

launch = json.loads((ev / 'launch.json').read_text(encoding='utf-8'))
result = json.loads((run / 'result.json').read_text(encoding='utf-8'))
status = {'run_id': run.name, 'product': 'dsh', 'model_requested': 'deepseek-flash',
          'model_observed': context.get('model'), 'provider_observed': context.get('provider'),
          'reasoning_observed': context.get('reasoning'),
          'execution_exit_code': launch['exit_code'], 'timed_out': launch['timed_out'],
          'official_scorer_exit_code': score.returncode,
          'score_recompute_identical': before == after,
          'native_score': result['structure_score'], 'valid_output': result['valid_output'],
          'unplaced': result['unplaced'], 'adjudication': 'pending_review',
          'comparison_admission': 'not_assessed'}
(run / 'run-status.json').write_text(json.dumps(status, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

# run-status.json 必须在哈希清单之后定稿，这里重建清单以覆盖状态文件本身。
files = [{'path': p.relative_to(run).as_posix(), 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}
         for p in sorted(run.rglob('*'))
         if p.is_file() and p.name not in ('artifact-manifest.json', 'adjudication.json')]
(ev / 'artifact-manifest.json').write_text(json.dumps({'files': files}, ensure_ascii=False, indent=2) + '\n',
                                          encoding='utf-8')
print(json.dumps(status, ensure_ascii=False))
