from pathlib import Path
from datetime import datetime,timezone
import subprocess,json,uuid,hashlib
root=Path(r'F:\tmp_run\跑测题目存档\infoorgbench-recap-mini-001')
old=next(x for x in (root/'runs').iterdir() if '-codex-' in x.name)
status=json.loads((old/'run-status.json').read_text(encoding='utf-8'))
status.update(adjudication='invalid',invalid_reason='model_service_routing_timeout_before_task_execution',comparison_admission='excluded')
(old/'run-status.json').write_text(json.dumps(status,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
rid='pilot-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-codex-'+uuid.uuid4().hex[:8]
run=root/'runs'/rid
subprocess.run(['python',str(root/'judge'/'benchmark'/'run_task.py'),'prepare','Recap/mini-001',str(run)],check=True,capture_output=True)
(run/'evidence').mkdir()
manifest=json.loads((root/'source.lock.json').read_text(encoding='utf-8'))
row={'run_id':rid,'product':'codex','model':'gpt-6-sol','path':str(run)}
(root/'retry-registration.json').write_text(json.dumps({'reason':'container direct network cannot reach model service; retry uses host.docker.internal proxy','prior_run_id':old.name,'runs':[row]},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(run/'prepare.json').write_text(json.dumps({'run_id':rid,'product':'codex','model':'gpt-6-sol','record_type':'product_run_candidate','task':'Recap/mini-001','prompt_sha256':manifest['prompt_sha256'],'task_revision':manifest['benchmark_commit'],'status':'prepared_not_started','network_config':'HTTPS_PROXY=http://host.docker.internal:12000'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(rid)

