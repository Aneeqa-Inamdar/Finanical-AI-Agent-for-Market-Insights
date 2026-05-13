import requests

API_KEYS = [
    "AIzaSyCdxJ7NxOC0bxVrgwHJF2Mz0gyoNovCPVk",
    "AIzaSyDTbPul-eij1Pk_DaWNUNEik_G29s00K2o",
    "AIzaSyCvtrDqVT0tZ2xrEajYCxcEhM9s3QtNY1M",
    "AIzaSyCo3nzB1OXj7TeMFyN4G3V1lJ59RGjR9YI"
]

models = ["gemini-1.5-pro", "gemini-1.5-pro-latest", "gemini-2.0-pro-exp-02-05"]

for idx, key in enumerate(API_KEYS):
    for model in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
        headers = {"Content-Type": "application/json"}
        data = {"contents": [{"parts":[{"text": "Say hello!"}]}]}
        try:
            req = requests.post(url, headers=headers, json=data)
            print(f"Key {idx} | Model {model} | Status: {req.status_code}")
        except Exception as e:
            print(f"Failed: {e}")
