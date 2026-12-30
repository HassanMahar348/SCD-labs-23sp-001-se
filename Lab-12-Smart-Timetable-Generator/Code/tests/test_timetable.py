
import unittest

from src.timetable import Timetable


class TestTimetable(unittest.TestCase):

    def setUp(self):

        self.timetable = Timetable(
            entries=[
                {
                    "course_code": "C101",
                    "instructor_id": "I101",
                    "room_number": "R101",
                    "section_id": "SE-A",
                    "day": "Monday",
                    "time": "09:00"
                },
                {
                    "course_code": "C102",
                    "instructor_id": "I102",
                    "room_number": "R102",
                    "section_id": "SE-B",
                    "day": "Tuesday",
                    "time": "10:00"
                }
            ]
        )

    def test_add_entry(self):

        new_entry = {
            "course_code": "C103",
            "instructor_id": "I103",
            "room_number": "R103",
            "section_id": "SE-C",
            "day": "Wednesday",
            "time": "11:00"
        }

        self.timetable.add_entry(new_entry)

        self.assertEqual(len(self.timetable.entries), 3)

    def test_update_entry_successfully(self):

        self.timetable.update_entry(
            0,
            day="Wednesday",
            time="11:00"
        )

        self.assertEqual(
            self.timetable.entries[0]["day"],
            "Wednesday"
        )

        self.assertEqual(
            self.timetable.entries[0]["time"],
            "11:00"
        )

    def test_invalid_update_index(self):

        with self.assertRaises(IndexError):

            self.timetable.update_entry(
                10,
                day="Wednesday"
            )

    def test_invalid_update_field(self):

        with self.assertRaises(ValueError):

            self.timetable.update_entry(
                0,
                invalid_field="Test"
            )

    def test_update_rejected_when_validation_fails(self):

        original_day = self.timetable.entries[0]["day"]

        def reject_update(entries):
            return ["Scheduling conflict found."]

        with self.assertRaises(ValueError):

            self.timetable.update_entry(
                0,
                validator=reject_update,
                day="Friday"
            )

        self.assertEqual(
            self.timetable.entries[0]["day"],
            original_day
        )

    def test_remove_entry(self):

        self.timetable.remove_entry(0)

        self.assertEqual(len(self.timetable.entries), 1)

    def test_invalid_remove_index(self):

        with self.assertRaises(IndexError):

            self.timetable.remove_entry(10)


if __name__ == "__main__":
    unittest.main()
