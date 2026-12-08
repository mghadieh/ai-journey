# from pathlib import Path
# folder = Path(__file__).parent
# file_path = folder / "notes.txt"

# with open (file_path, "w", encoding="utf-8") as f:
#     f.write("First Line.\n")
#     f.write("Second Line.")

# print("Save to: ", file_path)

# with open(file_path,"r", encoding="utf-8") as f:
#     text = f.read()
# print(text)

################################################

import json

# to create the students.json
# students =[
#     {"name": "Mohamad", "grade": 100},
#     {"name": "Ali", "grade": 92},
#     {"name": "Sara", "grade": 78},
#     {"name": "Omar", "grade": 85}    
# ]

# with open("students.json", "w", encoding="utf-8") as f:
#     json.dump(students, f, indent=2)

with open("students.json", "r", encoding="utf-8") as f:
    students = json.load(f)
print(students)



def get_status(grade):
    if grade >= 90:
        status = "Honor roll"
    elif grade >= 80:
        status =  "Good job"
    else:
        status = "Needs improvement"
    return status

def average(grades):
    return sum(grades) /len(grades)

def top_student(students):
    top = students[0]
    for s in students:
        if s["grade"] > top["grade"]: 
            top = s
    return top
    

grades = []
for s in students:
    status = get_status(s["grade"])     
    grades.append(s["grade"])
    print(f"{s['name']}, {s['grade']}, {status}")

best = top_student(students)
status = get_status(best["grade"])
print(f"Average grade: {average(grades):.2f}")   
print(f"{best['name']} received the highest grade *{best['grade']}* - {status}.")
