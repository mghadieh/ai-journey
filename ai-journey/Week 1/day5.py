from pathlib import Path
import json

folder = Path(__file__).parent
file_path = folder / "students.json"

print(file_path, file_path.exists())

with open(file_path, "r", encoding="utf-8") as f:
    loaded = json.load(f)
cntr = 0

def get_status(grade):
    if grade >= 90:
        return "Honor roll"
    elif grade < 80:
        return "Needs improvement"
    else:
        return "Good job"

def average(grades):
    return (sum(grades)/len(grades))

def top_student(students):
    top = students[0]
    for student in students:
        if student["grade"] > top["grade"]:
            top = student
    return top

def add_student(students, name, grade):
    for student in students:
        if student["name"] == name:
            return
    new_student = {"name":name, "grade": grade}
    students.append(new_student)

add_student(loaded, "Reem", 99)

with open(file_path, "w", encoding="utf-8") as f:
    json.dump(loaded, f, indent=2)

# building the report
report_file = folder / "report.txt"
with open (report_file, "w", encoding="utf-8") as f:
    for student in loaded:
        
        # text = student["name"] + ": " + str(student["grade"])+ ", " + get_status(student["grade"]) +".\n"
        text = f"{student["name"]}: {student["grade"]}, {get_status(student["grade"])}.\n"
        if get_status(student["grade"]) == "Honor roll":
            cntr += 1
        f.write(text)

    best = top_student(loaded)

    f.write(f"\nThe top student is: {best["name"]}, {best["grade"]}")

    all_grades=[]
    for student in loaded:
        all_grades.append(student["grade"])

    f.write(f"\nThe average grade is: {average(all_grades):.1f}")

    f.write(f"\nThere are {cntr} student(s) on the Honor roll.")

print(f"The report is saved to: {report_file}")