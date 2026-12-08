from pathlib import Path
import json

folder = Path(__file__).parent

input_file = folder / "students.json"

def count_above(students, limit):
    count = 0
    for s in students:
        if s["grade"] > limit:
            count += 1
    return count

with open (input_file, "r", encoding="utf-8") as f:
    loaded = json.load(f)

limit = 90
high_scorers = count_above(loaded, limit)

print(f"{high_scorers} students scored above {limit}")