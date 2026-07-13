from flask import Flask, request, jsonify
import random
import json
import requests
import os
from pathlib import Path

app = Flask(__name__)

def load_env_file(env_path):
    if not env_path.exists():
        return

    for line in env_path.read_text(encoding="utf-8").splitlines():
        stripped_line = line.strip()
        if not stripped_line or stripped_line.startswith("#") or "=" not in stripped_line:
            continue

        key, value = stripped_line.split("=", 1)
        os.environ[key.strip()] = value.strip().strip('"').strip("'")


# Load the workspace .env file when the backend is started from backend/
load_env_file(Path(__file__).resolve().parents[1] / ".env")

# Mistral API key and endpoint
API_KEY = os.getenv("MISTRAL_API_KEY") 
API_URL = "https://api.mistral.ai/v1/chat/completions"

# Function using Mistral API, named as get_mistral_feedback
def get_mistral_feedback(prompt):
    if not API_KEY:
        return None, 500, "Mistral API key is missing. Set MISTRAL_API_KEY in your .env file."

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "mistral-small-latest",
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }
    try:
        response = requests.post(API_URL, headers=headers, json=data, timeout=30)
        if response.status_code == 401:
            print(f"Mistral authentication failed: {response.text}")
            return None, 401, "Mistral rejected the API key. Check MISTRAL_API_KEY in your .env file."
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"], 200, None
    except requests.RequestException as error:
        print(f"Error contacting Mistral: {error}")
        return None, 502, "Failed to get feedback from Mistral."
    except (KeyError, IndexError, ValueError) as error:
        print(f"Unexpected Mistral response format: {error}")
        return None, 502, "Failed to get feedback from Mistral."

# Load questions from JSON file
with open("questions.json", "r", encoding="utf-8") as f:
    questions = json.load(f)

# Endpoint to get 10 random questions
@app.route("/get_questions", methods=["GET"])
def get_questions():
    random_questions = random.sample(questions, 10)
    return jsonify(random_questions)

# Endpoint to submit all responses and get feedback
@app.route("/submit_all_responses", methods=["POST"])
def submit_all_responses():
    user_responses = request.json
    prompt = "i chose above options , what do i prefer , what to improve on, how many points out of 100 in morality, and in greater good , moderatly good/good /bad  person i am, answer all these with  the thing: your answer in samll words total response a proper format?\n"
    for response in user_responses:
        question = response["question"]
        selected_option = response["selected_option"]
        prompt += f"Question: {question['question']}\n"
        prompt += f"Chosen Option: {question[f'description{selected_option}']}\n\n"
    print("API Key loaded:", API_KEY is not None)
    print("Starts with:", API_KEY[:10] if API_KEY else "None")
    feedback, status_code, error_message = get_mistral_feedback(prompt)
    if status_code != 200:
        return jsonify({"error": error_message}), status_code
    return jsonify({"feedback": feedback})

if __name__ == "__main__":
    app.run(debug=True)
