from fastapi import FastAPI, Request
import json
import requests
from app.handler import process_sns_event

app = FastAPI()

@app.post("/sns")
async def sns_listener(request: Request):
    body = await request.json()

    # print("🔔 Incoming SNS message:", body)

    # 1. Subscription confirmation
    if body.get("Type") == "SubscriptionConfirmation":
        subscribe_url = body["SubscribeURL"]
        print("📌 Confirming subscription:", subscribe_url)

        # Auto-confirm
        requests.get(subscribe_url)
        return {"status": "subscription confirmed"}

    # 2. Notification
    if body.get("Type") == "Notification":
        message = json.loads(body["Message"])
        process_sns_event(message)
        return {"status": "processed"}

    return {"status": "ignored"}