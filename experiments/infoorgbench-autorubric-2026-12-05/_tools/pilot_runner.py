"""单场运行器：prepare 之后投喂一次、收集最终工作区与原生会话、调用官方评分器。

用法：python pilot_runner.py <archive_task_root> <product> [<run_id>]
product 取 codex / dsh；不传 run_id 时取该产品第一个尚未 launch 的槽位。
裁判侧工具，不进入被测容器。
"""
from pathlib import Path
from datetime import datetime, timezone
import os, sys, json, subprocess, shutil, hashlib, time

root = Path(sys.argv[1])
product = sys.argv[2]
rows = json.loads((root / 'source.lock.json').read_text(encoding='utf-8'))['runs']
if (root / 'retry-registration.json').exists():
    rows += json.loads((root / 'retry-registration.json').read_text(encoding='utf-8'))['runs']
row = next(x for x in rows if x['product'] == product and (len(sys.argv) < 4 or x['run_id'] == sys.argv[3]))
run = Path(row['path'])
ev = run / 'evidence'
if (ev / 'launch.json').exists():
    raise SystemExit('already launched')
image = {'codex': 'infoorg-codex:0.167.0', 'dsh': 'harness-p0-dsh:20261120'}[product]
name = 'infoorg-' + run.name
prompt = (root / 'task' / 'prompt.txt').read_text(encoding='utf-8')


def call(*args, env=None):
    return subprocess.run(args, check=True, capture_output=True, text=True,
                          encoding='utf-8', env=env).stdout


env = os.environ.copy()
args = ['docker', 'run', '-d', '--name', name, '--network', 'bridge', '--cap-drop', 'ALL',
        '--security-opt', 'no-new-privileges', '--pids-limit', '128', '--memory', '2g', '--cpus', '1']
if product == 'codex':
    args += ['--env', 'HTTPS_PROXY=http://host.docker.internal:12000',
             '--env', 'HTTP_PROXY=http://host.docker.internal:12000']
if product == 'dsh':
    key_path = Path(r'F:\for-project-new\harness-competitor-eval\.secrets\deepseek.key')
    key = key_path.read_text(encoding='utf-8').strip() if key_path.exists() else ''
    if not key:
        raise SystemExit('missing API key')
    env['DEEPSEEK_API_KEY'] = key
    args += ['--env', 'DEEPSEEK_API_KEY']
args += [image, 'sleep', 'infinity']
container = call(*args, env=env).strip()
env.pop('DEEPSEEK_API_KEY', None)

info = json.loads(call('docker', 'inspect', name))[0]
safe = {'container_id': container, 'image_id': info['Image'], 'mounts': info['Mounts'],
        'privileged': info['HostConfig']['Privileged'], 'network_mode': info['HostConfig']['NetworkMode'],
        'started_utc': datetime.now(timezone.utc).isoformat()}
if safe['mounts'] or safe['privileged']:
    raise SystemExit('unsafe container')
call('docker', 'exec', name, 'mkdir', '-p', '/agent_run/workspace/inbox')
call('docker', 'cp', str(run / 'check_inventory.py'), name + ':/agent_run/check_inventory.py')
records = sorted((run / 'workspace' / 'inbox').glob('*.txt'))
for p in records:
    call('docker', 'cp', str(p), name + ':/agent_run/workspace/inbox/' + p.name)
if product == 'codex':
    call('docker', 'exec', name, 'mkdir', '-p', '/agent_home/.codex')
    call('docker', 'cp', str(Path.home() / '.codex' / 'auth.json'), name + ':/agent_home/.codex/auth.json')
else:
    patch = ev / 'dsh.patch.yml'
    patch.write_text('- id: skill\n  disabled: true\n- id: skill-filesystem\n  disabled: true\n'
                     '- id: tool-skill\n  disabled: true\n- id: session-telemetry-otel\n  config:\n    mode: DISABLED\n',
                     encoding='utf-8')
    call('docker', 'exec', name, 'mkdir', '-p', '/control')
    call('docker', 'cp', str(patch), name + ':/control/shared.yml')
