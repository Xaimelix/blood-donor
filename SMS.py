import time
import requests
from dotenv import load_dotenv
import os
import json

load_dotenv("config.env")


def send_sms(phone_number: str, message: str, planned_at: int):
    key = os.getenv("SMS_API_KEY")
    url = f"https://admin.p1sms.ru/apiSms/create"
    data = json.dumps({
        "apiKey": key,
        "sms": [
            {
                "channel": "char",
                "sender": "VIRTA",
                "text": message,
                "phone": phone_number,
                "plannedAt": planned_at
            }
        ]
    })
    response = requests.post(url, data=data, headers={"Content-Type": "application/json"})
    return response.json()
