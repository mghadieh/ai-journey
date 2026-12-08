import requests
import os
import json
from pathlib import Path

folder = Path(__file__).parent
results_file = folder / 'results.json'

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

def parse_reply(text):
    if text is None:
        print("No data to parse.")
        return None
    
    expected_items={"name": str, "comment": str, "follow_up": bool}
    try:
        dict_reply = json.loads(text)

        if not isinstance(dict_reply, dict):
            print(f"Expected a dictionary, got {type(dict_reply)}")
            return None

        for key, kind in expected_items.items():
            if key not in dict_reply:
                print(f"missing key: {key}")
                return None
            elif not isinstance(dict_reply[key], expected_items[key]):
                print(f"{key}: expected type {kind.__name__}, got {type(dict_reply.get(key)).__name__}")
                return None

        clean_dict_reply = {key: dict_reply[key] for key in expected_items}      

        return clean_dict_reply
    except json.JSONDecodeError as e:
        print("Not a valid JSON:", e)
        return None

system = """You are a kind teacher assistant.

Rules:
- Return JSON object only. no plain text, no Markdown or asterisks and no code fence.
- JSON keys are "name" that holds a string, "comment" which holds a string and is one sentence and "follow_up" must be true when the score is below 50 otherwise false. true and false must not have quotes
- Use only the facts given (the name and the score out of 100). Do not invent reasons.
- Include the student's name.
- Match the tone to the score: encouraging, honest, never harsh."""

students = [
    {"name": "Mo", "grade": 0},
    {"name": "Ali", "grade": 25},
    {"name": "Reem", "grade": 50},
    {"name": "Zayn", "grade": 100},
]
results = []
failed = 0
parsed_1 = 0
parsed_2 = 0
for student in students:
    prompt = f"student name: {student['name']}, grade: {student['grade']} out of 100."
    for attempt in range(2):
        reply, usage, stop_reason = ask_claude(prompt, system, max_tokens=500)
        parsed = parse_reply(reply)
        if parsed is not None:
            results.append(parsed)
            if attempt == 0:
                parsed_1 += 1
            else:
                parsed_2 +=1
            break
        if stop_reason == 'max_tokens':
            print(f"Reply cut off for student {student['name']}. Raise max tokens.")
            failed += 1
            break
    else:
        print(f"No data for student {student['name']}.")
        failed += 1

print(f"Parsed from the first attempt: {parsed_1}.")
print(f"Parsed from the second attempt: {parsed_2}.")
print(f"Failed to parse: {failed}.")

with open(results_file, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)


## for testing parse_reply function  ##

# fake_replies = [
#     # 1: clean, valid
#     '{"name": "Mo", "comment": "Keep going.", "follow_up": true}',

#     # 2: wrapped in a code fence
#     """```json
# {"name": "Mo", "comment": "Keep going.", "follow_up": true}
# ```""",

#     # 3: a sentence before the JSON
#     'Here is the result: {"name": "Mo", "comment": "Keep going.", "follow_up": true}',

#     # 4: trailing comma inside the object
#     '{"name": "Mo", "comment": "Keep going.", "follow_up": true,}',

#     # 5: follow_up key missing
#     '{"name": "Mo", "comment": "Keep going."}',

#     # 6: follow_up is text "true", not a real true
#     '{"name": "Mo", "comment": "Keep going.", "follow_up": "true"}',

#     # 7: no text at all (a failed API call)
#     None,

#     # 7: extra key/value 'mood'
#     '{"name": "Mo", "comment": "Keep going.", "follow_up": true, "mood": "meh"}',
# ]

# for number, text in enumerate(fake_replies, start=1):
#     print(f"--- Test {number} ---")
#     result = parse_reply(text)
#     print("returned:", result)