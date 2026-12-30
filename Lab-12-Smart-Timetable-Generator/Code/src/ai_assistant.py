
class AIAssistant:

    def __init__(self, timetable, instructors, classrooms):
        self.timetable = timetable
        self.instructors = instructors
        self.classrooms = classrooms

    def analyze_timetable(self):

        entries = self.timetable.entries

        if not entries:
            return ["No timetable available for analysis."]

        suggestions = []

        instructor_workload = {}
        room_usage = {}

        for entry in entries:

            instructor_id = entry["instructor_id"]
            room_number = entry["room_number"]

            instructor_workload[instructor_id] = (
                instructor_workload.get(instructor_id, 0) + 1
            )

            room_usage[room_number] = (
                room_usage.get(room_number, 0) + 1
            )

        suggestions.append(
            f"Total scheduled classes: {len(entries)}"
        )

        suggestions.append("Instructor Workload:")

        for instructor_id, count in instructor_workload.items():

            suggestions.append(
                f"{instructor_id}: {count} classes"
            )

        suggestions.append("Classroom Usage:")

        for room_number, count in room_usage.items():

            suggestions.append(
                f"{room_number}: {count} classes"
            )

        suggestions.append("AI Recommendations:")

        average_workload = (
            len(entries) / len(self.instructors)
            if self.instructors else 0
        )

        for instructor_id, count in instructor_workload.items():

            if count > average_workload + 1:
                suggestions.append(
                    f"Consider redistributing workload of {instructor_id}."
                )

        if not any(
            "redistributing" in suggestion
            for suggestion in suggestions
        ):
            suggestions.append(
                "Instructor workload appears reasonably balanced."
            )

        return suggestions

    def get_suggestions(self):

        return self.analyze_timetable()
