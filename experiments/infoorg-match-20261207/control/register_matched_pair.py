from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,subprocess,uuid
root=Path(r'F:\tmp_run\跑测题目存档\infoorgbench-recap-mini-001')
lock=json.loads((root/'source.lock.json').read_text(encoding='utf-8'))
prompt=root/'task/prompt.txt'
assert hashlib.sha256(prompt.read_bytes()).hexdigest()==lock['prompt_sha256']
inputs=sorted((root/'task/inputs').glob('*.txt'))
assert len(inputs)==51
id='matchpair-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:6]
experiment=root/'controlled-pairs'/id
if experiment.exists():raise SystemExit('identity exists')
experiment.mkdir(parents=True)
rows=[]
for product in ['codex','dsh']:
    rid=id+'-'+product
    run=experiment/'runs'/rid
    subprocess.run(['python',str(root/'judge/benchmark/run_task.py'),'prepare','Recap/mini-001',str(run)],check=True,capture_output=True)
    (run/'evidence').mkdir()
    rows.append({'product':product,'run_id':rid,'path':str(run)})
    (run/'prepare.json').write_text(json.dumps({'record_type':'product_run_candidate','comparison_track':'exploratory_matched_model','run_id':rid,'product':product,'model':'deepseek-flash','provider':'DeepSeek API','reasoning':'high','sampling':'provider_default','task':'Recap/mini-001','task_revision':lock['benchmark_commit'],'prompt_sha256':lock['prompt_sha256'],'status':'prepared_not_started'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
data={'schema':'matched-model-pilot-v1','record_type':'preregistration','created_utc':datetime.now(timezone.utc).isoformat(),'study_id':id,'source_commit':lock['benchmark_commit'],'task':'Recap/mini-001','prompt_sha256':lock['prompt_sha256'],'input_hashes':{x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in inputs},'judge_files':lock['judge_files'],'model':'deepseek-flash','provider':'DeepSeek API','reasoning':'high','sampling':'provider_default','planned_order':['codex','dsh'],'runs':rows,'environment':{'codex_image':'infoorg-codex:0.167.0','dsh_image':'harness-p0-dsh:20261120','docker_network':'bridge','mounts':[],'memory':'2g','cpus':1,'pids_limit':128,'skills':'disabled','memory_state':'disabled','workspace':'/agent_run/workspace','timeout_seconds':600},'known_noncontrolled':{'wire_api':'Codex Responses vs DSH Messages','permission_surface':'Codex external container bypass vs DSH workspace-write','harness_components':'system prompt/toolset/orchestration differ as treatment'},'primary':'InfoOrgBench native structure_score','secondary':['valid_output','unplaced','exact_tree','D1-D7 observation with NA'], 'stop':{'max_runs':2,'timeout_seconds_each':600,'on_model_or_evidence_mismatch':'retain invalid run and stop','on_checker_drift':'stop before launch'},'interpretation':'single matched-model pilot only; no stability or pure Harness causal claim'}
(experiment/'preregistration.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'study_id':id,'path':str(experiment),'runs':rows},ensure_ascii=False))

