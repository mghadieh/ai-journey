import requests
import os

api_key = os.environ.get("ANTHROPIC_API_KEY")

headers = {
    "x-api-key": api_key,
    "anthropic-version": "2023-06-01",
    "content-type": "application/json"
}

def ask_claude(prompt, system=None, max_tokens=100):
    try:
        body = {
            "model": "claude-haiku-5-5",
            "max_tokens": max_tokens,
            "messages":[
                {"role": "user", "content": prompt}
            ]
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
system = "You are kind teacher assistant that will give students a one line comment on their report cards."
lines = []
students = [
    {"name": "Mo", "grade": 0},
    {"name": "Ali", "grade": 25},
    {"name": "Reem", "grade": 50},
    {"name": "Zayn", "grade": 100},
]

for student in students:
    prompt = f"{student['name']},{student['grade']}"
    comment, usage, stop_reason = ask_claude(prompt, system, max_tokens=300)

    if usage is not None:
        c_input += usage['input_tokens']
        c_output += usage['output_tokens']

    line = f"{student['name']}, {student['grade']}, {comment}"
    lines.append(line)

print(lines)