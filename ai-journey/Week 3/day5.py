import anthropic
from pathlib import Path
import json
import re

def load_students(path):
    try:
        with open(path, 'r', encoding='utf-8') as f:
            loaded = json.load(f)
        return loaded
    except Exception as e:
        print(f"Unexpected error: {e}")
    return None

def ask_claude(client, prompt, system=None, max_tokens=500):
    try:
        body = {
            "model": "claude-haiku-5-5",
            "max_tokens": max_tokens,
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }

        if system is not None:
            body["system"] = system

        response = client.with_options(timeout=30.0).messages.create(**body)

        for item in response.content:
            if item.type == "text":
                return item.text, response.usage.input_tokens, response.usage.output_tokens, response.stop_reason
        return None, response.usage.input_tokens, response.usage.output_tokens, response.stop_reason
    except anthropic.APIConnectionError as e:
        print(f"Connection error: {e}")
    except anthropic.APIError as e:
        print(f"Unexpected error: {e}")
    return None, None, None, None

def parse_reply(text):
    try:
        if text is None:
            print(f"No valid JSON response received.")
            return None

        parsed_reply = json.loads(text)
        if not isinstance(parsed_reply, dict):
            print(f"Expected a dictionary, got {type(parsed_reply).__name__}")
            return None

        expected_items ={'name': str, 'comment': str}

        for key, kind in expected_items.items():
            if key not in parsed_reply:
                print(f"Missing key {key}")
                return None
            elif not isinstance(parsed_reply[key], expected_items[key]):
                print(f"{key}: expected type {expected_items[key]}, got {type(parsed_reply[key]).__name__}")
                return None

        clean_dict = {key: parsed_reply[key] for key in expected_items}
        return clean_dict
    except json.JSONDecodeError as e:
        print(f"Error with JSON: {e}")
        return None

def get_status(grade):
    if grade >= 90:
        return "Honor roll"
    elif grade < 80:
        return "Needs improvement"
    else:
        return "Good job"

def follow_up(grade):
    if grade >= 50:
        return False
    return True

def main():
    
    client = anthropic.Anthropic()

    folder = Path(__file__).parent
    input_file = folder/ 'students.json'
    output_file = folder/ 'results_day5.json'
    failures = folder / 'failures.json'
    system = '''You are a warm, encouraging teacher assistant writing a short progress note.
    Output format:
    - Return ONLY a valid JSON object with two string keys: "name" and "comment". No extra text, no markdown, no code fences.
    - "name" must match the full name given.
    - "comment" must be one natural, complete sentence.

    Content & tone rules:
    - Base the comment only on the student's grade and status—do not invent details about specific topics, assignments, effort, or behavior.
    - Refer to the student by their first name in the third person (never use "you" or "your").
    - Do not assume gender (avoid "he", "she", "him", "her", "his", "hers"—use the student's first name instead).
    - Express the meaning of the status naturally in your own words rather than quoting the status label verbatim (especially for low grades—keep it warm, constructive, and forward-looking without using words like "needs", "improvement", "significant", "poor", or "failing").
    - Never mention teachers, classmates, parents, review, practice, or support.

    Example style:
    - Input: name: Jordan Lee. Grade: 42 out of 100. Status: Needs improvement
    - Good: {"name": "Jordan Lee", "comment": "Jordan earned a 42 out of 100, and there is plenty of room to build momentum moving forward."}
    - Another good: {"name": "Jordan Lee", "comment": "ordan scored 42 out of 100, leaving lots of space to grow from here."}
    - Avoid: {"name": "Jordan Lee", "comment": "Jordan received a grade of 42 out of 100, and the current status is Needs improvement."}
    '''

    input_data = load_students(input_file)
    failed = 0
    attempt_1 = 0
    attempt_2 = 0
    api_calls = 0
    results = []
    failed_text = ""
    failed_results = []
    count_output_tokens = 0
    count_input_tokens = 0
    banned_pattern = re.compile(
    r"\b(you|your|he|she|him|her|his|hers|teacher|teachers|classmate|classmates|review|practice|support)\b",
    re.IGNORECASE,
)

    if input_data is not None:
        for student in input_data:
            student_status = get_status(student['grade'])
            prompt = f"name: {student['name']}. Grade: {student['grade']} out of 100. Status: {student_status}"
            success = False
            for attempt in range(2):
                if success is False: 
                    reply, usage_input, usage_output, stop_reason = ask_claude(client, prompt, system, max_tokens=500)
                    api_calls += 1
                    if usage_output is not None:
                        count_output_tokens += usage_output

                    if usage_input is not None:
                        count_input_tokens += usage_input

                    if stop_reason == "max_tokens":
                        failed_text = f"Cut off for student {student['name']}."
                        break

                    if reply is None:
                        if usage_input is None:
                            failed_text = f"No comment generated for student {student['name']}. Call failed."
                            break
                        else: 
                            failed_text = f"No comment generated for student {student['name']}. Trying again."
                            if attempt == 1:
                                failed_text = f"No comment generated for student {student['name']} after two attempts."
                            continue
                    
                    parsed_reply = parse_reply(reply)

                    if parsed_reply is None:
                        failed_text = f"Failed to parse the reply for student {student['name']}"
                        continue            

                    if '*' in parsed_reply['comment']:
                        failed_text = f"'*' found in comment for student {student['name']}"
                        continue
                    
                    if '\n' in parsed_reply['comment']:
                        failed_text = f"A new line found in comment for student {student['name']}"
                        continue

                    expected_name = student['name'].split()[0]
                    if expected_name not in parsed_reply['comment']:
                        failed_text = f"Student's name is missing from student's report comment for {student['name']}"
                        continue

                    found_banned_word = False
                    match = banned_pattern.search(parsed_reply['comment'])
                    if match:
                        failed_text = f"Banned word '{match.group(0)}' in comment for {student['name']}"
                        continue

                    if found_banned_word is True:
                            continue

                    if student['name'] == parsed_reply['name']:
                        record = {
                            "name": parsed_reply['name'],
                            "grade": student['grade'],
                            "status": student_status,
                            "comment": parsed_reply['comment'],
                            "follow_up": follow_up(student['grade'])
                        }
                
                        results.append(record)

                        if attempt == 0:
                            attempt_1 += 1
                        else:
                            attempt_2 +=1
                        success = True
                        break
                    else:
                        failed_text = f"Expected student {student['name']}, got {parsed_reply['name']}"
                        continue
            if success is False:
                failed_results.append(failed_text)
                failed += 1
        print("------------------")
        print(f"Total attempts: {attempt_1 + attempt_2 + failed}")
        print(f"Total number of students: {len(input_data)}")
        print("------------------")
    else:
        print("Error loading student file.")
        return

    print(f"Parsed on the first try: {attempt_1}")
    print(f"Parsed after a retry: {attempt_2}")
    print(f"Failed to parse: {failed}")
    print(f"API calls attempted: {api_calls}")

    print(f"Input tokens used: {count_input_tokens}")
    print(f"Output tokens used: {count_output_tokens}")


    with open(output_file, 'w',encoding='utf-8') as f:
        json.dump(results, f, indent=2)

    with open(failures, 'w', encoding='utf-8') as f:
        json.dump(failed_results,f,indent=2)

    print(f"results_day5.json can be found here: {output_file}")
    print(f"failures.json can be found here: {failures}")

if __name__ == "__main__":
    main()