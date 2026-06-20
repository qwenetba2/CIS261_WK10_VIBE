#Diane Sproule
#CIS261
#WK10 VIBE CODING



"""Student Grade Calculator

This program manages student records and calculates grades for three tests.
Each student record stores a student name, student ID, and three numeric scores.
"""

from dataclasses import dataclass, field
from typing import List
import sys

try:
    import termios
    import tty
    HAS_TERMIOS = True
except ImportError:
    import msvcrt
    HAS_TERMIOS = False


@dataclass
class Student:
    name: str
    student_id: str
    test_scores: List[float] = field(default_factory=list)
    average: float = 0.0
    grade: str = ""

    def __post_init__(self) -> None:
        if self.test_scores:
            self.calculate_results()

    def calculate_results(self) -> None:
        if self.test_scores:
            self.average = sum(self.test_scores) / len(self.test_scores)
        else:
            self.average = 0.0
        self.grade = self.compute_letter_grade()

    def compute_letter_grade(self) -> str:
        if self.average >= 90:
            return "A"
        if self.average >= 80:
            return "B"
        if self.average >= 70:
            return "C"
        if self.average >= 60:
            return "D"
        return "F"

    def summary(self) -> str:
        scores = ", ".join(f"{score:.2f}" for score in self.test_scores)
        return (
            f"Name: {self.name}\n"
            f"ID: {self.student_id}\n"
            f"Test scores: {scores}\n"
            f"Average: {self.average:.2f}%\n"
            f"Letter grade: {self.grade}\n"
        )


def get_string(prompt: str, allow_empty: bool = False) -> str:
    while True:
        value = input(prompt).strip()
        if value or allow_empty:
            return value
        print("This field cannot be empty.")


def get_float(prompt: str, min_value: float = 0.0, max_value: float = 100.0) -> float:
    while True:
        try:
            value = float(input(prompt).strip())
        except ValueError:
            print("Please enter a valid number.")
            continue
        if value < min_value or value > max_value:
            print(f"Please enter a number between {min_value} and {max_value}.")
            continue
        return value


def get_menu_choice(prompt: str) -> str:
    if not sys.stdin.isatty():
        return input(prompt).strip()

    if HAS_TERMIOS:
        print(prompt, end="", flush=True)
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            choice = sys.stdin.read(1)
            # discard any leftover characters until a newline is found
            while True:
                next_char = sys.stdin.read(1)
                if not next_char or next_char == "\n" or next_char == "\r":
                    break
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        print()
        return choice
    else:
        print(prompt, end="", flush=True)
        choice = msvcrt.getch().decode("utf-8", errors="ignore")
        print()
        return choice


def add_student_record(records: List[Student]) -> None:
    while True:
        print("\nAdd a new student record")
        name = get_string("Student name: ")
        student_id = get_string("Student ID: ")
        test_scores = [
            get_float("Test 1 score: "),
            get_float("Test 2 score: "),
            get_float("Test 3 score: "),
        ]
        record = Student(name=name, student_id=student_id, test_scores=test_scores)
        record.calculate_results()
        records.append(record)
        print("Student record added successfully.")

        again = get_string("Add another student? (yes/no): ").lower()
        if again not in {"y", "yes"}:
            save_student_records(records)
            break


def list_student_records(records: List[Student]) -> None:
    if not records:
        print("No student records available.\n")
        return

    header = f"{'ID':<10} {'Name':<20} {'Test 1':>8} {'Test 2':>8} {'Test 3':>8} {'Avg':>8} {'Grade':>7}"
    separator = '-' * len(header)
    print("\nStudent records:")
    print(separator)
    print(header)
    print(separator)
    for record in records:
        test1, test2, test3 = record.test_scores
        print(f"{record.student_id:<10} {record.name:<20} {test1:8.2f} {test2:8.2f} {test3:8.2f} {record.average:8.2f} {record.grade:>7}")
    print(separator)
    print()


def show_student_summary(records: List[Student]) -> None:
    if not records:
        print("No student records available.\n")
        return
    student_id = get_string("Enter the Student ID to view details: ")
    for record in records:
        if record.student_id == student_id:
            print("\n--- Student Summary ---")
            print(record.summary())
            return
    print("Student ID not found.\n")


