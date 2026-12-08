import requests
import os
from pathlib import Path
import json

folder = Path(__file__).parent
output_f = folder / 'results.txt'

api_key = os.environ.get("ANTHROPIC_API_KEY")

students = [
    {"name": "Mo", "grade": 0},
    {"name": "Ali", "grade": 25},
    {"name": "Reem", "grade": 50},
    {"name": "Zayn", "grade": 100},
]

headers = {
    "x-api-key": api_key,
    "anthropic-version": "2023-06-01",
    "content-type": "application/json"
}

def ask_claude(messages, system=None, max_tokens=500):
    try:
        body = {
            "model": "claude-haiku-5-5",
            "max_tokens": max_tokens,
            "messages": messages   
        }

        if system is not None:
            body["system"] = system

        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            json=body,
            timeout= 30,
            headers=headers
        )

        response.raise_for_status()
        data = response.json()
        for item in data["content"]:
            if item["type"] == "text":
                return item["text"],data["usage"],data["stop_reason"]
        return "No comment generated",data['usage'],data['stop_reason']
    except requests.exceptions.RequestException as e:
        print (e)
        if e.response is not None:
            print (e.response.text)
        return None,None,None


rules = """You are a kind teacher assistant.

Rules:
- Write exactly one sentence, in plain text with no Markdown or asterisks.
- Use only the facts given (the name and the score out of 100). Do not invent reasons.
- Include the student's name.
- Match the tone to the score: encouraging, honest, never harsh."""

system_a = "You are a kind teacher assistant."
system_b = rules
system_c = rules + """

Example
Input: Student: Sam. Score: 62 out of 100.
Output: Sam, a score of 62 out of 100 shows a steady base to build on, and regular practice can raise it further."""

modes = [
    ("A", system_a, "{name},{grade}"),
    ("A2", system_a, "Student: {name}. Score: {grade} out of 100."),
    ("B", system_b, "Student: {name}. Score: {grade} out of 100."),
    ("C", system_c, "Student: {name}. Score: {grade} out of 100.")
]

results = []
name_in_reply = {}
astrick = {}
question = {}
counters = [
    {"name_in_reply": name_in_reply},
    {"asterick": astrick},
    {"question": question},
]

for student in students:
    for label, system, template in modes:
        prompt = template.format(name=student['name'],grade=student['grade'])
        messages = [{"role": "user", "content":prompt}]
        reply, usage, stop_reason = ask_claude(messages, system=system)

        output = f"{label}, {student['name']}, {reply}"
        results.append(output)

        if label not in name_in_reply:
            name_in_reply[label] = 0
            astrick[label] = 0
            question[label] = 0
        if reply is not None:
            if student['name'] in reply:
                name_in_reply[label] += 1
            if '*' not in reply:
                astrick[label] += 1
            if '?' not in reply:
                question[label] += 1

    results.append('\n----------------\n')





# with open(output_f, 'w', encoding='utf-8') as f:
#     f.write("\n".join(results))
#     f.write("\n")
#     for counter in counters:
#         f.write(json.dumps(counter)+"\n")

labels = name_in_reply  # A, A2, B, C

for label in labels:
    values = []

    for outer in counters:
        for metric_name, inner in outer.items():
            values.append(f"{metric_name}={inner.get(label, 0)}")

    print(f"{label}: " + ", ".join(values))