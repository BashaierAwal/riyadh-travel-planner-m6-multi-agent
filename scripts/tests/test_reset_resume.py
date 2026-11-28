"""Mocked reset-control checks; no credentials, network or model calls."""
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch,Mock

PROJECT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(PROJECT))
from scripts import Wait_And_Resume_Amended_540 as worker


class ResetTests(unittest.TestCase):
    def setup_root(self,root):
        (root/'amended_540_status.json').write_text(json.dumps({'state':'bounded_sequence_finished_incomplete'}))
        source=PROJECT/'scripts/Resume_Amended_Study_540.py'
        (root/source.name).write_bytes(source.read_bytes())
        self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(),worker.RUNNER_SHA)

    def test_runs_once_and_does_not_restart_completed_attempts(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary);self.setup_root(root)
            with patch.object(worker,'ROOT',root),patch.object(worker,'PROJECT',root),patch.object(worker,'AT',datetime(2020,1,1,tzinfo=timezone.utc)),patch.object(worker.subprocess,'check_output',side_effect=['','797621176f2148d804d111437713a7c1c3d899b8\n']),patch.object(worker.subprocess,'run',return_value=Mock(returncode=0)) as run:
                worker.main();worker.main()
                self.assertEqual(run.call_count,1)
                self.assertTrue((root/'amended_540_reset_consumed.json').exists())

    def test_pending_or_resource_cap_blocks_launch(self):
        for kind in ['pending','resource_cap','inspection']:
            with self.subTest(kind=kind),tempfile.TemporaryDirectory() as temporary:
                root=Path(temporary);self.setup_root(root)
                if kind=='pending':
                    folder=root/'second-model-v1'/'unfinished';folder.mkdir(parents=True);(folder/'events.jsonl').write_text('')
                elif kind=='resource_cap':
                    (root/'continuation_v2_main_all_status.json').write_text(json.dumps({'state':'stopped','controller_state':'request_limit_reached'}))
                else:(root/'amended_540_status.json').write_text(json.dumps({'state':'inspection_required'}))
                with patch.object(worker,'ROOT',root),patch.object(worker,'AT',datetime(2020,1,1,tzinfo=timezone.utc)),patch.object(worker.subprocess,'check_output',return_value=''),patch.object(worker.subprocess,'run') as run:
                    worker.main();run.assert_not_called()
                    self.assertFalse((root/'amended_540_reset_consumed.json').exists())
                    self.assertEqual(json.loads((root/'amended_540_reset_status.json').read_text())['state'],'inspection_required')

    def test_complete_study_makes_no_requests(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary);self.setup_root(root)
            (root/'amended_540_status.json').write_text(json.dumps({'state':'selected_groups_saved_audit_required'}))
            with patch.object(worker,'ROOT',root),patch.object(worker,'AT',datetime(2020,1,1,tzinfo=timezone.utc)),patch.object(worker.subprocess,'check_output',return_value=''),patch.object(worker.subprocess,'run') as run:
                worker.main();run.assert_not_called()


if __name__=='__main__':unittest.main()
