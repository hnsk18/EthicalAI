from flask import Flask, request, jsonify
import random
import json
import requests

app = Flask(__name__)

# Mistral API key and endpoint
API_KEY = "rfO4dG75biBrQcHxrEou46aT7wPtdiwJ"
API_URL = "https://api.mistral.ai/v1/chat/completions"

# Function using Mistral API, named as get_mistral_feedback
def get_mistral_feedback(prompt):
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
    response = requests.post(API_URL, headers=headers, json=data)
    if response.status_code == 200:
        return response.json()["choices"][0]["message"]["content"]
    else:
        print(f"Error: Status Code {response.status_code}")
        print(f"Response: {response.text}")
        return "Failed to get feedback from Mistral."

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
    feedback = get_mistral_feedback(prompt)
    return jsonify({"feedback": feedback})

if __name__ == "__main__":
    app.run(debug=True)
