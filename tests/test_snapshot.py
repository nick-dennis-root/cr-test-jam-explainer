import unittest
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

    def test_new_scenario_without_expected_fails_closed(self):
        rows = [[], [], [], HEADER, ['S-01', 'Move', '', '', 'Green', '', '', '', 'No expected result']]
        with self.assertRaises(ValueError):
            snapshot(rows, '2026-12-06T11:00:00-06:00')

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
