"""Independent cross-platform replay; raw hashes and rule decisions stay exact."""
import argparse
import json
from pathlib import Path
import sys

PROJECT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(PROJECT))
from openai_study import verify
from scripts.Verify_Study_Replay import RouteComparison


def _replay(operation,directory,project):
    for path in Path(directory).glob('*/events.jsonl'):
        if not (path.parent/'record.sha256').exists():continue
        events=[json.loads(line) for line in path.read_text().splitlines()]
        requested={e['number']:e['model'] for e in events if e['kind']=='http_request'}
        for event in events:
            if event['kind']=='http_response' and event['status']==200:
                returned=event.get('body',{}).get('model')
                if returned is not None and returned!=requested[event['number']]:
                    raise ValueError('Returned provider model differs from the requested snapshot')
    comparison=RouteComparison()
    original_evaluate,original_tools=verify.evaluate,verify.Tools
    class ComparedDict(dict):
        def __eq__(self,other):return comparison.equal(self,other)
        def __ne__(self,other):return not self.__eq__(other)
    def evaluate(*args,**kwargs):return ComparedDict(original_evaluate(*args,**kwargs))
    class Tools(original_tools):
        def call(self,*args,**kwargs):
            value=super().call(*args,**kwargs)
            return ComparedDict(value) if isinstance(value,dict) else value
    verify.evaluate,verify.Tools=evaluate,Tools
    try:result=operation(directory,project=project)
    finally:verify.evaluate,verify.Tools=original_evaluate,original_tools
    result['numeric_replay']={'tolerance_route_km':comparison.tolerance_km,
                             'rounding_comparisons':comparison.rounding_comparisons,
                             'maximum_difference_km':comparison.maximum_difference_km,
                             'scope':'Calculated route km only; all hashes, scores and rule decisions exact'}
    return result


def audit(directory,project=PROJECT):
    return _replay(verify.audit,directory,project)


def export(directory,project=PROJECT):
    return _replay(verify.export,directory,project)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('directory',type=Path);args=p.parse_args()
    result=audit(args.directory)
    print(result['status'],result['completed'],result['expected'],result['numeric_replay'])
