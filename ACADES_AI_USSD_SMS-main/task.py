import os
import requests
from celery import Celery
from dotenv import load_dotenv
from services.notifications import send_sms

load_dotenv()

broker_url = os.getenv("CELERY_BROKER_URL", os.getenv("REDIS_URL", "redis://localhost:6379/0"))
app = Celery("acades_sms_ai", broker=broker_url, backend=broker_url)
app.conf.update(task_track_started=True)


@app.task(bind=True, autoretry_for=(Exception,), retry_backoff=True, max_retries=3)
def process_sms_ai(self, payload):
    sender = payload.get("from") or payload.get("phoneNumber") or ""
    text = payload.get("text") or ""
    if not sender or not text:
        return {"status": "ignored", "reason": "missing sender or text"}

    prompt = f"You are Acades AI assistant. Reply briefly to this SMS: {text}"
    try:
        ai_response = requests.post(
            os.getenv("AI_BACKEND_URL", "http://127.0.0.1:8001/api/v1/chat"),
            json={"message": prompt, "history": []},
            timeout=25,
        )
        ai_response.raise_for_status()
        data = ai_response.json()
        reply = data.get("response") or data.get("message") or "Thank you for your message."
    except Exception as exc:
        print(f"AI request failed: {exc}")
        reply = "Thank you for your message."

    send_sms(sender, str(reply)[:320])
    return {"status": "sent", "to": sender}
