student = {"name": "Ali", "grade" : 85}
# print(student["name"], student["grade"])
student["grade"] = 92
student["class"] = "7B"
print(student)

if student["grade"] >= 90:
    print("Honor roll")
else:
    print("Not on honor roll")

print()
print("######################################")
print()

students =[
    {"name": "Ali"                                                                                                                          , "grade": 92},
    {"name": "Sara", "grade": 78},
    {"name": "Omar", "grade": 85},
    {"name": "Mohamad", "grade": 100}
]

total = 0
highest = 0
highest_student = ""
for s in students:
    total += s["grade"]
    if s["grade"] > highest:
        highest = s["grade"]
        highest_student = s["name"]
        
    if s["grade"] >= 90:
        status = "Honor roll"
    elif s["grade"] >= 80:
        status =  "Good job"
    else:
        status = "Needs improvement"
    print(f"{s['name']}, {s['grade']}, {status}")

print(f'Average grade: {total / len(students)}')
print(f'Highest grade "{highest}" was received by "{highest_student.upper()}".')