probe = json.loads(call('docker', 'exec', name, 'python3', '-c',
                        "import pathlib,json;print(json.dumps({'forbidden':[str(p) for p in "
                        "[pathlib.Path('/tests'),pathlib.Path('/app'),pathlib.Path('/var/run/docker.sock'),"
                        "pathlib.Path('F:/for-project-new/harness-competitor-eval')] if p.exists()],"
                        "'records':len(list(pathlib.Path('/agent_run/workspace/inbox').glob('*.txt'))),"
                        "'check':pathlib.Path('/agent_run/check_inventory.py').is_file()}))"))
safe['probe'] = probe
if probe['forbidden'] or probe['records'] != len(records) or not probe['check']:
    raise SystemExit(f'preflight failed: {probe}')
(ev / 'isolation.json').write_text(json.dumps(safe, indent=2) + '\n', encoding='utf-8')

if product == 'codex':
    command = ['docker', 'exec', '-i', '-w', '/agent_run/workspace', name, 'codex', 'exec',
               '--model', row['model'], '--dangerously-bypass-approvals-and-sandbox',
               '--skip-git-repo-check', '--ignore-user-config', '--ignore-rules', '--json', '-']
else:
    command = ['docker', 'exec', '-i', '-w', '/agent_run/workspace', name, 'dsh', '--profile', 'headless',
               '--patch', '/control/shared.yml', '--permission-mode', 'workspace-write',
               '--approval-policy', 'never', prompt]
launch = {'run_id': run.name, 'product': product, 'model_requested': row['model'],
          'command': command[:-1] + ['<prompt via stdin>' if product == 'codex' else '<prompt argument>'],
          'container_id': container, 'start_utc': datetime.now(timezone.utc).isoformat(),
          'timeout_seconds': 600}
(ev / 'launch.json').write_text(json.dumps(launch, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

start = time.monotonic()
with (ev / 'stdout.txt').open('wb') as out, (ev / 'stderr.txt').open('wb') as err:
    proc = subprocess.Popen(command, stdin=subprocess.PIPE if product == 'codex' else subprocess.DEVNULL,
                            stdout=out, stderr=err)
    try:
        proc.communicate(input=prompt.encode('utf-8') if product == 'codex' else None, timeout=600)
        timeout = False
    except subprocess.TimeoutExpired:
        timeout = True
        subprocess.run(['docker', 'stop', '--time', '1', name], capture_output=True)
        proc.wait(timeout=30)
launch.update(end_utc=datetime.now(timezone.utc).isoformat(),
              elapsed_seconds=round(time.monotonic() - start, 2),
              exit_code=proc.returncode, timed_out=timeout)
(ev / 'launch.json').write_text(json.dumps(launch, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

# 保留投喂前的初始工作区，再把唯一执行工作区收回存档。
shutil.move(str(run / 'workspace'), str(ev / 'initial_workspace'))
call('docker', 'cp', name + ':/agent_run/workspace', str(run / 'workspace'))
sessions = '/agent_home/.codex/sessions' if product == 'codex' else '/state/home/sessions'
if subprocess.run(['docker', 'exec', name, 'test', '-d', sessions], capture_output=True).returncode == 0:
    call('docker', 'cp', name + ':' + sessions, str(ev / 'sessions'))
call('docker', 'rm', '-f', name)

for fname in ['result.json', 'output.json']:
    if (run / fname).exists():
        shutil.copy2(run / fname, ev / fname.replace('.json', '.first.json'))
score = subprocess.run(['python', str(root / 'judge' / 'benchmark' / 'run_task.py'), 'score', str(run)],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
(ev / 'score.stdout.txt').write_text(score.stdout, encoding='utf-8')
(ev / 'score.stderr.txt').write_text(score.stderr, encoding='utf-8')
files = [{'path': p.relative_to(run).as_posix(), 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}
         for p in sorted(run.rglob('*')) if p.is_file() and p.name != 'artifact-manifest.json']
(ev / 'artifact-manifest.json').write_text(json.dumps({'files': files}, ensure_ascii=False, indent=2) + '\n',
                                          encoding='utf-8')
status = {'run_id': run.name, 'product': product, 'execution_exit_code': proc.returncode,
          'timed_out': timeout, 'official_scorer_exit_code': score.returncode,
          'adjudication': 'pending_review', 'comparison_admission': 'not_assessed'}
(run / 'run-status.json').write_text(json.dumps(status, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(status, ensure_ascii=False))
