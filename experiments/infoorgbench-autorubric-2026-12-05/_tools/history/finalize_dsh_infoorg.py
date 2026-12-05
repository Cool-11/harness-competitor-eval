from pathlib import Path
import sys,json,hashlib,subprocess,shutil
root=Path(r'F:\tmp_run\跑测题目存档\infoorgbench-recap-mini-001')
run=next(x for x in (root/'runs').iterdir() if '-dsh-' in x.name)
ev=run/'evidence'
for name in ['result.json','output.json']:
    shutil.copy2(run/name,ev/name.replace('.json','.first.json'))
before=hashlib.sha256((run/'result.json').read_bytes()).hexdigest()
score=subprocess.run(['python',str(root/'judge'/'benchmark'/'run_task.py'),'score',str(run)],capture_output=True)
(ev/'score.stdout.txt').write_text(score.stdout.decode('utf-8','replace'),encoding='utf-8')
(ev/'score.stderr.txt').write_text(score.stderr.decode('utf-8','replace'),encoding='utf-8')
after=hashlib.sha256((run/'result.json').read_bytes()).hexdigest()
sys.path.insert(0,r'F:\for-project-new\harness-competitor-eval\scripts')
import cli_batch
log=next((ev/'sessions').rglob('session.v4.jsonl.zstd'))
context=cli_batch._dsh_request_context(log)
context['source']=str(log.relative_to(run))
(ev/'native-context.json').write_text(json.dumps(context,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
files=[{'path':p.relative_to(run).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(run.rglob('*')) if p.is_file() and p.name!='artifact-manifest.json']
(ev/'artifact-manifest.json').write_text(json.dumps({'files':files},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
launch=json.loads((ev/'launch.json').read_text(encoding='utf-8'))
result=json.loads((run/'result.json').read_text(encoding='utf-8'))
status={'run_id':run.name,'product':'dsh','model_requested':'deepseek-flash','model_observed':context['model'],'provider_observed':context['provider'],'execution_exit_code':launch['exit_code'],'timed_out':launch['timed_out'],'official_scorer_exit_code':score.returncode,'score_recompute_identical':before==after,'native_score':result['structure_score'],'valid_output':result['valid_output'],'unplaced':result['unplaced'],'adjudication':'pending_review','comparison_admission':'not_assessed'}
(run/'run-status.json').write_text(json.dumps(status,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(status,ensure_ascii=False))

