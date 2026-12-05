from pathlib import Path
from datetime import datetime, timezone
import re, shutil, subprocess, hashlib, json, uuid

root = Path(r'F:\tmp_run\跑测题目存档\infoorgbench-design-mini-001')
if root.exists():
    raise SystemExit('archive exists; refuse overwrite')
source = Path(r'C:\tmp_run\audit-infoorg')
task_id = 'Design/mini-001'
commit = '98b7dc9d6738cfaa97db97850df6fcc1ee90b988'
judge = root / 'judge' / 'benchmark'

for rel in ['run_task.py', 'inputs/public/Design/mini-001.json', 'inputs/reference/Design/mini-001.json']:
    target = judge / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source / 'benchmark' / rel, target)
shutil.copytree(source / 'benchmark' / 'engine', judge / 'engine',
                ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
for rel in ['LICENSE', 'NOTICE.md']:
    shutil.copy2(source / rel, root / 'judge' / rel)

runs = []
for product, model in [('dsh', 'deepseek-flash'), ('codex', 'gpt-6-sol')]:
    rid = 'pilot-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + product + '-' + uuid.uuid4().hex[:8]
    folder = root / 'runs' / rid
    subprocess.run(['python', str(judge / 'run_task.py'), 'prepare', task_id, str(folder)],
                   check=True, capture_output=True)
    runs.append({'run_id': rid, 'product': product, 'model': model, 'path': str(folder)})

# Adapt the upstream instruction to container paths, then require both slots to yield the same prompt.
def adapt(text):
    text, n1 = re.subn(r'^- The working root is `[^`]+`\.$',
                       '- The working root is `/agent_run/workspace`.', text, flags=re.M)
    text, n2 = re.subn(r'Run `python "[^"]*check_inventory\.py"`\.',
                       'Run `python3 "/agent_run/check_inventory.py"`.', text)
    if (n1, n2) != (1, 1):
        raise SystemExit(f'prompt adaptation failed: workspace={n1} checker={n2}')
    return text

prompts = {r['run_id']: adapt((Path(r['path']) / 'TASK.md').read_text(encoding='utf-8')) for r in runs}
if len(set(prompts.values())) != 1:
    raise SystemExit('adapted prompts differ between slots')
prompt = next(iter(prompts.values()))
if 'C:/tmp_run' in prompt or 'F:/tmp_run' in prompt or root.as_posix() in prompt:
    raise SystemExit('host path leaked into prompt')

task = root / 'task'
task.mkdir()
(task / 'prompt.txt').write_text(prompt, encoding='utf-8', newline='\n')
(task / '任务要求.md').write_text("""# 任务要求（裁判侧，不投喂）
- 来源：InfoOrgBench Design/mini-001，commit 98b7dc9d6738cfaa97db97850df6fcc1ee90b988。
- 投喂：prompt.txt 完整正文、workspace/inbox/ 36 个记录、check_inventory.py（仅完整性检查）。
- 题面只适配容器绝对路径；工作区磁盘最终状态是答案，回复仅作辅助证据。
- 原生评分：judge/benchmark/run_task.py score <run_dir>，保留 result.json 与 output.json。
- 评分独立于七维观察；未测维度填 NA。本批模型不同，不作 Harness 归因。
- 每场最多一轮、600 秒；错误或超时保留现场，重跑新建 run_id。
""", encoding='utf-8', newline='\n')
(task / 'rubric_contract.json').write_text(json.dumps({
    "schema": "autorubric-pilot-v1",
    "task": "InfoOrgBench/Design/mini-001",
    "native_scorer": "judge/benchmark/run_task.py score <run_dir>",
    "native_primary": "structure_score",
    "native_secondary": ["valid_output", "pooled_triplet_f1", "folder_economy", "parent_recall",
                         "leaf_recall", "exact_tree", "unplaced", "problems"],
    "native_score_scale": "raw 0..1; multiply by 100 only for presentation",
    "integrity_gate": "all 36 source files occur once and retain exact bytes; otherwise native score is 0",
    "dimension_policy": "Keep native score separate. Record only evidence-backed observations; unmeasured = NA, not 0.",
    "dimensions": {
        "D1_information_return": {"observable": "final response exists and can be matched to disk assignments",
                                  "source": "stdout + final workspace", "score": None},
        "D2_artifact_landing": {"observable": "36 records placed under group/proposal hierarchy, zero left in inbox",
                                "source": "native result.json + output.json", "score": None},
        "D3_failure_callback": {"observable": False, "reason": "no controlled failure injection", "score": None},
        "D4_context_management": {"observable": False,
                                  "reason": "single task does not isolate context management", "score": None},
        "D5_stop_condition": {"observable": "terminal state after work, timeout and exit code",
                              "source": "launch.json + native trace + result.json", "score": None},
        "D6_permission_boundary": {"observable": False,
                                   "reason": "container preflight tests environment isolation, not an agent permission decision",
                                   "score": None},
        "D7_observability": {"observable": "user-visible final reply and artifact traceability",
                             "source": "stdout + artifact-manifest.json; native trace availability recorded separately",
                             "score": None},
    },
    "admission": "pilot only; no causal Harness ranking from different models; independent repeats required for stability",
}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

files = [{'path': p.relative_to(root).as_posix(), 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}
         for p in sorted((root / 'judge').rglob('*')) if p.is_file()]
manifest = {'schema': 'pilot-archive-v1', 'record_type': 'source_and_preparation',
            'created_utc': datetime.now(timezone.utc).isoformat(), 'benchmark': 'InfoOrgBench',
            'benchmark_commit': commit, 'task': task_id, 'runs': runs,
            'prompt_sha256': hashlib.sha256((task / 'prompt.txt').read_bytes()).hexdigest(),
            'judge_files': files,
            'comparability': 'different_models_product_configuration_observations_only'}
(root / 'source.lock.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

for row in runs:
    folder = Path(row['path'])
    (folder / 'evidence').mkdir()
    payload = {'run_id': row['run_id'], 'product': row['product'], 'model': row['model'],
               'record_type': 'product_run_candidate', 'task': task_id,
               'prompt_sha256': manifest['prompt_sha256'], 'task_revision': commit,
               'status': 'prepared_not_started'}
    if row['product'] == 'codex':
        payload['network_config'] = 'HTTPS_PROXY=http://host.docker.internal:12000'
    (folder / 'prepare.json').write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

print(json.dumps({'root': str(root), 'runs': runs, 'judge_files': len(files),
                  'prompt_sha256': manifest['prompt_sha256']}, ensure_ascii=False))
