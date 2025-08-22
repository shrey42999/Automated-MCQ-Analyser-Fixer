from datetime import datetime
import json
import os


def extract_content(response_data: dict) -> dict:
    """Extracts and parses the JSON content from API response."""
    print("🔍 extract_content called")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    response_folder = "logs/cleanup/responses/"
    os.makedirs(response_folder, exist_ok=True)
    response_filename = f"{response_folder}response_batch_{timestamp}.txt"
    print(f"📝 Saving response to: {response_filename}")

    with open(response_filename, "w") as resp_file:
        resp_file.write("Full API Response:\n")
        json.dump(response_data, resp_file, indent=4)
        resp_file.flush()
    print(f"✅ Response file saved: {response_filename}")

    content = response_data.get("choices", [{}])[0].get("message", {}).get("content", "")
    if content:
        print(f"📄 Found content: {len(content)} chars")
        if content.startswith("```json"):
            content = content[7:-3].strip()
        try:
            parsed = json.loads(content)
            print("✅ JSON parsed successfully")
            return parsed
        except Exception as e:
            print(f"❌ JSON parse error: {e}")
            return {}
    else:
        print("⚠️ No content found")
    return {}


def save_response(response_data: dict):
    """Save the processed response in logs."""
    print("💾 save_response called")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    response_folder = "logs/cleanup/final/"
    os.makedirs(response_folder, exist_ok=True)
    response_filename = f"{response_folder}final_{timestamp}.json"
    print(f"📝 Saving final to: {response_filename}")
    with open(response_filename, "w") as f:
        json.dump(response_data, f, indent=4)
    print(f"✅ Final file saved: {response_filename}")