
# Software Design Document
## Smart University Timetable Generator

### 1. Introduction

The Smart University Timetable Generator is a Python-based application designed to generate, display, edit, validate, and export university timetables.

The system uses Object-Oriented Programming (OOP) principles and a graphical user interface developed with Tkinter.

### 2. System Architecture

The application follows a modular architecture. Each module is responsible for a specific task.

The main modules are:

- **Course:** Stores and manages course information.
- **Instructor:** Stores instructor information and availability.
- **Classroom:** Manages classroom capacity and room type.
- **Timetable:** Stores timetable entries and supports adding, updating, deleting, and saving entries.
- **Scheduler:** Generates timetables and checks scheduling constraints.
- **AIAssistant:** Analyzes timetable workload and classroom usage and provides recommendations.
- **GUI:** Provides the graphical interface for interacting with the application.

### 3. Class Design

#### 3.1 Course Class

The Course class stores course information.

**Attributes:**
- course_code
- title
- credit_hours
- instructor_id
- section_id
- requires_lab

**Responsibilities:**
- Store course details.
- Validate course information.
- Update course information.

#### 3.2 Instructor Class

The Instructor class manages instructor information.

**Attributes:**
- instructor_id
- name
- assigned_courses
- available_slots

**Responsibilities:**
- Store instructor details.
- Assign courses.
- Check instructor availability.
- Add available scheduling slots.

#### 3.3 Classroom Class

The Classroom class manages classroom information.

**Attributes:**
- room_number
- capacity
- room_type

**Responsibilities:**
- Store classroom details.
- Check classroom capacity.
- Verify classroom type.
- Ensure laboratory courses use laboratory rooms.

#### 3.4 Timetable Class

The Timetable class manages scheduled entries.

**Attribute:**
- entries

**Responsibilities:**
- Add timetable entries.
- Update timetable entries.
- Remove timetable entries.
- Display timetable information.
- Save timetable data in JSON format.
- Validate proposed updates before accepting them when a validator is provided.

#### 3.5 Scheduler Class

The Scheduler class is responsible for timetable generation and validation.

**Responsibilities:**
- Find available scheduling slots.
- Check instructor availability.
- Check classroom capacity and type.
- Prevent instructor conflicts.
- Prevent classroom conflicts.
- Prevent section conflicts.
- Generate a conflict-free timetable using a backtracking algorithm.
- Validate timetable entries.

#### 3.6 AIAssistant Class

The AIAssistant class provides rule-based timetable analysis.

**Responsibilities:**
- Calculate total scheduled classes.
- Analyze instructor workload.
- Analyze classroom usage.
- Provide workload recommendations.

### 4. Data Design

The application uses JSON files to store input and generated timetable information.

#### 4.1 Sample Data

The `sample_data.json` file contains:

- Courses
- Instructors
- Classrooms
- Available days
- Time slots
- Section sizes

#### 4.2 Timetable Data

The `timetable.json` file stores generated timetable entries.

Each entry contains:

- course_code
- instructor_id
- room_number
- section_id
- day
- time

#### 4.3 CSV Export

The application exports timetable information to `timetable.csv`.

The CSV file contains course, instructor, classroom, section, day, and time information.

### 5. Scheduling Algorithm

The application uses a backtracking algorithm to generate a timetable.

The scheduling process works as follows:

1. Load courses, instructors, classrooms, days, and time slots.
2. Find valid scheduling candidates for each course.
3. Check instructor availability.
4. Check classroom capacity.
5. Check classroom type.
6. Sort courses by the number of available candidates, scheduling the most constrained courses first.
7. Try placing each course in an available slot.
8. Reject placements that create instructor, classroom, or section conflicts.
9. Backtrack when a valid placement cannot be found.
10. Validate the completed timetable.
11. Return the timetable if no conflicts exist.

### 6. Validation Rules

The system applies the following validation rules:

- An instructor cannot teach two classes in the same time slot.
- A classroom cannot be assigned to two classes in the same time slot.
- A student section cannot have overlapping classes.
- An instructor must be available at the assigned time.
- Classroom capacity must be sufficient for the section.
- Laboratory courses must be assigned to laboratory classrooms.
- Invalid timetable updates must be rejected.

### 7. Graphical User Interface Design

The application uses Tkinter to provide a graphical interface.

The main interface includes:

- **Dashboard:** Displays general project information.
- **Generate Timetable:** Generates a weekly timetable.
- **View Timetable:** Displays scheduled classes.
- **Edit Selected Entry:** Allows users to modify timetable entries with validation.
- **Export CSV:** Exports timetable data.
- **AI Assistant:** Displays timetable analysis and recommendations.
- **Exit:** Closes the application.

### 8. Testing Design

The application uses Python's built-in unittest framework.

Two test files are included:

**test_scheduler.py**
- Tests successful timetable generation.
- Tests instructor conflicts.
- Tests classroom conflicts.
- Tests section conflicts.
- Tests instructor availability.
- Tests laboratory room requirements.

**test_timetable.py**
- Tests adding entries.
- Tests updating entries.
- Tests invalid update indexes.
- Tests invalid update fields.
- Tests rejected updates.
- Tests removing entries.
- Tests invalid removal indexes.

A total of 13 unit tests have been executed successfully.

### 9. AI-Assisted Feature

The application includes a rule-based intelligent assistant.

It analyzes instructor workload and classroom usage and provides recommendations based on predefined rules.

The assistant does not independently approve or modify timetable entries. The application's scheduler and validation logic remain responsible for checking scheduling constraints.

### 10. Conclusion

The Smart University Timetable Generator provides an automated approach to university timetable management.

It combines object-oriented design, backtracking-based scheduling, validation, a graphical user interface, timetable editing, CSV export, and rule-based timetable analysis.
