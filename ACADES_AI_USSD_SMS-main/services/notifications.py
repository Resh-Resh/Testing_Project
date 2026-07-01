import os
import requests

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - optional dependency
    def load_dotenv():
        return False

load_dotenv()


async def send_sms(phone_number: str, message: str):
    if not phone_number or not message:
        print("SMS not sent: missing phone number or message")
        return None

    username = os.getenv("AFRICASTALKING_USERNAME", "sandbox")
    api_key = os.getenv("AFRICASTALKING_API_KEY")

    if not api_key:
        print("SMS not sent: Africa's Talking API key is not configured")
        return None

    try:
        print(f"Sending SMS to {phone_number}: {message}")
        url = "https://api.sandbox.africastalking.com/version1/messaging"
        headers = {
            "ApiKey": api_key,
            "Accept": "application/json",
            "Content-Type": "application/x-www-form-urlencoded",
        }
        data = {
            "username": username,
            "to": phone_number,
            "message": message,
        }

        response = await requests.post(url, headers=headers, data=data, timeout=30, verify=False)
        print(f"Africa's Talking response status: {response.status_code}")
        print(f"Africa's Talking response body: {response.text}")
        return response
    except Exception as exc:  # pragma: no cover - runtime dependency
        print(f"SMS send failed: {exc}")
        return None
