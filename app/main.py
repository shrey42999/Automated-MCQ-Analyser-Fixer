import os
import json
import requests
from datetime import datetime
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any
from app.cleanupScript import prompt
from app.correctionScript import prompt2
from app.models import Question, ValidationRequest
from app.utils import extract_content, save_response # Adjusted the import path to match the project structure
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Content Cleanup Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # allow all origins
    allow_credentials=True,
    allow_methods=["*"],   # allow all methods (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],   # allow all headers
)
# -------- helper functions --------



def hit_api(batchPrompt: str, batchNumber: int) -> dict:
    """Sends batch of questions to API and saves the response."""
    print(f"🚀 hit_api called - batch {batchNumber}")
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
    request_filename = f"{request_folder}request_batch{batchNumber}_{timestamp}.txt"
    print(f"📝 Saving request to: {request_filename}")

    try:
        with open(request_filename, "w") as req_file:
            req_file.write("Request Details:\n")
            req_file.write(str(batchPrompt) + "\n")
            req_file.flush()
        print(f"✅ Request file saved: {request_filename}")

        print("🌐 Making API call...")
        response = requests.post(url, headers=headers, json=data)
        print(f"📡 API status: {response.status_code}")

        if response.status_code == 200:
            print("✅ API call successful")
            response_data = extract_content(response.json())
            print(f"📊 Extracted content: {response_data}")
            save_response(response_data)
            print("🎉 All processing complete")
            return response_data
        else:
            print(f"❌ API failed: {response.status_code} - {response.text}")
            raise HTTPException(status_code=response.status_code, detail=response.text)
    except Exception as e:
        print(f"💥 Exception: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# -------- endpoint --------
@app.post("/contentCleanup")
def content_cleanup(questions: List[Question]):
    """
    Accepts questions, injects into cleanup prompt,
    and sends request to external API.
    """
    print(f"📨 Endpoint called with {len(questions)} questions")
    # Convert incoming questions into JSON string
    questions_json = [q.dict() for q in questions]

    # Build final prompt
    final_prompt = f"""{prompt}
{json.dumps(questions_json, indent=2)}
"""
    print("📝 Prompt built, calling API...")

    # Send to API
    result = hit_api(final_prompt, batchNumber=1)
    print("✅ Endpoint completed")

    return {"cleanup_result": result}

# -------------- API -------------- #
@app.post("/validateQuestion")
def validate_question(payload: ValidationRequest):
    """
    Sends input + validation feedback to external LLM API
    and returns corrected question.
    """
    print("🔍 Validation endpoint called")
    # Convert input to JSON
    input_json = [q.dict() for q in payload.input]
    validation_json = [v.dict() for v in payload.validation]

    # Build final prompt


    final_prompt = f"""{prompt2}
Input:
{json.dumps(input_json, indent=2)}

Validation:
{json.dumps(validation_json, indent=2)}
"""

    # For now return mock data since duplicate hit_api removed
    result = hit_api(final_prompt, batchNumber=1)
    print("✅ Validation completed")

    return {"revised_question": result}