
import unittest

from src.course import Course
from src.instructor import Instructor
from src.classroom import Classroom
from src.scheduler import Scheduler


class TestScheduler(unittest.TestCase):

    def setUp(self):

        self.courses = [
            Course(
                course_code="C101",
                title="Programming",
                credit_hours=3,
                instructor_id="I101",
                section_id="SE-A",
                requires_lab=False
            ),
            Course(
                course_code="C102",
                title="Programming Lab",
                credit_hours=2,
                instructor_id="I102",
                section_id="SE-B",
                requires_lab=True
            )
        ]

        self.instructors = [
            Instructor(
                instructor_id="I101",
                name="Ali",
                assigned_courses=["C101"]
            ),
            Instructor(
                instructor_id="I102",
                name="Ahmed",
                assigned_courses=["C102"]
            )
        ]

        for instructor in self.instructors:
            instructor.add_available_slot("Monday", "09:00")
            instructor.add_available_slot("Tuesday", "09:00")

        self.classrooms = [
            Classroom(
                room_number="R101",
                capacity=40,
                room_type="lecture"
            ),
            Classroom(
                room_number="LAB1",
                capacity=35,
                room_type="laboratory"
            )
        ]

        self.scheduler = Scheduler(
            courses=self.courses,
            instructors=self.instructors,
            classrooms=self.classrooms,
            days=["Monday", "Tuesday"],
            time_slots=["09:00"],
            section_sizes={
                "SE-A": 30,
                "SE-B": 25
            }
        )

    def test_generate_timetable_successfully(self):

        timetable = self.scheduler.generate_timetable()

        self.assertEqual(len(timetable.entries), 2)

        errors = self.scheduler.validate_conflicts(
            timetable.entries
        )

        self.assertEqual(errors, [])

    def test_instructor_conflict(self):

        entries = [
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
                "instructor_id": "I101",
                "room_number": "LAB1",
                "section_id": "SE-B",
                "day": "Monday",
                "time": "09:00"
            }
        ]

        errors = self.scheduler.validate_conflicts(entries)

        self.assertIn(
            "Instructor scheduling conflict.",
            errors
        )

    def test_classroom_conflict(self):

        entries = [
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
                "room_number": "R101",
                "section_id": "SE-B",
                "day": "Monday",
                "time": "09:00"
            }
        ]

        errors = self.scheduler.validate_conflicts(entries)

        self.assertIn(
            "Classroom scheduling conflict.",
            errors
        )

    def test_section_conflict(self):

        entries = [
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
                "room_number": "LAB1",
                "section_id": "SE-A",
                "day": "Monday",
                "time": "09:00"
            }
        ]

        errors = self.scheduler.validate_conflicts(entries)

        self.assertIn(
            "Student section scheduling conflict.",
            errors
        )

    def test_instructor_unavailability(self):

        entries = [
            {
                "course_code": "C101",
                "instructor_id": "I101",
                "room_number": "R101",
                "section_id": "SE-A",
                "day": "Friday",
                "time": "09:00"
            }
        ]

        errors = self.scheduler.validate_conflicts(entries)

        self.assertIn(
            "Instructor unavailable: I101",
            errors
        )

    def test_lab_course_requires_laboratory(self):

        entries = [
            {
                "course_code": "C102",
                "instructor_id": "I102",
                "room_number": "R101",
                "section_id": "SE-B",
                "day": "Monday",
                "time": "09:00"
            }
        ]

        errors = self.scheduler.validate_conflicts(entries)

        self.assertIn(
            "Incorrect room type: R101",
            errors
        )


if __name__ == "__main__":
    unittest.main()
