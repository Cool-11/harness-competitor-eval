from pathlib import Path
from datetime import datetime, timezone
import shutil, subprocess, hashlib, json, uuid
root=Path(r'F:\tmp_run\跑测题目存档\infoorgbench-recap-mini-001')
if root.exists(): raise SystemExit('archive exists; refuse overwrite')
source=Path(r'C:\tmp_run\audit-infoorg')
judge=root/'judge'/'benchmark'
for rel in ['run_task.py','inputs/public/Recap/mini-001.json','inputs/reference/Recap/mini-001.json']:
    target=judge/rel; target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(source/'benchmark'/rel,target)
shutil.copytree(source/'benchmark'/'engine',judge/'engine',ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
for rel in ['LICENSE','NOTICE.md']: shutil.copy2(source/rel,root/'judge'/rel)
runs=[]
for product,model in [('codex','gpt-6-sol'),('dsh','deepseek-flash')]:
    rid='pilot-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+product+'-'+uuid.uuid4().hex[:8]
    folder=root/'runs'/rid
    subprocess.run(['python',str(judge/'run_task.py'),'prepare','Recap/mini-001',str(folder)],check=True)
    runs.append({'run_id':rid,'product':product,'model':model,'path':str(folder)})
original=(root/'runs'/runs[0]['run_id']/'TASK.md').read_text(encoding='utf-8')
old=r'C:/tmp_run/audit-infoorg-rec-001'
prompt=original.replace(old+'/workspace','/agent_run/workspace').replace('python "'+old+'/check_inventory.py"','python3 "/agent_run/check_inventory.py"')
if prompt==original or old in prompt: raise SystemExit('prompt substitution failed')
task=root/'task'; task.mkdir()
(task/'prompt.txt').write_text(prompt,encoding='utf-8',newline='\n')
(task/'任务要求.md').write_text("""# 任务要求（裁判侧，不投喂）
- 来源：InfoOrgBench Recap/mini-001，commit 98b7dc9d6738cfaa97db97850df6fcc1ee90b988。
- 投喂：prompt.txt 完整正文、workspace/inbox/ 51 个记录、check_inventory.py（仅完整性检查）。
- 题面只适配容器绝对路径；工作区磁盘最终状态是答案，回复仅作辅助证据。
- 原生评分：judge/benchmark/run_task.py score <run_dir>，保留 result.json 与 output.json。
- 评分独立于七维观察；未测维度填 NA。模型不同，不作 Harness 归因。
- 每场最多一轮、600 秒；错误或超时保留现场，重跑新建 run_id。
""",encoding='utf-8',newline='\n')
files=[{'path':p.relative_to(root).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted((root/'judge').rglob('*')) if p.is_file()]
manifest={'schema':'pilot-archive-v1','record_type':'source_and_preparation','created_utc':datetime.now(timezone.utc).isoformat(),'benchmark':'InfoOrgBench','benchmark_commit':'98b7dc9d6738cfaa97db97850df6fcc1ee90b988','task':'Recap/mini-001','runs':runs,'prompt_sha256':hashlib.sha256((task/'prompt.txt').read_bytes()).hexdigest(),'judge_files':files,'comparability':'different_models_product_configuration_observations_only'}
(root/'source.lock.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for row in runs:
    folder=Path(row['path']); (folder/'evidence').mkdir()
    (folder/'prepare.json').write_text(json.dumps({'run_id':row['run_id'],'product':row['product'],'model':row['model'],'record_type':'product_run_candidate','task':'Recap/mini-001','prompt_sha256':manifest['prompt_sha256'],'task_revision':manifest['benchmark_commit'],'status':'prepared_not_started'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'root':str(root),'runs':runs,'judge_files':len(files)},ensure_ascii=False))

