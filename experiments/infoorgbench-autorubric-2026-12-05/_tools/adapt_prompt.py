"""题面适配留痕：把"上游 TASK.md → 投喂 prompt.txt"的改动固化成可复算记录。

用法：python adapt_prompt.py <task_root> [<run_id>]
产出 <task_root>/task/prompt-adaptation.json，并断言重算结果与既有 prompt.txt 逐字节一致。
白名单只允许两条替换：工作根 → /agent_run/workspace；check_inventory 调用 → python3 绝对路径。
"""
import sys, re, json, difflib, hashlib
from pathlib import Path
from datetime import datetime, timezone

root = Path(sys.argv[1])
runs = sorted((root / 'runs').iterdir())
src_run = next((r for r in runs if r.name == sys.argv[2]), runs[0]) if len(sys.argv) > 2 else runs[0]
upstream = src_run / 'TASK.md'
original = upstream.read_text(encoding='utf-8')

RULES = [
    {'id': 'R1', 'what': 'work root -> container absolute path',
     'pattern': r'^- The working root is `[^`]+`\.$', 'flags': 'MULTILINE',
     'replacement': '- The working root is `/agent_run/workspace`.'},
    {'id': 'R2', 'what': 'inventory check command -> python3 absolute path',
     'pattern': r'Run `python "[^"]*check_inventory\.py"`\.',
     'flags': '', 'replacement': 'Run `python3 "/agent_run/check_inventory.py"`.'},
]

adapted, hits = original, []
for rule in RULES:
    flags = re.M if rule['flags'] == 'MULTILINE' else 0
    adapted, n = re.subn(rule['pattern'], rule['replacement'], adapted, flags=flags)
    hits.append({'rule': rule['id'], 'what': rule['what'], 'occurrences': n,
                 'pattern': rule['pattern'], 'replacement': rule['replacement']})

prompt_path = root / 'task' / 'prompt.txt'
existing = prompt_path.read_text(encoding='utf-8')
diff = ''.join(difflib.unified_diff(original.splitlines(keepends=True), adapted.splitlines(keepends=True),
                                    fromfile=f'upstream:{upstream.name}', tofile='task/prompt.txt'))
changed = [l for l in diff.splitlines() if l.startswith(('+', '-')) and not l.startswith(('+++', '---'))]
leaks = [s for s in ('C:/tmp_run', 'F:/tmp_run', str(root)) if s in adapted]

payload = {
    'schema': 'autorubric-prompt-adaptation-v1',
    'task': json.loads((root / 'source.lock.json').read_text(encoding='utf-8'))['task'],
    'generated_utc': datetime.now(timezone.utc).isoformat(),
    'upstream': {'source': str(upstream.relative_to(root)).replace('\\', '/'),
                 'sha256': hashlib.sha256(original.encode('utf-8')).hexdigest(),
                 'note': 'run_task.py prepare 生成的 TASK.md，未适配版本'},
    'rules': hits,
    'changed_line_count': len(changed),
    'diff': diff,
    'result_sha256': hashlib.sha256(adapted.encode('utf-8')).hexdigest(),
    'prompt_sha256': hashlib.sha256(existing.encode('utf-8')).hexdigest(),
    'verified_identical': adapted == existing,
    'allowlist_check': {'only_two_rules_applied': [h['occurrences'] for h in hits] == [1, 1],
                        'host_path_leaks': leaks},
}
(out := root / 'task' / 'prompt-adaptation.json').write_text(
    json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

assert payload['verified_identical'], 'adapted prompt differs from frozen prompt.txt'
assert payload['allowlist_check']['only_two_rules_applied'], hits
assert not leaks, leaks
print(json.dumps({'task': payload['task'], 'source': payload['upstream']['source'],
                  'occurrences': [h['occurrences'] for h in hits],
                  'changed_lines': len(changed), 'identical': True}, ensure_ascii=False))
