import os

import requests
from dotenv import load_dotenv

load_dotenv()

url = os.environ["WHATSAPP_URL"]

payload = {
    "chatId": os.environ["WHATSAPP_CHAT_ID"],
    "message": "привет из скрипта",
}
print(requests.post(url, json=payload).json())
