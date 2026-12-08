from pathlib import Path
import json
import os
import requests
#------------- End of imports -------------#

api_key = os.environ.get("ANTHROPIC_API_KEY")

folder = Path(__file__).parent
jsonFile = folder/ "students.json"

headers = {
    "x-api-key": api_key,
    "anthropic-version": "2023-06-01",
    "content-type": "application/json"
}

#------------- End of pre-requisites -------------#

def load_students(path):
    try:
        with open(path, 'r', encoding='utf-8') as f:
            loaded = json.load(f)
        return loaded
    except Exception as e:
        print("Error!!", e)
        return []

def get_status(grade):
    if grade >= 90:
        return "Honor roll"
    elif grade < 80:
        return "Needs improvement"
    else:
        return "Good job"

def ask_claude(prompt, system=None, max_tokens=300):
    try:
        body = {
            "model": "claude-haiku-5-5",
            "max_tokens": max_tokens,
            "messages": [
            {"role": "user", "content": prompt}
            ],
        }

        if system is not None:
            body["system"] = system

        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers= headers,
            json=body,
            timeout=30
        )
        response.raise_for_status()
        data = response.json()

        return data['stop_reason'],data['usage'], data['content'][0]['text']
    except requests.exceptions.RequestException as e:
        print(e)
        return None, None, None

#------------- End of functions -------------#

student_list = load_students(jsonFile)
system = "You write one encouraging sentence for a school report."
c_input = 0
c_output = 0

for student in student_list:
    status = get_status(student["grade"])
    prompt_sent = f"Name:{student['name']},grade:{student['grade']},status:{status}"
    stop_reason,usage, reply_Claude = ask_claude(prompt_sent, system)
    if reply_Claude is not None:
        c_input += usage['input_tokens']
        c_output += usage['output_tokens']   
        print(reply_Claude)
        if stop_reason == 'max_tokens':
            print(f'Max token has been reached for {student["name"]}.')
    else:
        print(f"{student['name']} is skipped.")

print(f"Total input token usage is {c_input}.\nTotal output token usage is {c_output}.")