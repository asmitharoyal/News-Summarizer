import requests
import json
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GROQ_API_KEY", "")
model = "llama-3.3-70b-versatile"

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
}

payload = {
    "model": model,
    "messages": [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Hello"}
    ],
    "temperature": 0.1,
    "max_tokens": 180,
    "top_p": 0.85,
    "stream": False
}

try:
    response = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=payload, timeout=10)
except Exception as e:
    print(f"Exception: {e}")
    response = None

if response is not None:
    print(f"Status: {response.status_code}")
    try:
        print(response.json())
    except:
        print(response.text)
