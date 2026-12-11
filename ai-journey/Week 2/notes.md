# Mistakes from week 2 (opening and writing to a file, sending API calls to Claude)

## The 401: key wasn’t set in this terminal
- **Problem**: The script failed with a 401 error.
- **Cause**: An environment variable only lasts for the terminal window where it was set. I opened a new terminal and assumed it was the same one as the day before.
- **Fix next time**: Run `$env:ANTHROPIC_API_KEY.Length` first. If it prints 0, set the key again.
## Tthe 400: A typo in the model name
- **Problem**: The API returned a 400 error.
- **Cause**: I typed claude-haiky-5-5 instead of claude-haiku-5-5.
- **Fix next time**: Print e.response.text to read the API’s explanation, and check the model name first..
## `usage` is a dictionary, not a list
- **Problem**: data['usage'][0] failed.
- **Cause**: usage is a dictionary, so I read it by key, not by position.
- **Fix next time**: Use usage['input_tokens'] and usage['output_tokens'].
## is versus ==
- **Problem**: The cut-off warning never appeared.
- **Cause**: I wrote 'stop_reason' is 'max_tokens', which compares two fixed pieces of text and never looks at the response. is also checks whether two names point to the same object, not whether their values are equal.
- **Fix next time**: Look the value up from the response and compare with ==: data['stop_reason'] == 'max_tokens'.
## Different numbers of return values
- **Problem**: The script crashed when a call failed.
- **Cause**: Success returned three values, and failure returned two, so unpacking failed.
- **Fix next time**: Every return in a function should give the same number of values.
## Writing the report file text file
- **Problem**: The report had only the last student, and join produced one letter per line.
- **Cause**: open(..., 'w') inside the loop erased the file each time, and "\n".join(...) was given one string instead of a list.
- **Fix next time**: Collect lines in a list, then write once after the loop:
```python
lines = []
for student in students:
    lines.append(text)

with open(output_file, 'w', encoding='utf-8') as f:
    f.write("\n".join(lines))
```
## Writing the report file json file
```python
import json

output_data = {
    "status": "success",
    "count": 3,
    "items": ["apple", "banana", "cherry"],
}

with open("output.json", "w", encoding="utf-8") as f:
  json.dump(output_data, f, indent=2)
```

## A thinking block before the text
- **Problem**: data["content"][0]["text"] raised a KeyError.
- **Cause**: Some replies start with a thinking block, which has no "text" key. I hit it because I made more calls, which gave me more chances to see unusual replies.
- **Fix next time**: Pick the block by its type, not its position:

```python
for item in data["content"]:
    if item["type"] == "text":
        return item["text"], data['usage'], data['stop_reason']
return "No comment generated.", data['usage'], data['stop_reason']
```
## A return inside the loop’s else
- **Problem**: Valid replies were marked as failures, with no crash.
- **Cause**: An else inside the loop returned the failure result for the first block that wasn’t text, so the loop never reached the real text block.
- **Fix next time**: Return inside the loop only when a text block is found. Put the “nothing found” return after the loop.

# ask_claude Skeleton
```python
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

    line = f"{student['name']}, {student['grade']}, {comment}"
    lines.append(line)

print(lines)
```


# ask_calude Skeleton using Anthropic library

Using the Anthropic library allows the removal of the headers, the URL, the raise_for_status() check and the response.json() lines.

```python
import anthropic

client = anthropic.Anthropic()

def ask_claude(prompt, system=None, max_tokens=500):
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

        response = client.with_options(timeout=30.0).messages.create(**body)

        for item in response.content:
            if item.type == "text":
                return item.text, response.usage.input_tokens, response.usage.output_tokens, response.stop_reason
        return "No comment generated", response.usage.input_tokens, response.usage.output_tokens, response.stop_reason
    except anthropic.APIConnectionError as e:
        print ("Network error", e)
    except anthropic.APIError as e:
        print ("API error", e)
        
    return None,None,None, None
```

# Agents vs Models:
An agent is a program that runs a model in a loop. The model reads the goal and what has happened so far, then either answers or requests a tool. My code runs the requested tool and sends the result back. This repeats until the model has enough to answer. The model chooses the steps, and my code does the work and sets the limits.

In other words, the model, decides, my code runs and the results go back. This repeats until the model can asnwer.

# Tool description
A tool is describe to the model in JSON. It must include the following key words: "name", "description" and "input_schema".
Example:
```JSON
{
    "name": "get_students_below",
    "description": "get a list of studnets names who their grades are less than a set limit ",
    "input_schema": {
        "type": "object",
        "properties": {
            "limit": {
                "type": "integer", 
                "description": "a number between 0 and 100."
            }
        },
        "required": ["limit"]
    }
}
```
# Running tools
The model signals a tool request in two places. The reply's stop_reason is tool_use, which tells my code to run a tool and continue. A block in the reply has type tool_use, which holds the id, name, and input of the request. I check stop_reason first, then go through the blocks.