import anthropic

student = {
    "name": "Jack Brown",
    "grade": 13
  }

def get_student_grade(name):
    if name == student["name"]:
        return student["grade"]
    else:
        return "Student was not found."

def ask_claude(client, question, tools, system=None, max_tokens=500):
    try:
        body = {
            "model": "claude-haiku-5-5",
            "max_tokens": max_tokens,
            "tools" :tools,
            "messages" :[{"role": "user", "content": question}]
        }

        if system is not None:
            body["system"] = system

        response = client.messages.create(**body)
        return response
    except anthropic.APIConnectionError as e:
        print(f"Connection error: {e}")
    except anthropic.APIError as e:
        print(f"Unexpected error: {e}")
    return None


client = anthropic.Anthropic()
system = "Answer the question with one complete sentence and include the student's full name."
question = "What grade did Jack Brown get?"
tool = [{
    "name": "get_student_grade",
    "description": "Return the student's grade (0 to 100).",
    "input_schema": {
        "type": "object",
        "properties": {
            "name":{
                "type":"string",
                "description": "The full name of the student. The grade of the student with that name should be returned."
            }
        },
        "required": ["name"]
    }
}]

reply = ask_claude(client, question, tool, system, max_tokens=500)

if reply is None:
    print("No reply was received.")
else:
    print(f"Stop reason: {reply.stop_reason}")
    for item in reply.content:
        if item.type != "tool_use":
            print(f"Block's type is {item.type}.\n")
            print(item.text)
        else:
            print(f"Tool Block ID: {item.id}")
            print(f"Tool Block name: {item.name}")
            print(f"Tool Block input: {item.input}")

question = "What is a dictionary in Python?"
reply = ask_claude(client, question, tool, system, max_tokens=500)
if reply is None:
    print("No reply was received.")
else:
    for item in reply.content:
            if item.type == "text":
                print(f"Reply: {item.text}")
                print(f"Stop reason: {reply.stop_reason}")