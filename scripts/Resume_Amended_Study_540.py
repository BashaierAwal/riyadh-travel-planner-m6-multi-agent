"""Run the amended groups using the unchanged bounded Gemini supervisor."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from datetime import datetime, timezone

ROOT = Path('/content/drive/MyDrive/Riyadh_Review_Revision')
PROJECT = Path('/content/Riyadh_Review_Revision')
COMMIT = '797621176f2148d804d111437713a7c1c3d899b8'
FILES = {'Review_Controller_v5.py': 'a13507ca7b2af66716e53497028e7788b73571a44f490ac1dbcf1a8b4106f5ee',
         'Run_Review_Priority.py': 'c95bc39ceb2fc45e01aee8e34e2a49ce489eea67194aad89859bd7edb243f7dc',
         'Continue_Review_Study_v2.py': '4eed1de4a2d720fad6dc153d020873f561644688189bd08797ffb2ccb24570fd'}
GROUPS = [('second_model', 'second-model-v1', 'hard', 120),
          ('ablation', 'ablation-v1', 'hard', 120),
          ('strong_coordinator', 'coordinator-v1', 'hard', 60),
          ('main', 'main-v2', 'all', 240)]


def rows(version):
    return [json.loads(p.read_text()) for p in (ROOT/version).glob('*/record.json')]


def pending():
    return [str(p) for _, version, _, _ in GROUPS for p in (ROOT/version).glob('*')
            if p.is_dir() and (p/'events.jsonl').exists() and not (p/'record.json').exists()]


def selected(version, group):
    return sum(group == 'all' or r['case_id'].startswith('H') for r in rows(version))


def save(state, **extra):
    value = {'state': state, 'at_utc': datetime.now(timezone.utc).isoformat(),
             'selected_saved': sum(selected(v,g) for _,v,g,_ in GROUPS),
             'selected_expected': 540, **extra}
    path = ROOT/'amended_540_status.json'
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(value, indent=2)+'\n')
    temp.replace(path)
    print('AMENDED_STUDY', json.dumps(value), flush=True)


def main():
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=PROJECT,text=True).strip() == COMMIT
    for name, expected in FILES.items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == expected, name
    assert not pending(), 'Inspect an unfinished attempt before resuming'
    for stage, version, group, expected in GROUPS:
        if selected(version,group) >= expected:
            continue
        save('checking_and_resuming', stage=stage, group=group)
        command = [sys.executable, str(ROOT/'Continue_Review_Study_v2.py'),
                   '--controller', str(ROOT/'Review_Controller_v5.py'),
                   '--priority-worker', str(ROOT/'Run_Review_Priority.py'),
                   '--project', str(PROJECT), '--output', str(ROOT),
                   '--source-commit', COMMIT, '--http-cap', '3600',
                   '--stage', stage, '--target-group', group]
        result = subprocess.run(command, cwd=PROJECT, check=False)
        if result.returncode or pending():
            save('inspection_required', stage=stage, returncode=result.returncode,
                 unfinished=pending())
            return
        status_path = ROOT/('continuation_v2_'+stage+'_'+group+'_status.json')
        status = json.loads(status_path.read_text())
        save('stage_invocation_finished', stage=stage, supervisor_state=status['state'])
        if status['state'] == 'inspection_required':
            save('inspection_required', stage=stage)
            return
    complete = all(selected(v,g) == n for _,v,g,n in GROUPS)
    save('selected_groups_saved_audit_required' if complete else 'bounded_sequence_finished_incomplete')


if __name__ == '__main__':
    main()
