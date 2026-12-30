
# Smart University Timetable Generator

## 1. Project Overview

The Smart University Timetable Generator is a Python-based application that automatically creates a weekly university timetable.

It manages courses, instructors, classrooms, student sections, and available time slots.

The system also allows timetable editing and detects scheduling conflicts. A graphical user interface (GUI) allows users to generate and view timetables easily.

## 2. Project Objectives

- Generate a weekly university timetable.
- Manage courses and instructors.
- Manage classrooms and student sections.
- Detect scheduling conflicts.
- Allow timetable modifications.
- Save and export timetable data.
- Provide AI-assisted timetable suggestions.
- Provide a user-friendly graphical interface.

## 3. Actors

1. Administrator
2. Instructor
3. Student
4. AI Assistant

## 4. Functional Requirements

- FR-01: Add, update, view, and delete courses.
- FR-02: Register and manage instructors.
- FR-03: Register and manage classrooms.
- FR-04: Define working days and time slots.
- FR-05: Automatically generate a timetable.
- FR-06: Display the weekly timetable.
- FR-07: Edit timetable entries.
- FR-08: Detect scheduling conflicts.
- FR-09: Save and export timetable data.
- FR-10: Display a dashboard through the graphical user interface.
- FR-11: Allow users to generate timetables through the GUI.
- FR-12: Allow users to view saved timetables through the GUI.

## 5. Scheduling Constraints

- An instructor cannot teach two classes at the same time.
- A classroom cannot host two classes simultaneously.
- A student section cannot attend two classes simultaneously.
- Classes must follow instructor availability.
- Classroom capacity must be sufficient.
- Laboratory courses must use laboratory rooms.

## 6. Non-Functional Requirements

- The application should be user-friendly.
- The system should provide accurate validation.
- The code should be modular and maintainable.
- The application should handle invalid input.
- Timetable data should be stored safely.
- The graphical interface should be easy to navigate.

## 7. AI Enhancement

The AI assistant will suggest timetable changes and improvements.

All AI suggestions must be validated by the application's scheduling engine before acceptance.

## 8. Graphical User Interface

The application provides a Tkinter-based graphical interface with:

- Dashboard
- Generate Timetable
- View Timetable
- Exit Application

## 9. Future Enhancements

- Complete course management through GUI.
- Instructor management through GUI.
- Classroom management through GUI.
- Advanced AI-based timetable suggestions.
