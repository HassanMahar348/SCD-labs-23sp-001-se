
# Smart University Timetable Generator

## Project Overview

The Smart University Timetable Generator is a Python-based application developed to automate the process of generating and managing university timetables.

The application generates weekly timetables while considering instructor availability, classroom capacity, classroom type, and scheduling conflicts. It also provides an interactive graphical user interface for viewing and editing timetable entries.

## Project Objectives

- Automate university timetable generation.
- Manage courses, instructors, and classrooms.
- Prevent instructor, classroom, and section scheduling conflicts.
- Validate timetable changes before accepting them.
- Provide an AI-assisted timetable analysis feature.
- Export generated timetables into CSV format.

## Features

### 1. Timetable Generation
Automatically generates a weekly timetable using available days, time slots, instructors, and classrooms.

### 2. Timetable Management
Displays scheduled courses with:
- Course Code
- Instructor
- Classroom
- Section
- Day
- Time

### 3. Timetable Editing
Allows users to select and edit timetable entries.

### 4. Conflict Validation
Checks:
- Instructor scheduling conflicts.
- Classroom double-booking.
- Student section overlaps.
- Instructor availability.
- Classroom capacity.
- Laboratory room requirements.

### 5. AI Assistant
Provides timetable analysis, instructor workload information, classroom usage statistics, and recommendations.

### 6. CSV Export
Exports the generated timetable into a CSV file for further use.

## Technologies Used

- Python
- Tkinter
- JSON
- CSV
- Python Unittest
- Object-Oriented Programming

## Project Structure

```text
Smart-Timetable-Generator/
│
├── data/
│   ├── sample_data.json
│   ├── timetable.json
│   └── timetable.csv
│
├── docs/
│   ├── requirements.md
│   ├── design.md
│   ├── usecase.puml
│   ├── usecase.png
│   ├── class_diagram.puml
│   ├── class_diagram.png
│   ├── flowchart.puml
│   └── flowchart.png
│
├── src/
│   ├── main.py
│   ├── course.py
│   ├── instructor.py
│   ├── classroom.py
│   ├── timetable.py
│   ├── scheduler.py
│   ├── ai_assistant.py
│   └── gui.py
│
├── tests/
│   ├── test_scheduler.py
│   └── test_timetable.py
│
├── README.md
└── .gitignore
```

## Installation

### Step 1: Install Python

Install Python on your computer.

### Step 2: Open Project Folder

Open the project folder in Visual Studio Code.

### Step 3: Run the Application

Open the terminal and execute:

```bash
py -m src.gui
```

## Running Unit Tests

To run all unit tests, execute:

```bash
py -m unittest discover -s tests -v
```

## Testing Results

The project includes 13 unit tests.

- 6 Scheduler tests
- 7 Timetable tests

All 13 tests passed successfully.

## AI Assistant

The application includes a rule-based intelligent timetable assistant that analyzes scheduled classes, instructor workload, and classroom usage.

It provides recommendations based on timetable analysis. All scheduling changes remain subject to the application's validation logic.

## Project Information

**Course:** Software Construction and Development

**Course Code:** CSE-301

**Semester:** Fall 2026

**Project:** Smart University Timetable Generator

**University:** UIT University

**Department:** Computer Science
