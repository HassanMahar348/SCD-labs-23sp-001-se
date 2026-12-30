
from dataclasses import dataclass, field


@dataclass
class Instructor:
    instructor_id: str
    name: str
    assigned_courses: list = field(default_factory=list)
    available_slots: list = field(default_factory=list)

    def __post_init__(self):
        self.instructor_id = self.instructor_id.strip().upper()
        self.name = self.name.strip()

        if not self.instructor_id:
            raise ValueError("Instructor ID cannot be empty.")

        if not self.name:
            raise ValueError("Instructor name cannot be empty.")

    def assign_course(self, course_code):
        course_code = course_code.strip().upper()

        if not course_code:
            raise ValueError("Course code cannot be empty.")

        if course_code not in self.assigned_courses:
            self.assigned_courses.append(course_code)

    def check_availability(self, day, time):
        return (day, time) in self.available_slots

    def add_available_slot(self, day, time):
        slot = (day, time)

        if slot not in self.available_slots:
            self.available_slots.append(slot)

    def get_details(self):
        return {
            "instructor_id": self.instructor_id,
            "name": self.name,
            "assigned_courses": self.assigned_courses,
            "available_slots": self.available_slots
        }


if __name__ == "__main__":

    instructor = Instructor(
        instructor_id="I101",
        name="Ahmed Ali"
    )

    instructor.assign_course("CSE301")

    instructor.add_available_slot("Monday", "09:00-10:00")
    instructor.add_available_slot("Tuesday", "10:00-11:00")

    print("Instructor Information:")
    print(instructor.get_details())

    print("\nAvailability Check:")
    print(instructor.check_availability(
        "Monday", "09:00-10:00"
    ))
