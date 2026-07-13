import os
import requests

# Mistral API key
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY", "rfO4dG75biBrQcHxrEou46aT7wPtdiwJ")

# Correct Mistral endpoint
MISTRAL_API_URL = "https://api.mistral.ai/v1/chat/completions"

def get_mistral_feedback(prompt):
    headers = {
        "Authorization": f"Bearer {MISTRAL_API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "mistral-small",   # you can change to mistral-medium / mistral-large
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }

    response = requests.post(MISTRAL_API_URL, headers=headers, json=data)

    if response.status_code == 200:
        return response.json()["choices"][0]["message"]["content"]
    else:
        print(f"Error: Status Code {response.status_code}")
        print(f"Response: {response.text}")
        return "Failed to get response from Mistral."