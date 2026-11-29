"""One worker, one spending ledger, and append-only completed attempts."""
import argparse
import fcntl
import json
from pathlib import Path
import time

from .provider import DollarLedger, OpenAIClient, save
from .run import Experiment, ROOT, now
from .verify import export

MAIN = 'gpt-4.1-mini-2025-04-14'
SECOND = 'gpt-4o-mini-2024-07-18'
COORDINATOR = 'gpt-4.1-2025-04-14'
DESIGN = [('main', 'main-v1', 240), ('ablation', 'ablation-v1', 120),
          ('second_model', 'second-model-v1', 120), ('strong_coordinator', 'coordinator-v1', 60)]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--key-file', type=Path, required=True)
    parser.add_argument('--ledger', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    lock = (args.output/'worker.lock').open('a')
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    ledger = DollarLedger(args.ledger, 4.50)
    backend = OpenAIClient(args.key_file.read_text().strip(), 32400, ledger=ledger)
    status = {'started': now(), 'provider':'OpenAI', 'target':540, 'state':'running', 'groups':{}}
    save(args.output/'STATUS.json', status)
    try:
        repeat_check = Experiment(args.output, 'repeatability-v1', backend, MAIN, study='seed_check')
        checked = repeat_check.run(2)
        if any(r['result']['error'] and r['result']['error']['type']=='ServiceError' for r in checked):
            status['state']='stopped_during_repeatability_check'; return
        export(repeat_check.root)
        for study, version, expected in DESIGN:
            experiment = Experiment(args.output, version, backend, MAIN, study=study,
                                    second_model=SECOND, coordinator_model=COORDINATOR)
            while True:
                if (args.output/'STOP_AFTER_RECORD').exists():
                    status['state']='paused_at_record_boundary'; return
                rows = experiment.run(1)
                completed = len(list(experiment.root.glob('*/record.sha256')))
                status['groups'][version]={'completed':completed,'expected':expected}
                status.update(updated=now(), conservative_cost_usd=ledger.used, http_requests_this_session=backend.count)
                save(args.output/'STATUS.json', status)
                if rows:
                    error=rows[-1]['result']['error']
                    if error and (error['type']=='ServiceError' or 'dollar cap' in error['message'].lower()):
                        status.update(state='stopped_for_service_or_spending_limit', error=error)
                        return
                if completed == expected:
                    export(experiment.root)
                    break
                if not rows:
                    raise RuntimeError('No progress; preserve evidence and inspect before resuming')
        status['state']='all_540_complete'
    except Exception as error:
        status.update(state='stopped_for_review', error={'type':type(error).__name__, 'message':backend.sanitize(str(error))})
        raise
    finally:
        status.update(updated=now(), conservative_cost_usd=ledger.used)
        save(args.output/'STATUS.json', status)
        fcntl.flock(lock, fcntl.LOCK_UN)


if __name__ == '__main__': main()
