"""Report the predefined complete G20 group without claiming the H20 study is done."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

PROJECT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(PROJECT))
from scripts.Verify_OpenAI_Replay import audit
from revision.statistics import summarize
from openai_study.provider import save

METRICS=('APM','RBM','HBM','IFR','RTC','constraint_pass','violation_count','repair_rounds','tool_calls','http_requests','system_wall_seconds')


def report(directory,destination,project=PROJECT):
    result=audit(directory,project)
    identity=result['identity']
    if (result['evidence_mode']!='live' or result['study']!='main'
            or identity['code_commit']!='b1847286cadf7d64c4003619fae54841da2e2297'
            or identity['model']!='gpt-4.1-mini-2025-04-14'
            or identity['seed_parameter_sent'] is not False):
        raise ValueError('Registered live OpenAI main study required')
    cases=[f'G{n:02}' for n in range(1,21)]
    rows=[r for r in result['rows'] if r['case_id'].startswith('G')]
    statistics={m:summarize(rows,m,expected_cases=cases) for m in METRICS}
    # A fully identified local setup incident affected both conditions at G16/22.
    # Keep all primary records; this explicitly post-hoc check removes the whole
    # case and all three repetitions from both conditions, not selected failures.
    sensitivity_rows=[r for r in rows if r['case_id']!='G16']
    sensitivity={m:summarize(sensitivity_rows,m,expected_cases=[c for c in cases if c!='G16'])
                 for m in ('IFR','constraint_pass')}
    payload={'status':'predefined_original_group_complete_and_replayed','group':'G01-G20',
             'completed_group_attempts':len(rows),'required_group_attempts':120,
             'whole_study_complete':False,'whole_study_target':540,
             'source_commit':identity['code_commit'],'model':identity['model'],
             'repetition_labels_are_api_seeds':False,'statistics':statistics,
             'posthoc_setup_sensitivity':{'removed_case':'G16','removed_attempts':6,
                 'reason':'Two local recovery connectivity failures affected repetition 22. Exclude all three repetitions from both systems only for this sensitivity check.',
                 'primary_records_removed':False,'statistics':sensitivity},
             'primary_failure_counts':{k:dict(Counter(r['primary_failure_label'] for r in rows if r['condition']==k and r['primary_failure_label'])) for k in ('baseline','treatment')},
             'numeric_replay':result['numeric_replay']}
    destination=Path(destination);destination.mkdir(parents=True,exist_ok=True)
    save(destination/'ORIGINAL_GROUP.json',payload)
    lines=['# Completed original-case comparison','',
        'This is the complete predefined G01–G20 group: twenty cases, three repetitions and two systems, giving 120 attempts. The harder cases and secondary comparisons are still running. This report does not claim completion of the full 540-attempt study. The historical M5 V3 baseline remains separate.','',
        '| Metric | Generalist mean ± SD | Full team mean ± SD | Team minus generalist, 95% paired interval |',
        '|---|---:|---:|---|']
    for metric in METRICS:
        s=statistics[metric];a=s['conditions']['baseline'];b=s['conditions']['treatment'];p=s['paired_second_minus_first'];lo,hi=p['ci95']
        lines.append(f"| {metric} | {a['mean']:.3f} ± {a['sd_across_seed_means']:.3f} | {b['mean']:.3f} ± {b['sd_across_seed_means']:.3f} | {p['mean_difference']:.3f} [{lo:.3f}, {hi:.3f}] |")
    lines+=['','SD is across the three repetition means. No API seed was sent. Intervals resample paired case averages while keeping all three repetitions together. Binary scores are percentages; time is seconds; other counts retain their natural units.','',
            '## Success on all three repetitions','','| Outcome | Generalist | Full team |','|---|---:|---:|']
    for metric in ('IFR','constraint_pass'):
        s=statistics[metric]['conditions'];lines.append(f"| {metric} | {100*s['baseline']['pass3']:.2f}% | {100*s['treatment']['pass3']:.2f}% |")
    lines+=['','## Known setup incident and sensitivity check','',
        'Two G16 repetition-22 attempts failed immediately when the recovery process lacked internet access. Both remain in the primary table. To check their influence, this explicitly post-hoc sensitivity analysis excludes G16 entirely: all three repetitions from both systems, six attempts. It does not delete data or replace the primary results. G16 also contains a separate connection timeout in the generalist repetition 11. This whole-case sensitivity removes those transport effects together; it does not isolate the effect of the two setup failures alone.','',
        '| Outcome without G16 | Generalist | Full team | Difference and 95% interval |','|---|---:|---:|---|']
    for metric,s in sensitivity.items():
        a=s['conditions']['baseline'];b=s['conditions']['treatment'];p=s['paired_second_minus_first'];lo,hi=p['ci95']
        lines.append(f"| {metric} | {a['mean']:.3f}% | {b['mean']:.3f}% | {p['mean_difference']:.3f} [{lo:.3f}, {hi:.3f}] |")
    p=statistics['constraint_pass']['paired_second_minus_first'];lo,hi=p['ci95']
    conclusion=('The interval includes zero, so the original group does not establish a clear success advantage.' if lo<=0<=hi else
                'The interval excludes zero on this original-case group; the setup sensitivity and hard-case results still need to be read alongside it.')
    lines+=['',conclusion+' These original requests have no new distance, hotel-cost or balanced-interest limits. The harder-case group is needed to address those questions. No result here is used to tune the held-out hard-case prompts.','']
    (destination/'ORIGINAL_GROUP.md').write_text('\n'.join(lines))
    return {k:payload[k] for k in ('status','completed_group_attempts','whole_study_complete')}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('directory',type=Path);p.add_argument('--destination',type=Path,required=True)
    args=p.parse_args();print(json.dumps(report(args.directory,args.destination)))
