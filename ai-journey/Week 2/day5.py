from pathlib import Path
import json
import os
import requests

folder = Path(__file__).parent
input_file = folder / 'students.json'
output_file = folder / 'comments_report.txt'

api_key = os.environ.get("ANTHROPIC_API_KEY")

headers = {
    "x-api-key": api_key,
    "anthropic-version": "2023-06-01",
    "content-type": "application/json"
}

system = "You write one encouraging sentence for a school report."

#-- beginning of functions --#
def load_students(path):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

def get_status(grade):
    if grade >= 90:
        return "Honor roll!"
    elif grade < 80:
        return "Needs improvements."
    else:
        return "Good Job!"

def ask_claude(prompt, system=None, max_token=300):
    try:
        body ={
            "model": "claude-haiku-5-5",
            "max_tokens": max_token,
            "messages":[
                {"role": "user", "content": prompt}
            ]
        }

        if system != None:
            body["system"] = system

        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers= headers,
            json=body,
            timeout=30
        )

        response.raise_for_status()
        data = response.json()
        for item in data["content"]:
            if item["type"] == "text":
                return item["text"],data['usage'],data['stop_reason']
        return "No comment generated.",data['usage'], None
    except requests.exceptions.RequestException as e:
        print(e)
        if e.response is not None:
            print(e.response.text)
        return "No comment generated.",None, None


# -- Loading data --#

students = load_students(input_file)

c_input = 0
c_output = 0
lines = []

for student in students:
    status = get_status(student["grade"])
    prompt = f"Name:{student['name']}, grade:{student['grade']}, status:{status}"
    response, usage, stop_reason = ask_claude(prompt, system)

    if usage is not None:
        c_input += usage['input_tokens']
        c_output += usage['output_tokens']
    
    if stop_reason == 'max_tokens':
        input_text = f"{student['name']}, {student['grade']}, {status}, {response}, (cut off)."
    else:
        input_text = f"{student['name']}, {student['grade']}, {status}, {response}"

    lines.append(input_text)

with open(output_file, 'w', encoding='utf-8') as f:
    f.write("\n".join(lines))
print(f"Total tokens inputted: {c_input}.")
print(f"Total tokens output used: {c_output}.")
print(f"Report saved to {output_file}.")