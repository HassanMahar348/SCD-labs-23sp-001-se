
from dataclasses import dataclass


@dataclass
class Course:
    course_code: str
    title: str
    credit_hours: int
    instructor_id: str
    section_id: str
    requires_lab: bool = False

    def __post_init__(self):
        self.course_code = self.course_code.strip().upper()
        self.title = self.title.strip()
        self.instructor_id = self.instructor_id.strip()
        self.section_id = self.section_id.strip()

        if not self.course_code:
            raise ValueError("Course code cannot be empty.")

        if not self.title:
            raise ValueError("Course title cannot be empty.")

        if self.credit_hours <= 0:
            raise ValueError("Credit hours must be greater than zero.")

        if not self.instructor_id:
            raise ValueError("Instructor ID is required.")

        if not self.section_id:
            raise ValueError("Section ID is required.")

    def update_course(self, **changes):
        allowed_fields = {
            "title",
            "credit_hours",
            "instructor_id",
            "section_id",
            "requires_lab"
        }

        for field, value in changes.items():
            if field not in allowed_fields:
                raise ValueError(f"Invalid course field: {field}")

            old_value = getattr(self, field)

            try:
                setattr(self, field, value)
                self.__post_init__()
            except (ValueError, AttributeError):
                setattr(self, field, old_value)
                raise

    def get_details(self):
        return {
            "course_code": self.course_code,
            "title": self.title,
            "credit_hours": self.credit_hours,
            "instructor_id": self.instructor_id,
            "section_id": self.section_id,
            "requires_lab": self.requires_lab
        }


if __name__ == "__main__":

    course = Course(
        course_code="CSE301",
        title="Software Construction",
        credit_hours=3,
        instructor_id="I101",
        section_id="BSCS-5A",
        requires_lab=False
    )

    print("Course Information:")
    print(course.get_details())

    course.update_course(title="Software Construction and Development")

    print("\nUpdated Course:")
    print(course.get_details())
