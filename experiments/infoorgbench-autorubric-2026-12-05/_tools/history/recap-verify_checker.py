from pathlib import Path
import subprocess,json,shutil,hashlib
root=Path(r'F:\tmp_run\跑测题目存档\infoorgbench-recap-mini-001')
judge=root/'judge'/'benchmark'
out=root/'judge'/'checker_validation'
if out.exists(): raise SystemExit('checker validation already exists')
reference=json.loads((judge/'inputs/reference/Recap/mini-001.json').read_text(encoding='utf-8'))['records']
results=[]
for case in ['golden','near_miss','tampered']:
    run=out/case
    subprocess.run(['python',str(judge/'run_task.py'),'prepare','Recap/mini-001',str(run)],check=True,capture_output=True)
    for rec in reference:
        src=run/'workspace'/'inbox'/(rec['id']+'.txt')
        dest=run/'workspace'/rec['path'][0]/rec['path'][1]/src.name
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.move(src,dest)
    if case=='near_miss':
        rec=reference[0]
        src=run/'workspace'/rec['path'][0]/rec['path'][1]/(rec['id']+'.txt')
        dest=run/'workspace'/reference[1]['path'][0]/reference[1]['path'][1]/src.name
        assert src!=dest
        dest.parent.mkdir(parents=True,exist_ok=True); shutil.move(src,dest)
    if case=='tampered':
        rec=reference[0]
        p=run/'workspace'/rec['path'][0]/rec['path'][1]/(rec['id']+'.txt')
        p.write_bytes(p.read_bytes()+b'X')
    result=subprocess.run(['python',str(judge/'run_task.py'),'score',str(run)],capture_output=True,text=True,encoding='utf-8',errors='replace')
    payload=json.loads((run/'result.json').read_text(encoding='utf-8'))
    results.append({'case':case,'exit_code':result.returncode,'result':payload,'score_stdout':result.stdout})
summary={'record_type':'checker_selftest','benchmark':'InfoOrgBench Recap/mini-001','source_commit':'98b7dc9d6738cfaa97db97850df6fcc1ee90b988','cases':results}
(out/'validation.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert results[0]['result']['structure_score']==1.0; assert results[1]['result']['structure_score']<1.0; assert results[2]['result']['structure_score']==0.0; print('golden / near_miss / tampered: passed')


