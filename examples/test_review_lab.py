"""Behavior checks for synthetic portfolio demonstrations."""
import unittest
from datetime import date
from review_lab import weekly_metrics, access_findings, lifecycle


class WeeklyReportingTests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {'id': 'S1', 'created': '2026-01-03', 'resolved': None, 'closed': None, 'state': 'Open', 'age_days': 20},
            {'id': 'S2', 'created': '2025-12-01', 'resolved': '2026-01-05', 'closed': '2026-01-06', 'state': 'Closed', 'age_days': 40},
            {'id': 'S3', 'created': '2026-01-09', 'resolved': None, 'closed': None, 'state': 'Pending', 'age_days': 2},
            {'id': 'S4', 'created': '2026-01-10', 'resolved': '2026-01-10', 'closed': None, 'state': 'Resolved', 'age_days': 1},
        ]
    def test_inclusive_week_and_distinct_event_dates(self):
        self.assertEqual(weekly_metrics(self.rows, date(2026, 1, 3), date(2026, 1, 9)),
                         {'created': 2, 'resolved': 1, 'closed': 1, 'current_active': 2, 'current_aged_15_plus': 1})
    def test_current_queue_does_not_change_with_week(self):
        a = weekly_metrics(self.rows, date(2026, 1, 3), date(2026, 1, 9))
        b = weekly_metrics(self.rows, date(2026, 1, 10), date(2026, 1, 16))
        self.assertEqual(a['current_active'], b['current_active'])
        self.assertNotEqual(a['created'], b['created'])
    def test_resolved_is_not_active(self):
        self.assertEqual(weekly_metrics(self.rows[3:], date(2026, 1, 10), date(2026, 1, 16))['current_active'], 0)
    def test_invalid_period_rejected(self):
        with self.assertRaises(ValueError):
            weekly_metrics(self.rows, date(2026, 2, 1), date(2026, 1, 1))


class AccessReviewTests(unittest.TestCase):
    def test_missing_activity_stays_unknown(self):
        result = access_findings([{'id': 'A1', 'role': 'Member', 'last_active': None, 'person_id': 'P1'}],
                                 {'P1': {'employment': 'Active'}}, date(2026, 4, 1))[0]
        self.assertEqual(result['flags'], ['activity_unknown'])
    def test_departed_privileged_stale_account_flagged(self):
        result = access_findings([{'id': 'A2', 'role': 'Admin', 'last_active': '2026-01-01', 'person_id': 'P2'}],
                                 {'P2': {'employment': 'Departed'}}, date(2026, 4, 1))[0]
        self.assertEqual(set(result['flags']), {'departed_person', 'privileged_review', 'inactive_90_plus'})
        self.assertEqual(result['decision'], 'Requires owner review')
    def test_unmatched_identity_not_assumed_departed(self):
        result = access_findings([{'id': 'A3', 'role': 'Member', 'last_active': '2026-03-31'}], {}, date(2026, 4, 1))[0]
        self.assertEqual(result['flags'], ['identity_unmatched'])
    def test_duplicate_ids_blocked(self):
        with self.assertRaises(ValueError):
            access_findings([{'id': 'A'}, {'id': 'A'}], {}, date(2026, 4, 1))


class LifecycleTests(unittest.TestCase):
    def setUp(self):
        self.events = [
            {'id': 'E1', 'at': '2026-01-01T00:00:00Z', 'from': 'Open', 'to': 'Resolved'},
            {'id': 'E2', 'at': '2026-01-02T00:00:00Z', 'from': 'Resolved', 'to': 'Closed'},
            {'id': 'E3', 'at': '2026-01-03T00:00:00Z', 'from': 'Closed', 'to': 'Open'},
        ]
    def test_out_of_order_and_repeated_events(self):
        self.assertEqual(lifecycle([self.events[2], self.events[0], self.events[1], self.events[0]]),
                         {'state': 'Open', 'reopens': 1, 'event_count': 3})
    def test_gap_blocks_publication(self):
        with self.assertRaises(ValueError):
            lifecycle([self.events[0], self.events[2]])
    def test_conflicting_duplicate_rejected(self):
        with self.assertRaises(ValueError):
            lifecycle([self.events[0], dict(self.events[0], to='Pending')])
    def test_empty_history_is_unknown(self):
        self.assertIsNone(lifecycle([])['state'])


if __name__ == '__main__':
    unittest.main()
