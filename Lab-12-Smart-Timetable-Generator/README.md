# Lab 12 — Smart University Timetable Generator

**Course:** CSE-301 — Software Construction and Development  
**Institution:** UIT University — Department of Computer Science  
**Student Name:** Hassan Asad Mahar  
**Student ID:** 23SP-001-SE  
**Session:** Fall 2026

## 1. Project Overview

The Smart University Timetable Generator is a Python-based application designed to generate and manage university class timetables.

The application schedules courses, instructors, classrooms, days, and time slots while checking scheduling constraints. It also provides a graphical user interface, timetable editing, conflict validation, and an AI Assistant for timetable analysis.

## 2. Main Features

- Automatic university timetable generation.
- Course, instructor, and classroom scheduling.
- Instructor availability checking.
- Classroom capacity and laboratory requirement checking.
- Detection of instructor, classroom, and section conflicts.
- View and edit timetable entries.
- Validation before accepting timetable changes.
- Save timetable data in JSON format.
- Export timetable data to CSV.
- Rule-based AI Assistant recommendations.
- Unit testing using Python unittest.

## 3. Technologies Used

- Python
- Tkinter
- Object-Oriented Programming (OOP)
- JSON
- CSV
- Python unittest
- PlantUML
- Git and GitHub

## 4. Project Structure

```text
Lab-12-Smart-Timetable-Generator/
│
├── README.md
├── scd-lab12.pdf
│
└── Code/
    ├── README.md
    ├── .gitignore
    │
    ├── data/
    │   ├── sample_data.json
    │   ├── timetable.json
    │   └── timetable.csv
    │
    ├── docs/
    │   ├── class_diagram.png
    │   ├── class_diagram.puml
    │   ├── flowchart.png
    │   ├── flowchart.puml
    │   ├── usecase.png
    │   ├── usecase.puml
    │   ├── requirements.md
    │   └── design.md
    │
    ├── src/
    │   ├── main.py
    │   ├── gui.py
    │   ├── course.py
    │   ├── instructor.py
    │   ├── classroom.py
    │   ├── scheduler.py
    │   ├── timetable.py
    │   └── ai_assistant.py
    │
    └── tests/
        ├── test_scheduler.py
        └── test_timetable.py
```

## 5. Installation and Execution

### Requirements

- Python 3
- Tkinter (included with many standard Python installations)

### Run the Application

Open PowerShell or terminal inside the `Code` folder and execute:

```bash
py -m src.main
```

### Run Unit Tests

Execute:

```bash
py -m unittest discover -s tests -v
```

## 6. Testing

The project includes unit tests for timetable generation, scheduling conflicts, instructor availability, classroom requirements, and timetable editing.

**Latest test result:** 13 tests passed successfully.

## 7. Documentation

The `docs` folder contains:

- Use Case Diagram
- Class Diagram
- Flowchart
- Requirements Documentation
- Design Documentation

Both PlantUML source files and rendered PNG diagrams are included.

## 8. AI Assistant

The application includes a rule-based AI Assistant that analyzes the generated timetable. It reports instructor workload and classroom usage and provides recommendations.

Its suggestions are advisory. The application's validation logic remains responsible for checking timetable constraints.

## 9. Project Report

The complete Lab 12 report is available here:

[scd-lab12.pdf](./scd-lab12.pdf)

## 10. GitHub Repository

[View CSE-301 Lab Repository](https://github.com/HassanMahar348/SCD-labs-23sp-001-se)

---

**Course:** CSE-301 — Software Construction and Development  
**UIT University — Department of Computer Science**  
**Fall 2026**