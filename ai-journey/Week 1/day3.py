students =[
    {"name": "Mohamad", "grade": 100},
    {"name": "Ali", "grade": 92},
    {"name": "Sara", "grade": 78},
    {"name": "Omar", "grade": 85}    
]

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
