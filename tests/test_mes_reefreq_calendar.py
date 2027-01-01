import unittest
from datetime import datetime, timezone
from app.mes_reefreq.calendar import ScheduleStatus, SessionWindow, resolve_session

T = timezone.utc
SOURCE = "https://www.cmegroup.com/trading-hours.html"


def window(status=ScheduleStatus.FINAL, session_id="MES-2027-01-04-RTH",
           opens=(2027, 1, 4, 14), closes=(2027, 1, 4, 21)):
    return SessionWindow(
        session_id, "RTH", datetime(*opens, tzinfo=T), datetime(*closes, tzinfo=T),
        status, SOURCE, datetime(2026, 12, 20, tzinfo=T),
        datetime(2026, 12, 21, tzinfo=T),
    )


class TestSessionCalendar(unittest.TestCase):
    def test_resolves_dated_session_and_scope_separately(self):
        result = resolve_session(datetime(2027, 1, 4, 15, tzinfo=T), [window()])
        self.assertTrue(result.accepted)
        self.assertEqual(result.session_id, "MES-2027-01-04-RTH")
        self.assertEqual(result.session_scope, "RTH")

    def test_provisional_schedule_fails_closed_by_default(self):
        result = resolve_session(
            datetime(2027, 1, 4, 15, tzinfo=T), [window(ScheduleStatus.PROVISIONAL)]
        )
        self.assertFalse(result.accepted)
        self.assertEqual(result.reason, "session_hours_provisional")
        self.assertEqual(result.status, ScheduleStatus.PROVISIONAL)

    def test_provisional_can_be_resolved_only_when_caller_explicitly_allows_it(self):
        result = resolve_session(
            datetime(2027, 1, 4, 15, tzinfo=T),
            [window(ScheduleStatus.PROVISIONAL)], require_final=False,
        )
        self.assertTrue(result.accepted)
        self.assertEqual(result.status, ScheduleStatus.PROVISIONAL)

    def test_outside_window_is_not_assigned_a_session(self):
        result = resolve_session(datetime(2027, 1, 4, 22, tzinfo=T), [window()])
        self.assertFalse(result.accepted)
        self.assertEqual(result.reason, "outside_published_session")

    def test_overlapping_windows_are_rejected(self):
        other = window(session_id="other", opens=(2027, 1, 4, 20), closes=(2027, 1, 5, 2))
        with self.assertRaises(ValueError):
            resolve_session(datetime(2027, 1, 4, 20, 30, tzinfo=T), [window(), other])

    def test_naive_timestamp_is_rejected(self):
        with self.assertRaises(ValueError):
            resolve_session(datetime(2027, 1, 4, 15), [window()])

    def test_invalid_provenance_is_rejected(self):
        with self.assertRaises(ValueError):
            SessionWindow("x", "RTH", datetime(2027, 1, 4, 14, tzinfo=T),
                datetime(2027, 1, 4, 21, tzinfo=T), ScheduleStatus.FINAL, "http://bad",
                datetime(2026, 12, 20, tzinfo=T), datetime(2026, 12, 21, tzinfo=T))


if __name__ == "__main__":
    unittest.main()
