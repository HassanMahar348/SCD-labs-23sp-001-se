
from pathlib import Path
import json
from dataclasses import dataclass, field


@dataclass
class Timetable:
    entries: list = field(default_factory=list)

    def add_entry(self, entry):
        self.entries.append(entry)

    def update_entry(self, index, validator=None, **changes):

        if index < 0 or index >= len(self.entries):
            raise IndexError("Invalid timetable entry index.")

        allowed_fields = {
            "course_code",
            "instructor_id",
            "room_number",
            "section_id",
            "day",
            "time"
        }

        for field in changes:
            if field not in allowed_fields:
                raise ValueError(f"Invalid field: {field}")

        # Create a temporary copy
        proposed_entries = [
            entry.copy() for entry in self.entries
        ]

        proposed_entries[index].update(changes)

        # Validate proposed changes before accepting
        if validator is not None:

            errors = validator(proposed_entries)

            if errors:
                raise ValueError(errors)

        # Accept changes only if validation passes
        self.entries = proposed_entries

    def remove_entry(self, index):

        if index < 0 or index >= len(self.entries):
            raise IndexError("Invalid timetable entry index.")

        self.entries.pop(index)

    def display_timetable(self):

        if not self.entries:
            print("No timetable entries found.")
            return

        print("\nWEEKLY UNIVERSITY TIMETABLE")
        print("-" * 75)

        for entry in self.entries:
            print(
                f"{entry['day']:<12}"
                f"{entry['time']:<18}"
                f"{entry['course_code']:<12}"
                f"{entry['room_number']:<12}"
                f"{entry['instructor_id']:<12}"
                f"{entry['section_id']}"
            )

    def save_timetable(self, filename="data/timetable.json"):

        path = Path(filename)
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, "w") as file:
            json.dump(self.entries, file, indent=4)

        print("Timetable saved successfully!")


if __name__ == "__main__":

    timetable = Timetable()

    timetable.add_entry({
        "course_code": "CSE301",
        "instructor_id": "I101",
        "room_number": "R101",
        "section_id": "BSCS-5A",
        "day": "Monday",
        "time": "09:00-10:00"
    })

    timetable.add_entry({
        "course_code": "COAL",
        "instructor_id": "I102",
        "room_number": "R102",
        "section_id": "BSCS-5A",
        "day": "Tuesday",
        "time": "10:00-11:00"
    })

    timetable.display_timetable()
    timetable.save_timetable()
