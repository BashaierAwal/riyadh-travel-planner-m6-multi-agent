"""Export the amended study only after all selected groups pass evidence checks."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
from scripts.Report_Study_Group import SHARED, complete_group, compare_group, report_group
from scripts.Verify_Study_Replay import audit
from revision.run import digest, file_hash

COMMIT = '797621176f2148d804d111437713a7c1c3d899b8'
DESIGN = (
    ('main-v2', 'main', ('original', 'hard'), 240, 'gemini-3.5-flash-lite'),
    ('ablation-v1', 'ablation', ('hard',), 120, 'gemini-3.5-flash-lite'),
    ('second-model-v1', 'second_model', ('hard',), 120, 'gemini-3.1-flash-lite'),
    ('coordinator-v1', 'strong_coordinator', ('hard',), 60, 'gemini-3.5-flash-lite'),
)


def validate(results, project=PROJECT):
    """Reject partial selected groups, synthetic evidence and changed policies."""
    main = results['main-v2']
    reference = main['identity']
    selected_total = 0
    supplementary = {}
    for version, study, groups, expected, model in DESIGN:
        result = results[version]
        identity = result['identity']
        if result['study'] != study or result['evidence_mode'] != 'live' or identity['evidence_mode'] != 'live':
            raise ValueError('A formal live study is required: '+version)
        if result['interrupted']:
            raise ValueError('An unfinished journal requires inspection: '+version)
        if identity['code_commit'] != COMMIT or identity['model'] != model:
            raise ValueError('Registered source or model differs: '+version)
        for key in SHARED:
            if key != 'model' and identity[key] != reference[key]:
                raise ValueError('Shared policy differs: '+version+'/'+key)
        coordinator = 'gemini-3-flash-preview' if study == 'strong_coordinator' else None
        if identity['coordinator_model'] != coordinator:
            raise ValueError('Registered coordinator differs: '+version)
        selected = sum(len(complete_group(result, group, project)[1]) for group in groups)
        if selected != expected:
            raise ValueError('Selected group size differs: '+version)
        if study == 'main' and result['status'] != 'complete':
            raise ValueError('The complete forty-case main grid is required')
        selected_total += selected
        supplementary[version] = result['completed']-selected
        if supplementary[version] < 0:
            raise ValueError('Inconsistent saved-record count')
    if selected_total != 540:
        raise ValueError('The amended study requires all 540 selected attempts')
    return supplementary


def export(root, destination, project=PROJECT):
    root, destination, project = Path(root), Path(destination), Path(project)
    results = {version: audit(root/version, project) for version, *_ in DESIGN}
    supplementary = validate(results, project)
    # Validation happens before any result bundle is written. Existing evidence
    # and historical manifests are read only, including failed attempts.
    reports = {}
    for version, _, groups, _, _ in DESIGN:
        for group in groups:
            reports[version+'_'+group] = report_group(root/version, group, project)
    for variant in ('without_feasibility', 'without_repair', 'strong_coordinator'):
        version = 'coordinator-v1' if variant == 'strong_coordinator' else 'ablation-v1'
        reports[variant+'_versus_full_team_hard'] = compare_group(
            root/'main-v2', root/version, variant, 'hard', project)
    amendment = project/'revision/SCOPE_AMENDMENT_2026-11-29.md'
    manifest = {
        'status': 'selected_540_attempts_complete_and_audited',
        'created_at_utc': datetime.now(timezone.utc).isoformat(),
        'selected_attempts': 540, 'failed_attempts_included': True,
        'supplementary_saved_attempts': supplementary,
        'amendment_sha256': file_hash(amendment),
        'reporter_sha256': file_hash(__file__),
        'generation_source_commit': COMMIT,
        'identity_sha256': {v: digest(r['identity']) for v,r in results.items()},
        'secondary_scope': 'H01–H20 only; exploratory comparisons',
        'scope_change': 'Approved after partial outcomes; not outcome-blind preregistration',
        'submission_status': 'Dataset permissions and final report review still require separate clearance',
        'reports': sorted(reports),
    }
    destination.mkdir(parents=True, exist_ok=True)
    for name, report in reports.items():
        (destination/(name+'.json')).write_text(json.dumps(report, indent=2)+'\n')
    (destination/'AMENDED_STUDY_MANIFEST.json').write_text(json.dumps(manifest, indent=2)+'\n')
    return manifest


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('root', type=Path)
    parser.add_argument('--destination', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(export(args.root, args.destination), indent=2))


if __name__ == '__main__':
    main()
