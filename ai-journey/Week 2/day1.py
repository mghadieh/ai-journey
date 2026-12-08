from pathlib import Path
import json

folder = Path(__file__).parent
jsonFile = folder / "students.json"

def load_students(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            loaded = json.load(f)
        return loaded
    except FileNotFoundError:
        print("File not found")
        return []
    except json.JSONDecodeError:
        print("File is not valid")
        return []

    
student_list = load_students(jsonFile)
new_student_list = []
for s in student_list:
    if "grade" in s:
        new_student_list.append(s)
    else:
        print(f"{s['name']} is missing grade value/key pair.")

print(f"{len(new_student_list)} students were loaded")            