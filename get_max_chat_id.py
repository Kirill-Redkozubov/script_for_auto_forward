import os

import httpx
from dotenv import load_dotenv

load_dotenv()

MAX_TOKEN = os.environ["MAX_TOKEN"]
URL = "https://platform-api2.max.ru/updates"

headers = {"Authorization": MAX_TOKEN}

# verify=False — у MAX сертификат Минцифры, macOS его часто не знает
with httpx.Client(timeout=60, verify=False) as client:
    response = client.get(URL, headers=headers, params={"limit": 100, "timeout": 5})
    print("status:", response.status_code)
    data = response.json()
    print(data)

    for update in data.get("updates", []):
        update_type = update.get("update_type")
        chat_id = None
        if "chat_id" in update:
            chat_id = update["chat_id"]
        elif "chat" in update and isinstance(update["chat"], dict):
            chat_id = update["chat"].get("chat_id")
        elif "message" in update and isinstance(update["message"], dict):
            recipient = update["message"].get("recipient", {})
            chat_id = recipient.get("chat_id")
        print(f"type={update_type}, chat_id={chat_id}")
