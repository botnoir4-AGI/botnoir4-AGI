import requests

url = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
headers = {
    "Authorization": "Bearer sk-a38678fa6b744b83a3be4322b4ef3964",
    "Content-Type": "application/json"
}
payload = {
    "model": "qwen-turbo",
    "messages": [{"role": "user", "content": "Ping"}]
}

try:
    # verify=False digunakan untuk melewati hambatan handshake lokal
    response = requests.post(url, headers=headers, json=payload, verify=False)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
except Exception as e:
    print(f"Error: {e}")