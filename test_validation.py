import unittest

from taskmanager import validation as v
from taskmanager.config import MINUTES_MAX, TITLE_MAX
from taskmanager.exceptions import ValidationError


class TestValidation(unittest.TestCase):
    # ---- valid inputs ----
    def test_valid_title_is_trimmed(self):
        self.assertEqual(v.validate_title("  Write report "), "Write report")

    def test_category_case_insensitive(self):
        self.assertEqual(v.validate_category("wORk"), "Work")

    def test_valid_date(self):
        self.assertEqual(v.validate_date("2026-12-07"), "2026-12-07")

    def test_leap_day_valid(self):
        self.assertEqual(v.validate_date("2028-02-29"), "2028-02-29")

    def test_blank_optional_values(self):
        self.assertEqual(v.validate_date(""), "")
        self.assertEqual(v.validate_minutes(""), "")

    # ---- invalid inputs ----
    def test_empty_and_whitespace_title(self):
        for bad in ("", "   ", None):
            with self.assertRaises(ValidationError):
                v.validate_title(bad)

    def test_bad_choices(self):
        with self.assertRaises(ValidationError):
            v.validate_category("Gaming")
        with self.assertRaises(ValidationError):
            v.validate_priority("Urgent")
        with self.assertRaises(ValidationError):
            v.validate_status("Done")

    def test_bad_dates(self):
        for bad in ("07-12-2026", "2026/12/07", "2026-02-30", "2027-02-29", "tomorrow", "2026-13-01"):
            with self.assertRaises(ValidationError, msg=bad):
                v.validate_date(bad)

    def test_required_date_missing(self):
        with self.assertRaises(ValidationError):
            v.validate_date("", allow_empty=False)

    def test_bad_minutes(self):
        for bad in ("abc", "1.5", "-5", "0"):
            with self.assertRaises(ValidationError, msg=bad):
                v.validate_minutes(bad)

    def test_bad_task_id(self):
        for bad in ("abc", "0", "-1", "", None):
            with self.assertRaises(ValidationError, msg=str(bad)):
                v.validate_task_id(bad)

    # ---- boundary inputs ----
    def test_title_length_boundary(self):
        self.assertEqual(len(v.validate_title("a" * TITLE_MAX)), TITLE_MAX)
        with self.assertRaises(ValidationError):
            v.validate_title("a" * (TITLE_MAX + 1))

    def test_minutes_boundary(self):
        self.assertEqual(v.validate_minutes("1"), "1")
        self.assertEqual(v.validate_minutes(str(MINUTES_MAX)), str(MINUTES_MAX))
        with self.assertRaises(ValidationError):
            v.validate_minutes(str(MINUTES_MAX + 1))

    def test_due_date_boundary(self):
        v.validate_date_order("2026-12-07", "2026-12-07")  # same day is allowed
        with self.assertRaises(ValidationError):
            v.validate_date_order("2026-12-07", "2026-12-06")


if __name__ == "__main__":
    unittest.main()
