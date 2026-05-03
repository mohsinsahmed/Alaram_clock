"""Unit tests for alarm_functions.py."""

from __future__ import annotations

import os
import unittest

import alarm_functions


class AlarmFunctionTests(unittest.TestCase):
    """Basic tests for alarm creation and mutation helpers."""

    def setUp(self) -> None:
        """Create an isolated alarms.json file for each test."""
        self.test_file = os.path.join(
            os.path.dirname(__file__),
            "test_alarms_storage.json",
        )
        alarm_functions.ALARMS_FILE = self.test_file
        alarm_functions.ALARMS.clear()
        alarm_functions.save_alarms()

    def tearDown(self) -> None:
        """Remove the isolated test storage file."""
        alarm_functions.ALARMS.clear()
        if os.path.exists(self.test_file):
            os.remove(self.test_file)

    def test_add_alarm(self) -> None:
        """add_alarm() should create an enabled alarm with the provided time."""
        created_alarm = alarm_functions.add_alarm("07:30")

        self.assertIsNotNone(created_alarm)
        self.assertEqual(len(alarm_functions.get_all_alarms()), 1)
        self.assertEqual(created_alarm["time"], "07:30")
        self.assertTrue(created_alarm["enabled"])

    def test_delete_alarm(self) -> None:
        """delete_alarm() should remove the matching alarm."""
        alarm_functions.add_alarm("08:00")

        deleted = alarm_functions.delete_alarm("08:00")

        self.assertTrue(deleted)
        self.assertEqual(alarm_functions.get_all_alarms(), [])

    def test_enable_alarm(self) -> None:
        """enable_alarm() should set enabled to True."""
        alarm_functions.add_alarm("09:15")
        alarm_functions.disable_alarm("09:15")

        enabled = alarm_functions.enable_alarm("09:15")
        stored_alarm = alarm_functions.get_all_alarms()[0]

        self.assertTrue(enabled)
        self.assertTrue(stored_alarm["enabled"])

    def test_disable_alarm(self) -> None:
        """disable_alarm() should set enabled to False."""
        alarm_functions.add_alarm("10:45")

        disabled = alarm_functions.disable_alarm("10:45")
        stored_alarm = alarm_functions.get_all_alarms()[0]

        self.assertTrue(disabled)
        self.assertFalse(stored_alarm["enabled"])

    def test_edit_alarm(self) -> None:
        """edit_alarm() should update the time without changing other fields."""
        original_alarm = alarm_functions.add_alarm("11:20")

        updated_alarm = alarm_functions.edit_alarm("11:20", "12:05")

        self.assertIsNotNone(updated_alarm)
        self.assertEqual(updated_alarm["id"], original_alarm["id"])
        self.assertEqual(updated_alarm["time"], "12:05")
        self.assertTrue(updated_alarm["enabled"])


if __name__ == "__main__":
    unittest.main()
