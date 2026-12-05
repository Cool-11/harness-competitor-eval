from pathlib import Path
from datetime import datetime, timezone
import json, hashlib
root=Path(r'F:\tmp_run\跑测题目存档\infoorgbench-recap-mini-001')
folders=sorted((root/'runs').glob('pilot-*'))
assert len(folders)==2
runs=[]
for folder in folders:
    product='codex' if '-codex-' in folder.name else 'dsh'
    runs.append({'run_id':folder.name,'product':product,'model':'gpt-6-sol' if product=='codex' else 'deepseek-flash','path':str(folder)})
original=(folders[0]/'TASK.md').read_text(encoding='utf-8')
lines=original.splitlines()
matches=0
for i,line in enumerate(lines):
    if line.startswith('- The working root is '):
        lines[i]='- The working root is `/agent_run/workspace`.'; matches+=1
    if line.startswith('Run `python '):
        lines[i]='Run `python3 "/agent_run/check_inventory.py"`.'+line.split('`.',1)[1] if '`.' in line else 'Run `python3 "/agent_run/check_inventory.py"`.'; matches+=1
assert matches==2
prompt='\n'.join(lines)+'\n'
task=root/'task'; task.mkdir(exist_ok=True)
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
    folder=Path(row['path']); (folder/'evidence').mkdir(exist_ok=True)
    (folder/'prepare.json').write_text(json.dumps({'run_id':row['run_id'],'product':row['product'],'model':row['model'],'record_type':'product_run_candidate','task':'Recap/mini-001','prompt_sha256':manifest['prompt_sha256'],'task_revision':manifest['benchmark_commit'],'status':'prepared_not_started'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'root':str(root),'runs':runs,'judge_files':len(files)},ensure_ascii=False))

