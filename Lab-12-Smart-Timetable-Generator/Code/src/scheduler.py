
from src.timetable import Timetable


class Scheduler:

    def __init__(
        self,
        courses,
        instructors,
        classrooms,
        days,
        time_slots,
        section_sizes=None
    ):
        self.courses = courses
        self.instructors = instructors
        self.classrooms = classrooms
        self.days = days
        self.time_slots = time_slots
        self.section_sizes = section_sizes or {}

        self.instructor_map = {
            instructor.instructor_id: instructor
            for instructor in instructors
        }

    def _get_candidates(self, course):

        instructor = self.instructor_map.get(
            course.instructor_id
        )

        if instructor is None:
            raise ValueError(
                f"Instructor not found: {course.instructor_id}"
            )

        candidates = []

        student_count = self.section_sizes.get(
            course.section_id, 30
        )

        for day in self.days:
            for time in self.time_slots:

                if not instructor.check_availability(day, time):
                    continue

                for room in self.classrooms:

                    if not room.check_capacity(student_count):
                        continue

                    if not room.check_room_type(course.requires_lab):
                        continue

                    candidates.append({
                        "course_code": course.course_code,
                        "instructor_id": course.instructor_id,
                        "room_number": room.room_number,
                        "section_id": course.section_id,
                        "day": day,
                        "time": time
                    })

        return candidates

    def _can_place(self, candidate, schedule):

        for entry in schedule:

            if (
                entry["day"] == candidate["day"]
                and entry["time"] == candidate["time"]
            ):

                if entry["instructor_id"] == candidate["instructor_id"]:
                    return False

                if entry["room_number"] == candidate["room_number"]:
                    return False

                if entry["section_id"] == candidate["section_id"]:
                    return False

        return True

    def generate_timetable(self):

        course_codes = [
            course.course_code for course in self.courses
        ]

        if len(course_codes) != len(set(course_codes)):
            raise ValueError("Duplicate course codes found.")

        candidate_map = {}

        for course in self.courses:

            candidates = self._get_candidates(course)

            if not candidates:
                raise ValueError(
                    f"No available slot for {course.course_code}"
                )

            candidate_map[course.course_code] = candidates

        # Schedule the most constrained courses first
        ordered_courses = sorted(
            self.courses,
            key=lambda course: len(
                candidate_map[course.course_code]
            )
        )

        schedule = []

        def backtrack(index):

            if index == len(ordered_courses):
                return True

            course = ordered_courses[index]

            for candidate in candidate_map[course.course_code]:

                if self._can_place(candidate, schedule):

                    schedule.append(candidate)

                    if backtrack(index + 1):
                        return True

                    schedule.pop()

            return False

        if not backtrack(0):
            raise ValueError(
                "No conflict-free timetable could be generated."
            )

        timetable = Timetable(entries=schedule)

        errors = self.validate_conflicts(schedule)

        if errors:
            raise ValueError(errors)

        return timetable

    def validate_conflicts(self, entries):

        errors = []

        for index, entry in enumerate(entries):

            instructor = self.instructor_map.get(
                entry["instructor_id"]
            )

            if instructor is None:
                errors.append("Invalid instructor.")
                continue

            room = next(
                (
                    room for room in self.classrooms
                    if room.room_number == entry["room_number"]
                ),
                None
            )

            if room is None:
                errors.append(
                    f"Invalid classroom: {entry['room_number']}"
                )
                continue

            course = next(
                (
                    course for course in self.courses
                    if course.course_code == entry["course_code"]
                ),
                None
            )

            if course is None:
                errors.append(
                    f"Invalid course: {entry['course_code']}"
                )
                continue

            student_count = self.section_sizes.get(
                course.section_id, 30
            )

            if not room.check_capacity(student_count):
                errors.append(
                    f"Room capacity insufficient: {room.room_number}"
                )

            if not room.check_room_type(course.requires_lab):
                errors.append(
                    f"Incorrect room type: {room.room_number}"
                )

            if not instructor.check_availability(
                entry["day"], entry["time"]
            ):
                errors.append(
                    f"Instructor unavailable: {entry['instructor_id']}"
                )

            for other in entries[index + 1:]:

                same_slot = (
                    entry["day"] == other["day"]
                    and entry["time"] == other["time"]
                )

                if not same_slot:
                    continue

                if entry["instructor_id"] == other["instructor_id"]:
                    errors.append("Instructor scheduling conflict.")

                if entry["room_number"] == other["room_number"]:
                    errors.append("Classroom scheduling conflict.")

                if entry["section_id"] == other["section_id"]:
                    errors.append("Student section scheduling conflict.")

        return errors
