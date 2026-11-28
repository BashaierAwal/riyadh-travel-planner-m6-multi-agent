"""Synthetic completion guards; these fixtures are never research evidence."""
from copy import deepcopy
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

PROJECT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(PROJECT))
from scripts import Report_Amended_Study_540 as reporter
from scripts.tests.test_group_report import fixture


def full_fixture():
    results={}
    for version,study,groups,expected,model in reporter.DESIGN:
        result=fixture('main' if study=='second_model' else study)
        result.update(study=study,evidence_mode='live')
        result['identity'].update(evidence_mode='live',model=model,code_commit=reporter.COMMIT,
            coordinator_model='gemini-3-flash-preview' if study=='strong_coordinator' else None)
        if study=='main':
            for key in ('rows','records'):
                extra=deepcopy(result[key])
                for row in extra:
                    row['case_id']=row['case_id'].replace('H','G',1)
                result[key]+=extra
            result.update(status='complete',completed=240,missing=[])
        results[version]=result
    return results


class AmendmentTests(unittest.TestCase):
    def test_540_selected_and_supplementary_counts(self):
        results=full_fixture()
        self.assertEqual(sum(reporter.validate(results).values()),0)
        second=results['second-model-v1']
        second['completed']+=18
        self.assertEqual(reporter.validate(results)['second-model-v1'],18)
        second['rows'].pop()
        with self.assertRaises(ValueError):reporter.validate(results)

    def test_rejects_partial_duplicate_fixture_and_changed_settings(self):
        changes=[lambda r:r['ablation-v1']['rows'].pop(),
                 lambda r:r['second-model-v1']['rows'].append(deepcopy(r['second-model-v1']['rows'][0])),
                 lambda r:r['main-v2'].update(evidence_mode='fixture'),
                 lambda r:r['main-v2'].update(interrupted=['unfinished']),
                 lambda r:r['coordinator-v1']['identity'].update(coordinator_model='other'),
                 lambda r:r['ablation-v1']['identity'].update(dataset_sha256='changed'),
                 lambda r:r['second-model-v1']['identity'].update(model='other'),
                 lambda r:r['main-v2'].update(status='incomplete')]
        for change in changes:
            with self.subTest(change=change):
                results=full_fixture();change(results)
                with self.assertRaises(ValueError):reporter.validate(results)

    def test_partial_study_writes_no_result_bundle(self):
        results=full_fixture();results['main-v2']['rows'].pop()
        with tempfile.TemporaryDirectory() as temporary:
            destination=Path(temporary)/'results'
            with patch.object(reporter,'audit',side_effect=lambda p,project:results[p.name]):
                with self.assertRaises(ValueError):reporter.export(Path(temporary),destination)
            self.assertFalse(destination.exists())


if __name__=='__main__':unittest.main()
