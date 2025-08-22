import json
import time
import requests
import os
from datetime import datetime

# Import the prompt from cleanupPrompt.py
from cleanupScript2 import prompt

def hit_api(batchPrompt, batchNumber):
    """Sends batch of questions to API and saves the response."""
    url = "http://services.test2.ff-services-test2.cluster.infoedge.com/prompt-execute-services/astra/llm/wrapper/chat/completions"
    headers = {
        "appId": "123",
        "systemId": "123",
        "secretKey": "9a8bbf8733d83b657fe5247011bbea63b9762d65a3c16491b22e324ca64d70666c468dabe19e672a05f7916faadd5fce#DOSELECT_QUESTION_TAGGING_4o",
        "Content-Type": "application/json",
        "Cookie": "673019343491-1739785025-1739785025-1739785025"
    }

    data = {
        "model": "gpt-4o",
        "messages": [{"role": "user", "content": batchPrompt}]
    }

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    request_folder = "logs/cleanup/requests/"
    os.makedirs(request_folder, exist_ok=True)

    # Define filenames for logging
    request_filename = f"{request_folder}request_batch{batchNumber}_{timestamp}.txt"

    try:

        with open(request_filename, "w") as req_file:
            req_file.write("Request Details:\n")
            req_file.write(str(batchPrompt) + "\n")
            req_file.flush()

        print("Request saved successfully!")  # Debug print

        response = requests.post(url, headers=headers, json=data)

        if response.status_code == 200:
            print(f"Response code: {response.status_code}")
            response_data = extract_content(response.json())
            save_response(response_data)
        else:
            print("Error in hitting API:", response.status_code)
            print("Response:", response.text)
    except Exception as e:
        print("An error occurred:", e)

def extract_content(response_data):
    """Extracts and parses the JSON content from API response."""

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    response_folder = "logs/cleanup/responses/"
    os.makedirs(response_folder, exist_ok=True)
    response_filename = f"{response_folder}response_batch_{timestamp}.txt"

    with open(response_filename, "w") as resp_file:
        resp_file.write("Full API Response:\n")
        json.dump(response_data, resp_file, indent=4)
        resp_file.flush()
    content = response_data.get("choices", [{}])[0].get("message", {}).get("content", "")


    if content:
        if content.startswith("```json"):
            content = content[7:-3].strip()
            print(content, "this is my content")
        return json.loads(content)

    return {}

def save_response(response_data):
    """Appends new batch data (input + cleanup_question) to cleanupOutput.json"""
    response_filename = "cleanupOutput.json"

    print("Received response data:", response_data)

    try:
        with open(response_filename, "r") as resp_file:
            existing_data = json.load(resp_file)
    except (FileNotFoundError, json.JSONDecodeError):
        existing_data = {"results": []}

    # Ensure response_data has expected keys
    batch_entry = {}
    if "input" in response_data:
        batch_entry["input"] = response_data["input"]
    if "cleanup_question" in response_data:
        batch_entry["cleanup_question"] = response_data["cleanup_question"]
    if "score" in response_data:
        batch_entry["score"] = response_data["score"]
    if "verdict" in response_data:
        batch_entry["verdict"] = response_data["verdict"]

    if batch_entry:
        existing_data["results"].append(batch_entry)

    # Write updated data back to file
    with open(response_filename, "w") as resp_file:
        json.dump(existing_data, resp_file, indent=4)

    print(f"Updated tagged questions saved to {response_filename}")

def process_questions(file_path):
    """Reads input file, processes in batches, and sends to API."""
    with open(file_path, "r") as file:
        data = json.load(file)

    questions = data.get("List of Software-Tech Questions", [])
    batch_size = 1

    start_time = time.time()

    for i in range(0, 30, batch_size):
        batch = questions[i:i+batch_size]
        print(f"Batch indices: {i} to {min(i + batch_size - 1, len(questions) - 1)}")
        batchNumber = i // batch_size + 1
        print(f"Processing batch {batchNumber}:")

        batchPrompt = f"{prompt}\n\n{json.dumps(batch, indent=4)}"
        batch_start_time = time.time()

        hit_api(batchPrompt, batchNumber)

        batch_end_time = time.time()
        print(f"Batch {batchNumber} processed in {batch_end_time - batch_start_time:.2f} seconds")

    end_time = time.time()
    print(f"Total time taken: {end_time - start_time:.2f} seconds")

if __name__ == "__main__":
    process_questions("/home/shreyanshdewangan/Desktop/ContentOptimization/app/questions.json")