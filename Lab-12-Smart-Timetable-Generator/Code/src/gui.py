
import tkinter as tk
from tkinter import ttk, messagebox
import json
import csv
from pathlib import Path

from src.course import Course
from src.instructor import Instructor
from src.classroom import Classroom
from src.scheduler import Scheduler
from src.ai_assistant import AIAssistant


class TimetableGUI:

    def __init__(self, root):

        self.root = root
        self.root.title("Smart University Timetable Generator")
        self.root.geometry("1100x700")
        self.root.minsize(900, 600)

        self.root.configure(bg="#F1F5F9")

        self.project_folder = Path(__file__).resolve().parent.parent

        self.create_dashboard()

    def create_dashboard(self):

        sidebar = tk.Frame(
            self.root,
            bg="#172554",
            width=230
        )
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="SMART TIMETABLE",
            bg="#172554",
            fg="white",
            font=("Arial", 16, "bold")
        ).pack(pady=30)

        menu_items = [
            "Dashboard",
            "Generate Timetable",
            "View Timetable",
            "AI Assistant",
            "Exit"
        ]

        for item in menu_items:

            tk.Button(
                sidebar,
                text=item,
                bg="#1E3A8A",
                fg="white",
                font=("Arial", 11),
                relief="flat",
                anchor="w",
                padx=20,
                pady=12,
                command=lambda name=item: self.handle_menu(name)
            ).pack(fill="x", padx=10, pady=5)

        self.content = tk.Frame(
            self.root,
            bg="#F1F5F9"
        )

        self.content.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.show_dashboard()

    def clear_content(self):

        for widget in self.content.winfo_children():
            widget.destroy()

    def show_dashboard(self):

        self.clear_content()

        tk.Label(
            self.content,
            text="University Dashboard",
            bg="#F1F5F9",
            fg="#172554",
            font=("Arial", 24, "bold")
        ).pack(anchor="w", padx=30, pady=30)

        cards = tk.Frame(
            self.content,
            bg="#F1F5F9"
        )

        cards.pack(fill="x", padx=20)

        information = [
            ("Courses", "5"),
            ("Instructors", "3"),
            ("Classrooms", "3")
        ]

        for title, number in information:

            card = tk.Frame(
                cards,
                bg="white",
                padx=30,
                pady=25
            )

            card.pack(
                side="left",
                expand=True,
                fill="both",
                padx=10
            )

            tk.Label(
                card,
                text=title,
                bg="white",
                fg="#64748B",
                font=("Arial", 12)
            ).pack()

            tk.Label(
                card,
                text=number,
                bg="white",
                fg="#2563EB",
                font=("Arial", 25, "bold")
            ).pack(pady=10)

        tk.Label(
            self.content,
            text="Welcome to Smart University Timetable Generator",
            bg="#F1F5F9",
            fg="#334155",
            font=("Arial", 15)
        ).pack(pady=60)

        tk.Button(
            self.content,
            text="Generate New Timetable",
            bg="#2563EB",
            fg="white",
            font=("Arial", 12, "bold"),
            padx=25,
            pady=12,
            relief="flat",
            command=self.generate_timetable
        ).pack()

    def handle_menu(self, name):

        if name == "Dashboard":
            self.show_dashboard()

        elif name == "Generate Timetable":
            self.generate_timetable()

        elif name == "View Timetable":
            self.view_timetable()

        elif name == "AI Assistant":
            self.show_ai_assistant()

        elif name == "Exit":
            self.root.destroy()

    def generate_timetable(self):

        try:

            file_path = (
                self.project_folder /
                "data" /
                "sample_data.json"
            )

            with open(file_path, "r", encoding="utf-8") as file:
                data = json.load(file)

            courses = [
                Course(**item)
                for item in data["courses"]
            ]

            # Load instructors and their individual availability

            instructors = []

            for item in data["instructors"]:

                instructor = Instructor(
                    instructor_id=item["instructor_id"],
                    name=item["name"],
                    assigned_courses=item["assigned_courses"]
                )

                for slot in item.get("available_slots", []):

                    instructor.add_available_slot(
                        slot["day"],
                        slot["time"]
                    )

                instructors.append(instructor)

            classrooms = [
                Classroom(**item)
                for item in data["classrooms"]
            ]

            scheduler = Scheduler(
                courses=courses,
                instructors=instructors,
                classrooms=classrooms,
                days=data["days"],
                time_slots=data["time_slots"],
                section_sizes=data["sections"]
            )

            timetable = scheduler.generate_timetable()

            self.current_scheduler = scheduler
            self.current_timetable = timetable
            self.current_instructors = instructors
            self.current_classrooms = classrooms

            output_file = (
                self.project_folder /
                "data" /
                "timetable.json"
            )

            timetable.save_timetable(str(output_file))

            self.view_timetable()

            messagebox.showinfo(
                "Success",
                "Timetable generated successfully!"
            )

        except Exception as error:

            messagebox.showerror(
                "Generation Error",
                str(error)
            )

    def view_timetable(self):

        self.clear_content()

        tk.Label(
            self.content,
            text="Weekly Timetable",
            bg="#F1F5F9",
            fg="#172554",
            font=("Arial", 22, "bold")
        ).pack(anchor="w", padx=30, pady=25)

        columns = (
            "Day",
            "Time",
            "Course",
            "Instructor",
            "Room",
            "Section"
        )

        table = ttk.Treeview(
            self.content,
            columns=columns,
            show="headings"
        )

        for column in columns:

            table.heading(
                column,
                text=column
            )

            table.column(
                column,
                width=110,
                anchor="center"
            )

        table.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=20
        )

        file_path = (
            self.project_folder /
            "data" /
            "timetable.json"
        )

        if file_path.exists():

            with open(file_path, "r", encoding="utf-8") as file:
                entries = json.load(file)

            for index, entry in enumerate(entries):

                table.insert(
                    "",
                    "end",
                    iid=str(index),
                    values=(
                        entry["day"],
                        entry["time"],
                        entry["course_code"],
                        entry["instructor_id"],
                        entry["room_number"],
                        entry["section_id"]
                    )
                )

        else:

            messagebox.showinfo(
                "Information",
                "Generate a timetable first."
            )

        tk.Button(
            self.content,
            text="Edit Selected Entry",
            bg="#2563EB",
            fg="white",
            font=("Arial", 11, "bold"),
            command=lambda: self.edit_timetable_entry(table)
        ).pack(pady=5)

        tk.Button(
            self.content,
            text="Export CSV",
            bg="#16A34A",
            fg="white",
            font=("Arial", 11, "bold"),
            command=self.export_csv
        ).pack(pady=5)

    def export_csv(self):

        try:

            file_path = (
                self.project_folder /
                "data" /
                "timetable.json"
            )

            if not file_path.exists():

                messagebox.showwarning(
                    "Warning",
                    "Please generate a timetable first."
                )
                return

            with open(file_path, "r", encoding="utf-8") as file:
                entries = json.load(file)

            csv_path = (
                self.project_folder /
                "data" /
                "timetable.csv"
            )

            with open(
                csv_path,
                "w",
                newline="",
                encoding="utf-8"
            ) as file:

                writer = csv.writer(file)

                writer.writerow([
                    "Day",
                    "Time",
                    "Course",
                    "Instructor",
                    "Room",
                    "Section"
                ])

                for entry in entries:

                    writer.writerow([
                        entry["day"],
                        entry["time"],
                        entry["course_code"],
                        entry["instructor_id"],
                        entry["room_number"],
                        entry["section_id"]
                    ])

            messagebox.showinfo(
                "Export Successful",
                f"CSV file saved successfully:\n{csv_path}"
            )

        except Exception as error:

            messagebox.showerror(
                "Export Error",
                str(error)
            )

    def show_ai_assistant(self):

        self.clear_content()

        tk.Label(
            self.content,
            text="AI Timetable Assistant",
            bg="#F1F5F9",
            fg="#172554",
            font=("Arial", 22, "bold")
        ).pack(anchor="w", padx=30, pady=25)

        tk.Label(
            self.content,
            text="Analyze your generated timetable and get suggestions.",
            bg="#F1F5F9",
            fg="#475569",
            font=("Arial", 12)
        ).pack(anchor="w", padx=30, pady=5)

        result_box = tk.Text(
            self.content,
            height=20,
            width=80,
            font=("Arial", 11),
            bg="white",
            fg="#334155",
            wrap="word"
        )

        result_box.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=20
        )

        if not hasattr(self, "current_timetable"):

            result_box.insert(
                "end",
                "Please generate a timetable first."
            )

            result_box.config(state="disabled")
            return

        assistant = AIAssistant(
            self.current_timetable,
            self.current_instructors,
            self.current_classrooms
        )

        suggestions = assistant.get_suggestions()

        for suggestion in suggestions:
            result_box.insert("end", suggestion + "\n\n")

        result_box.config(state="disabled")

    def edit_timetable_entry(self, table):

        selected = table.selection()

        if not selected:

            messagebox.showwarning(
                "Selection Required",
                "Please select a timetable entry first."
            )
            return

        if not hasattr(self, "current_timetable"):

            messagebox.showwarning(
                "Information",
                "Please generate a timetable first."
            )
            return

        index = int(selected[0])

        entry = self.current_timetable.entries[index]

        edit_window = tk.Toplevel(self.root)
        edit_window.title("Edit Timetable Entry")
        edit_window.geometry("400x400")
        edit_window.resizable(False, False)

        tk.Label(
            edit_window,
            text="Edit Timetable Entry",
            font=("Arial", 16, "bold")
        ).pack(pady=15)

        fields = {}

        options = {
            "day": self.current_scheduler.days,
            "time": self.current_scheduler.time_slots,
            "instructor_id": [
                instructor.instructor_id
                for instructor in self.current_instructors
            ],
            "room_number": [
                classroom.room_number
                for classroom in self.current_classrooms
            ]
        }

        for field, choices in options.items():

            tk.Label(
                edit_window,
                text=field.replace("_", " ").title(),
                font=("Arial", 10)
            ).pack(pady=5)

            combo = ttk.Combobox(
                edit_window,
                values=choices,
                state="readonly",
                width=30
            )

            combo.set(entry[field])
            combo.pack()

            fields[field] = combo

        def save_changes():

            changes = {
                field: widget.get()
                for field, widget in fields.items()
            }

            try:

                self.current_timetable.update_entry(
                    index,
                    validator=self.current_scheduler.validate_conflicts,
                    **changes
                )

                output_file = (
                    self.project_folder /
                    "data" /
                    "timetable.json"
                )

                self.current_timetable.save_timetable(
                    str(output_file)
                )

                edit_window.destroy()
                self.view_timetable()

                messagebox.showinfo(
                    "Success",
                    "Timetable entry updated successfully!"
                )

            except Exception as error:

                messagebox.showerror(
                    "Validation Error",
                    str(error)
                )

        tk.Button(
            edit_window,
            text="Save Changes",
            bg="#16A34A",
            fg="white",
            font=("Arial", 11, "bold"),
            command=save_changes
        ).pack(pady=25)


if __name__ == "__main__":

    root = tk.Tk()

    app = TimetableGUI(root)

    root.mainloop()
