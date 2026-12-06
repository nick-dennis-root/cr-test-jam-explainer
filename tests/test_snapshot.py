import csv
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from scripts.snapshot import snapshot

HEADER = ['ID', 'Scenario', 'Spec link', 'Team', 'PT status', 'Latest run', 'Tracking card', 'Earlier IDs', 'Notes']


class SnapshotTest(unittest.TestCase):
    def test_extracts_expected_without_private_notes_and_preserves_row(self):
        rows = [['note'], [], [], HEADER,
                ['S-01', 'Move to Illinois', '', '', 'Green', '', '', '', 'Expected: A supported move proceeds.\nFixture/blocker: private fixture details']]
        result = snapshot(rows, '2026-12-06T11:00:00-06:00')
        item = result['scenarios'][0]
        self.assertEqual(item['row'], 5)
        self.assertEqual(item['expected'], 'A supported move proceeds.')
        self.assertNotIn('private fixture details', str(result))

    def test_unsupported_examples_are_findable_by_state(self):
        rows = [[], [], [], HEADER, ['S-06', 'Stop an unsupported move', '', '', 'Red', '', '', '', 'Expected: Stop unsupported moves.\nFixture/blocker: HI and AK examples; private details']]
        item = snapshot(rows, '2026-12-06T11:00:00-06:00')['scenarios'][0]
        self.assertEqual(item['states'], ['HI', 'AK'])

    def test_positive_payment_is_not_tagged_as_refund_for_a_negated_refund(self):
        rows = [[], [], [], HEADER, ['S-02', 'Complete a paid move', '', '', 'Green', '', '', '', 'Expected: Due today equals the charge; no false refund.']]
        item = snapshot(rows, '2026-12-06T11:00:00-06:00')['scenarios'][0]
        self.assertNotIn('Refund', item['cases'])
        self.assertIn('Due today', item['cases'])

    def test_unpaid_is_not_mistaken_for_paid(self):
        rows = [[], [], [], HEADER, ['S-40', 'Scheduled unpaid bill', '', '', 'Yellow', '', '', '', 'Expected: An unpaid bill does not stop the move.']]
        item = snapshot(rows, '2026-12-06T11:00:00-06:00')['scenarios'][0]
        self.assertNotIn('Due today', item['cases'])
        self.assertIn('Overdue / unpaid', item['cases'])

    def test_plan_filter_does_not_treat_excluded_plan_as_applicable(self):
        rows = [[], [], [], HEADER, ['S-38', 'Keep monthly billing', '', '', 'Yellow', '', '', '', 'Expected: No paid-in-full toggle. Show monthly schedule.']]
        item = snapshot(rows, '2026-12-06T11:00:00-06:00')['scenarios'][0]
        self.assertEqual(item['plans'], ['Monthly'])

    def test_new_scenario_without_expected_fails_closed(self):
        rows = [[], [], [], HEADER, ['S-01', 'Move', '', '', 'Green', '', '', '', 'No expected result']]
        with self.assertRaises(ValueError):
            snapshot(rows, '2026-12-06T11:00:00-06:00')

    def test_cli_dates_snapshot_to_csv_not_processing_time(self):
        with tempfile.TemporaryDirectory() as directory:
            source, target = Path(directory) / 'source.csv', Path(directory) / 'output.json'
            with source.open('w', newline='') as f:
                csv.writer(f).writerows([[], [], [], HEADER, ['S-01', 'Move', '', '', 'Green', '', '', '', 'Expected: Proceed.']])
            os.utime(source, (1796576400, 1796576400))
            subprocess.run(['python3', 'scripts/snapshot.py', str(source), str(target)], check=True, capture_output=True)
            self.assertEqual(json.loads(target.read_text())['asOf'], '2026-12-06T11:00:00-06:00')

    def test_changed_columns_fail_closed(self):
        rows = [[], [], [], ['ID', 'Scenario', '', '', 'PT status', '', '', '', 'Different column'], ['S-01', 'Move', '', '', 'Green', '', '', '', 'Expected: Proceed.']]
        with self.assertRaises(ValueError):
            snapshot(rows, '2026-12-06T11:00:00-06:00')

    def test_sensitive_text_is_refused(self):
        rows = [[], [], [], HEADER, ['S-01', 'Move', '', '', 'Green', '', '', '', 'Expected: contact tester' + chr(64) + 'example.invalid']]
        with self.assertRaises(ValueError):
            snapshot(rows, '2026-12-06T11:00:00-06:00')


if __name__ == '__main__':
    unittest.main()