def search_student_by_name(records: List[Student]) -> None:
    if not records:
        print("No student records available.\n")
        return
    search_name = get_string("Enter the student name to search: ").lower()
    matches = [record for record in records if search_name in record.name.lower()]
    if not matches:
        print("No students found with that name.\n")
        return

    print("\nSearch results:")
    header = f"{'ID':<10} {'Name':<20} {'Test 1':>8} {'Test 2':>8} {'Test 3':>8} {'Avg':>8} {'Grade':>7}"
    separator = '-' * len(header)
    print(separator)
    print(header)
    print(separator)
    for record in matches:
        test1, test2, test3 = record.test_scores
        print(f"{record.student_id:<10} {record.name:<20} {test1:8.2f} {test2:8.2f} {test3:8.2f} {record.average:8.2f} {record.grade:>7}")
    print(separator)
    print()


def format_student_record(record: Student) -> str:
    test1, test2, test3 = record.test_scores
    return (
        f"{record.name}|{record.student_id}|{test1:.2f}|{test2:.2f}|{test3:.2f}|{record.average:.2f}|{record.grade}"
    )


def parse_student_record_line(line: str) -> Student | None:
    parts = line.strip().split("|")
    if len(parts) < 7:
        return None

    name, student_id, test1, test2, test3, average_value, grade_value = (
        parts[0], parts[1], parts[2], parts[3], parts[4], parts[5], parts[6]
    )
    try:
        scores = [float(test1), float(test2), float(test3)]
    except ValueError:
        return None

    student = Student(name=name, student_id=student_id, test_scores=scores)
    student.calculate_results()

    # Prefer computed values but keep the file-provided grade if it matches.
    try:
        file_average = float(average_value)
        if abs(file_average - student.average) > 0.01:
            student.average = file_average
    except ValueError:
        pass

    if grade_value:
        student.grade = grade_value

    return student


def save_student_records(records: List[Student], filename: str = "student_grades.txt") -> None:
    if not records:
        print("No student records available.\n")
        return

    try:
        with open(filename, "w", encoding="utf-8") as file:
            for record in records:
                file.write(format_student_record(record) + "\n")
        print(f"Student records saved to '{filename}'.\n")
    except OSError as error:
        print(f"Error saving records to '{filename}': {error}\n")


def load_student_records(filename: str = "student_grades.txt") -> List[Student]:
    records: List[Student] = []
    try:
        with open(filename, "r", encoding="utf-8") as file:
            for line in file:
                stripped_line = line.strip()
                if not stripped_line:
                    continue
                if stripped_line.lower().startswith("name|id|test1|test2|test3|average|grade"):
                    continue
                student = parse_student_record_line(stripped_line)
                if student is not None:
                    records.append(student)
    except FileNotFoundError:
        print("No existing student grade file found. Starting with an empty class list.")
    except OSError as error:
        print(f"Error loading records from '{filename}': {error}")
    return records


def print_class_statistics(records: List[Student]) -> None:
    if not records:
        print("No student records available.\n")
        return

    averages = [record.average for record in records]
    highest = max(averages)
    lowest = min(averages)
    class_average = sum(averages) / len(averages)

    print("\n--- Class Statistics ---")
    print(f"Highest average: {highest:.2f}%")
    print(f"Lowest average:  {lowest:.2f}%")
    print(f"Class average:   {class_average:.2f}%")
    print("------------------------\n")


def display_menu(actions: dict) -> None:
    print("\nMenu:")
    for key, (label, _) in actions.items():
        print(f"  {key}. {label}")
    print("  ESC. Quit")


def main() -> None:
    records = load_student_records()
    if records:
        print(f"Loaded {len(records)} student record(s) from 'student_grades.txt'.")
    else:
        print("Starting with no student records.")

    actions = {
        "1": ("Add student record", add_student_record),
        "2": ("List student records", list_student_records),
        "3": ("View student summary", show_student_summary),
        "4": ("Search students by name", search_student_by_name),
        "5": ("Class statistics", print_class_statistics),
        "6": ("Save records to file", lambda recs: save_student_records(recs)),
        "7": ("Quit", None),
    }

    print("Welcome to the Student Grade Calculator")
    while True:
        display_menu(actions)
        choice = get_menu_choice("Choose an option: ").strip()
        if choice == "\x1b" or choice == "7":
            break
        action = actions.get(choice)
        if action:
            action_func = action[1]
            if action_func:
                action_func(records)
        else:
            print("Please select a valid menu option.")

    if records:
        save_student_records(records)
    print("Goodbye.")


if __name__ == "__main__":
    main()
