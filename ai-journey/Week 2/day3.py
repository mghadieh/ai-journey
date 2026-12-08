import os
import requests

api_key = os.environ.get("ANTHROPIC_API_KEY")
# api_key = "wrong"

headers = { 
    "x-api-key": api_key,
    "anthropic-version": "2023-06-01",
    "content-type": "application/json",
}

body = {
    "model": "claude-haiku-5-5",
    "max_tokens": 20,
    "messages": [
    {"role": "user", "content": "Explain what a Python dictionary is in two sentences."}
    ],
}


try:
    response = requests.post(
        "https://api.anthropic.com/v1/messages",
        headers=headers,
        json=body,
        timeout=30,
    )
    response.raise_for_status()
    data = response.json()
    print (data)
    # print(data["content"][0]["text"])
except requests.exceptions.RequestException as e:
    print("Request failed:", e)
    if e.response is not None:
        print(e.response.text)




    # {
    #     'model': 'claude-haiku-5-5',
    #     'id': 'msg_011CgX2TK2GAFw5if5kYdrJv',
    #     'type': 'message', 
    #     'role': 'assistant', 
    #     'content': [{'type': 'text', 'text': 'A Python dictionary is a built-in, mutable data structure that stores key-value pairs, where each unique keymaps to a corresponding value. It allows fast lookup, insertion, and deletion of data by using keys instead of numerical indices.'}], 
    #     'container': None, 
    #     'stop_reason': 'end_turn', 
    #     'stop_sequence': None, 
    #     'stop_details': None, 
    #     'usage': {
    #         'input_tokens': 26,
    #         'cache_creation_input_tokens': 0, 'cache_read_input_tokens': 0, 
    #         'cache_creation': {
    #             'ephemeral_5m_input_tokens': 0, 'ephemeral_1h_input_tokens': 0
    #         },
    #         'output_tokens': 78,
    #         'output_tokens_details':{
    #             'thinking_tokens': 0
    #         },
    #         'service_tier': 'standard',
    #         'inference_geo': 'global', 
    #         'speed': 'standard'
    #     }, 
    #   'diagnostics': None
    # }