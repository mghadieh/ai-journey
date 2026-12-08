import requests
import os

api_key = os.environ.get("ANTHROPIC_API_KEY")

headers = {
    "x-api-key": api_key,
    "anthropic-version": "2023-06-01",
    "content-type": "application/json"
}

def ask_claude(messages, system=None, max_tokens=100):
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


system = "You are a friendly study helper. Keep answers to two sentences."

messages = []

while True:
    text = input("You: ")
    if text == "quit":
        break
    elif text == "":
        continue

    messages.append({"role": "user", "content": text})
    reply, usage, stop_reason = ask_claude(messages, system=system, max_tokens=300)

    if usage is not None:
        print(f"Input tokens used: {usage['input_tokens']}")

    if stop_reason == "max_tokens":
        print("Max tokens reached.")
        print(f"useage dict: {usage}")

    if reply is not None:
        print(reply)
        messages.append({"role": "assistant", "content": reply})
    else:
        messages.pop()