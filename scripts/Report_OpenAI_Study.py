"""Replay all registered groups before producing the combined review report."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
from statistics import mean
import sys

PROJECT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(PROJECT))
from openai_study.controller import DESIGN, MAIN, SECOND, COORDINATOR
from scripts.Verify_OpenAI_Replay import audit, export
from openai_study.provider import PRICES, save
from revision.statistics import summarize

SOURCE='b1847286cadf7d64c4003619fae54841da2e2297'
SHARED=('source_sha256','dataset_sha256','temperature','max_output_tokens_per_request',
        'max_repairs','http_per_record','pacing_seconds','timeout_seconds','retries',
        'python','provider','api','seed_parameter_sent','policy')
METRICS=('APM','RBM','HBM','IFR','RTC','constraint_pass','violation_count',
         'repair_rounds','tool_calls','http_requests','system_wall_seconds')


def validate(groups):
    reference=groups['main-v1']['identity']
    for study,version,count in DESIGN:
        r=groups[version];i=r['identity']
        if (r['status']!='complete' or r['completed']!=count or r['expected']!=count
                or r['interrupted'] or r['evidence_mode']!='live' or r['study']!=study):
            raise ValueError('Complete live grid required: '+version)
        if i['code_commit']!=SOURCE or i['model']!=(SECOND if study=='second_model' else MAIN):
            raise ValueError('Registered model or source differs: '+version)
        if i['coordinator_model']!=(COORDINATOR if study=='strong_coordinator' else None):
            raise ValueError('Registered coordinator differs: '+version)
        if any(i[k]!=reference[k] for k in SHARED):
            raise ValueError('Shared generation policy differs: '+version)
        cases={c['case_id'] for c in i['cases']}
        full_cases={c['case_id']:c for c in reference['cases']}
        if any(c!=full_cases.get(c['case_id']) for c in i['cases']):
            raise ValueError('Matched case definitions differ: '+version)
        expected={f'H{n:02}' for n in range(1,21)}
        if study=='main':expected|={f'G{n:02}' for n in range(1,21)}
        if cases!=expected or i['seeds']!=[11,22,33] or i['seed_parameter_sent'] is not False:
            raise ValueError('Case grid or repetition policy differs: '+version)
        conditions=['without_feasibility','without_repair'] if study=='ablation' else ['strong_coordinator'] if study=='strong_coordinator' else ['baseline','treatment']
        if i['conditions']!=conditions:
            raise ValueError('Registered conditions differ: '+version)
    return True


def matched(reference, variant, condition):
    a=[dict(r,condition='full_team') for r in reference['rows']
       if r['condition']=='treatment' and r['case_id'].startswith('H')]
    b=[r for r in variant['rows'] if r['condition']==condition]
    return {m:summarize(a+b,m,conditions=('full_team',condition),
                       expected_cases=[f'H{n:02}' for n in range(1,21)]) for m in METRICS}


def resources(directory):
    input_tokens=output_tokens=0;cost=0.;unknown=0;http=0
    errors=Counter(); stages=Counter(); per_attempt=[]
    for record in directory.glob('*/record.json'):
        row=json.loads(record.read_text());error=row['result']['error']
        if error:errors[error['type']+': '+error['message']]+=1
        events=[json.loads(line) for line in (record.parent/'events.jsonl').read_text().splitlines()]
        requests={e['number']:e for e in events if e['kind']=='http_request'}
        responses={e['number']:e for e in events if e['kind']=='http_response'}
        attempt_cost=0.;attempt_missing=0
        http+=len(requests)
        for number,request in requests.items():
            usage=responses.get(number,{}).get('body',{}).get('usage') or {}
            if not all(type(usage.get(k)) is int for k in ('input_tokens','output_tokens')):
                unknown+=1;attempt_missing+=1;continue
            a,b=usage['input_tokens'],usage['output_tokens'];input_tokens+=a;output_tokens+=b
            p=PRICES[request['model']];priced=(a*p[0]+b*p[1])/1e6
            cost+=priced;attempt_cost+=priced
        stages.update(e['stage'] for e in events if e['kind']=='agent_started')
        rounds=row['result']['rounds']
        per_attempt.append({'record':record.parent.name,'case_id':row['case_id'],
            'condition':row['condition'],'repetition':row['seed'],
            'success':row['result']['success'],'http_requests':len(requests),
            'error_type':error['type'] if error else None,
            'error_stage':error['stage'] if error else None,
            'conservative_usage_cost_usd':attempt_cost,'requests_without_usage':attempt_missing,
            'wall_seconds':row['system_wall_seconds'],'pacing_seconds':row['pacing_wait_seconds'],
            'wall_minus_pacing_seconds':row['system_wall_seconds']-row['pacing_wait_seconds'],
            'repair_rounds':row['result']['repair_rounds'],
            'rules_fixed':sum(len(r['fixed_since_previous']) for r in rounds),
            'rules_introduced':sum(len(r['introduced_since_previous']) for r in rounds)})
    return {'http_requests':http,'input_tokens':input_tokens,'output_tokens':output_tokens,
            'conservative_usage_cost_usd':cost,'requests_without_usage':unknown,
            'errors':dict(errors),'stages':dict(stages),'per_attempt':per_attempt,
            'note':'Usage priced without caching discounts; not a billing invoice. Missing usage is not free.'}


def report(root,destination,project=PROJECT):
    groups={version:audit(root/version,project) for _,version,_ in DESIGN}
    validate(groups)  # No comparative output is written for an incomplete study.
    reports={version:export(root/version,project=project) for _,version,_ in DESIGN}
    comparisons={c:matched(groups['main-v1'],groups[v],c) for c,v in (
        ('without_feasibility','ablation-v1'),('without_repair','ablation-v1'),
        ('strong_coordinator','coordinator-v1'))}
    costs={v:resources(root/v) for _,v,_ in DESIGN}
    destination.mkdir(parents=True,exist_ok=True)
    payload={'status':'all_540_live_attempts_complete_and_replayed','source_commit':SOURCE,
             'provider':'OpenAI','repetitions_are_api_seeds':False,
             'groups':reports,'component_and_coordinator_comparisons':comparisons,'resources':costs,
             'submission_limitations':['Restaurant permission pending','Shopping source terms unresolved'],
             'historical_gemini_results_pooled':False}
    save(destination/'STUDY_SUMMARY.json',payload)
    costs_rows=[dict(grid=v,**row) for v,c in costs.items() for row in c['per_attempt']]
    with (destination/'COSTS_AND_REPAIRS.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(costs_rows[0]));writer.writeheader();writer.writerows(costs_rows)
    lines=['# Revised M6 comparison','',
        'All 540 registered OpenAI attempts are complete and independently replayed. Completed failures remain in every denominator. The original M5 V3 baseline and partial Gemini experiments are separate historical evidence.','',
        '## Main comparison','',
        '| Cases | Metric | Generalist | Full team | Team minus generalist, 95% interval |',
        '|---|---|---:|---:|---|']
    for subset,s in reports['main-v1']['statistics'].items():
        for metric in ('APM','RBM','HBM','IFR','RTC','constraint_pass'):
            value=s[metric];a=value['conditions']['baseline'];b=value['conditions']['treatment']
            paired=value['paired_second_minus_first'];ci=paired['ci95']
            lines.append(f"| {subset} | {metric} | {a['mean']:.2f} ± {a['sd_across_seed_means']:.2f} | {b['mean']:.2f} ± {b['sd_across_seed_means']:.2f} | {paired['mean_difference']:.2f} [{ci[0]:.2f}, {ci[1]:.2f}] |")
    primary=reports['main-v1']['statistics']['hard']['constraint_pass']
    delta=primary['paired_second_minus_first'];lo,hi=delta['ci95']
    if lo>0:
        interpretation='The interval favours the full team on these hard cases.'
    elif hi<0:
        interpretation='The interval favours the generalist on these hard cases.'
    else:
        interpretation='The interval includes zero, so these cases do not establish a clear advantage for either system.'
    lines+=['',f"On H01–H20, the full-team difference was {delta['mean_difference']:.2f} percentage points (95% paired interval {lo:.2f} to {hi:.2f}). {interpretation} This conclusion concerns the complete final-plan checks on this fixed dataset; it does not establish booking feasibility.",'']
    lines+=['','Values are percentages except where indicated. ± is the sample SD of the three repetition means. The API received no seed parameter. Intervals resample paired case averages, keeping all three repetitions together. SD across individual runs and exploratory sign-flip tests are in the JSON.','',
            '## Success on all three repetitions','','| Cases | Generalist | Full team |','|---|---:|---:|']
    for subset,s in reports['main-v1']['statistics'].items():
        c=s['constraint_pass']['conditions'];lines.append(f"| {subset} | {100*c['baseline']['pass3']:.1f}% | {100*c['treatment']['pass3']:.1f}% |")
    lines+=['','## Component and coordinator comparisons','','Matched H01–H20 only. Differences below are variant minus full team. They are exploratory; numerical differences alone do not establish a cause.','',
            '| Variant | Constraint pass difference | 95% interval |','|---|---:|---|']
    for variant,stats in comparisons.items():
        p=stats['constraint_pass']['paired_second_minus_first'];lo,hi=p['ci95']
        lines.append(f"| {variant} | {p['mean_difference']:.2f} | [{lo:.2f}, {hi:.2f}] |")
    lines+=['','## Second model','','The second-model grid uses the same twenty hard cases, three repetitions and both conditions. It is reported separately from the main model.','',
            '| Model | Generalist constraint pass | Full-team constraint pass |','|---|---:|---:|']
    for label,r in ((MAIN,reports['main-v1']),(SECOND,reports['second-model-v1'])):
        c=r['statistics']['hard']['constraint_pass']['conditions']
        lines.append(f"| {label} | {c['baseline']['mean']:.2f}% | {c['treatment']['mean']:.2f}% |")
    lines+=['','## Resource use','','| Grid | HTTP requests | Conservative usage cost, USD | Requests missing usage |','|---|---:|---:|---:|']
    for version,c in costs.items():lines.append(f"| {version} | {c['http_requests']} | {c['conservative_usage_cost_usd']:.4f} | {c['requests_without_usage']} |")
    lines+=['','| Main H20 system | Mean seconds per attempt | Mean priced usage, USD | Mean repair rounds |','|---|---:|---:|---:|']
    for condition in ('baseline','treatment'):
        rows=[r for r in costs['main-v1']['per_attempt'] if r['condition']==condition and r['case_id'].startswith('H')]
        lines.append(f"| {condition} | {mean(r['wall_seconds'] for r in rows):.2f} | {mean(r['conservative_usage_cost_usd'] for r in rows):.5f} | {mean(r['repair_rounds'] for r in rows):.2f} |")
    lines+=['','Costs use the published snapshot prices and observed token counts, ignoring caching discounts. They exclude development pilots and are not invoices. Requests without usage may still incur cost. Latency includes sequential model work and the fixed pacing; per-attempt wall times are saved.','',
            '## Failures and limitations','','Each grid summary includes exclusive failure counts, all overlapping rule violations, real saved examples and service or request-limit errors. A no-output failure is counted as a failed attempt. Constraint labels describe observed outcomes; component comparisons are needed before attributing them to a design choice.','',
            'Checks use straight-line distances and historical hotel medians. They do not verify road travel, opening hours, live prices or bookings. Only twenty hard cases and three repetitions were tested. Restaurant redistribution permission and the mall source terms still need evidence from the group.','']
    lines+=['## Observed main failures','','Counts use the exclusive priority order in the protocol. The CSV retains all overlapping violations.','']
    main=reports['main-v1']
    for condition in ('baseline','treatment'):
        counts=main['failure_counts'][condition]
        lines.extend([f'### {condition}',''])
        if not counts:lines+=['No failed final plans were observed in this condition.','']
        for label,count in counts.items():
            example=main['failure_examples'][condition+'/'+label]
            lines.append(f"- **{label}: {count} attempts.** Example: `{example['record']}`.")
            if example['error']:
                lines.append(f"  Recorded error: {example['error']['type']} in {example['error']['stage']}: {example['error']['message']}.")
            for violation in example['violations'][:3]:
                lines.append('  '+json.dumps(violation,ensure_ascii=False))
            if example['plan']:
                lines.append('  Saved plan: `'+json.dumps(example['plan'],ensure_ascii=False)+'`.')
            lines.append('')
    repeat_path=root/'repeatability-v1/analysis/SUMMARY.json'
    if repeat_path.exists():
        checked=json.loads(repeat_path.read_text())['seed_check']
        lines+=['## Limited repeatability check','',
            f"G01 was run twice with the same OpenAI configuration. Both readable: {checked['both_readable']}; same plan: {checked['same_plan']}. No API seed was sent. This pair is outside the 540 attempts and does not establish general determinism.",'']
    lines+=['## Failure mechanism and next change','','The following checks use the matched hard cases. Failure labels describe outcomes; the component removals provide the design check.','']
    fixes={
        'no_output':'First test a stop rule for repeated identical searches and a bounded handover to the final response. Keep the existing failed attempts unchanged.',
        'distance':'First test repair logic that replaces the leg causing the largest route excess, using the existing coordinate and nearby-search tools.',
        'budget':'First test explicit hotel price times nights and category checks when selecting candidates, before assembling a full plan.',
        'preference':'First test a running count of remaining interest quotas and available slots during activity selection.',
        'repeated_place':'First test an explicit used-activity list shared across drafting and repairs.',
        'invented_place':'First test selecting IDs only from the returned candidate set.',
        'grounding':'First test selecting IDs only from the returned candidate set.'}
    hard_rows=[r for r in groups['main-v1']['rows'] if r['case_id'].startswith('H')]
    for condition in ('baseline','treatment'):
        failed=Counter(r['primary_failure_label'] for r in hard_rows if r['condition']==condition and r['primary_failure_label'])
        if not failed:continue
        label,count=failed.most_common(1)[0]
        lines.append(f"For {condition}, the most common hard-case label was {label}: {count}/60 attempts. "+fixes.get(label,'First inspect the saved invalid fields and test a stricter structured handover.'))
        if label=='no_output':
            errors=Counter((r['error_type'],r['error_stage']) for r in costs['main-v1']['per_attempt']
                           if r['condition']==condition and r['case_id'].startswith('H') and r['error_type'])
            lines.append('Recorded error stages: '+('; '.join(f'{kind} at {stage}: {n}' for (kind,stage),n in errors.items()) or 'none')+'. A missing required-stage response prevents a final plan; this is a workflow failure rather than a measured distance or budget violation.')
        lines.append('')
    full_counts=Counter(r['primary_failure_label'] for r in hard_rows if r['condition']=='treatment' and r['primary_failure_label'])
    if full_counts:
        dominant,_=full_counts.most_common(1)[0]
        for variant in ('without_feasibility','without_repair'):
            variant_count=sum(r['condition']==variant and r['primary_failure_label']==dominant for r in groups['ablation-v1']['rows'])
            p=comparisons[variant]['constraint_pass']['paired_second_minus_first'];lo,hi=p['ci95']
            support=('The full team had higher complete-plan success in this exploratory comparison.' if hi<0 else
                     'The variant had higher complete-plan success in this exploratory comparison.' if lo>0 else
                     'The success interval includes zero, so the component explanation remains inconclusive.')
            lines.append(f"For the team's main label {dominant}, full team: {full_counts[dominant]}/60; {variant}: {variant_count}/60. The variant-minus-full success difference was {p['mean_difference']:.2f} points [{lo:.2f}, {hi:.2f}]. {support} This does not isolate a causal mechanism for every labelled failure.")
            lines.append('')
    lines+=['Per-attempt costs, measured pacing, repair counts and counts of fixed or introduced rule failures are in `COSTS_AND_REPAIRS.csv`. These rule counts do not include search-grounding errors as additional travel constraints.','']
    (destination/'M6_REVISED_RESULTS.md').write_text('\n'.join(lines))
    return payload['status']


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('--destination',type=Path,required=True)
    args=p.parse_args();print(report(args.root,args.destination))
