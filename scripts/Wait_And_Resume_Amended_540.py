"""One bounded resumption check after the Gemini daily quota reset."""
from datetime import datetime, timezone
import hashlib
import fcntl
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path('/content/drive/MyDrive/Riyadh_Review_Revision')
PROJECT=Path('/content/Riyadh_Review_Revision')
AT=datetime.fromisoformat('2026-11-29T08:00:30+00:00')
RUNNER_SHA='ecf9730a0f128f00c003d068a80ae3ac5304cfa7af18ff23d55fe766d6b06691'
VERSIONS=['main-v2','second-model-v1','ablation-v1','coordinator-v1']


def status(state, **extra):
    row={'state':state,'at_utc':datetime.now(timezone.utc).isoformat(),
         'scheduled_utc':AT.isoformat(),'maximum_resumptions':1,**extra}
    path=ROOT/'amended_540_reset_status.json'
    temp=path.with_suffix('.tmp');temp.write_text(json.dumps(row,indent=2)+'\n');temp.replace(path)
    print('RESET_RESUMPTION',json.dumps(row),flush=True)


def resume_once():
    consumed=ROOT/'amended_540_reset_consumed.json'
    if consumed.exists():
        print('This one-time reset resumption has already been used',flush=True);return
    status('waiting_for_daily_reset')
    while datetime.now(timezone.utc)<AT:
        time.sleep(max(0,min(30,(AT-datetime.now(timezone.utc)).total_seconds())))
    # The normal queue owns any live attempt. Wait for it; never interrupt it.
    while True:
        lines=subprocess.check_output(['ps','-eo','pid,args'],text=True).splitlines()
        active=[x.split()[0] for x in lines if any(q in x for q in
            ['Resume_Amended_Study_540.py','Continue_Review_Study_v2.py --controller',
             'Review_Controller_v5.py --project','Run_Review_Priority.py --project'])]
        if not active:break
        status('waiting_for_active_queue',worker_pids=active);time.sleep(30)
    pending=[str(p) for v in VERSIONS for p in (ROOT/v).glob('*')
             if p.is_dir() and (p/'events.jsonl').exists() and not (p/'record.json').exists()]
    if pending:
        status('inspection_required',unfinished=pending);return
    previous=json.loads((ROOT/'amended_540_status.json').read_text())
    if previous['state']=='selected_groups_saved_audit_required':
        status('selected_groups_already_saved');return
    if previous['state']!='bounded_sequence_finished_incomplete':
        status('inspection_required',previous_state=previous['state']);return
    # A resource cap is separate from a provider quota: do not bypass it.
    for stage,group in [('main','all'),('ablation','hard'),('second_model','hard'),('strong_coordinator','hard')]:
        p=ROOT/('continuation_v2_'+stage+'_'+group+'_status.json')
        if p.exists():
            s=json.loads(p.read_text())
            if s.get('state')=='inspection_required' or s.get('controller_state')=='request_limit_reached':
                status('inspection_required',stage=stage,supervisor=s);return
    runner=ROOT/'Resume_Amended_Study_540.py'
    assert hashlib.sha256(runner.read_bytes()).hexdigest()==RUNNER_SHA
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=PROJECT,text=True).strip()=='797621176f2148d804d111437713a7c1c3d899b8'
    consumed.write_text(json.dumps({'at_utc':datetime.now(timezone.utc).isoformat(),'scheduled_utc':AT.isoformat(),'runner_sha256':RUNNER_SHA},indent=2)+'\n')
    status('resuming_once_with_readiness_checks')
    result=subprocess.run([sys.executable,str(runner)],cwd=PROJECT,check=False)
    status('bounded_resumption_finished',returncode=result.returncode)


def main():
    with (ROOT/'amended_540_reset.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        resume_once()


if __name__=='__main__':main()
