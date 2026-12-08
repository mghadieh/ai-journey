import requests

try:
    # response = requests.get("https://api.github.com/this-site-does-not-exist", timeout=5)
    response = requests.get("https://this-site-does-not-exist-12345.com")
    # response.raise_for_status()
    print(response.status_code)
except requests.exceptions.RequestException as e:
    print("Request failed.")
    print(e)