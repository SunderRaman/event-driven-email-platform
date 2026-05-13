import csv
from datetime import datetime,timezone
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent  # app/
events_log_file_path = BASE_DIR.parent/ "logs" / "events_log.csv"
send_log_file_path = BASE_DIR.parent/ "logs" / "send_log.csv"
print(f"events_log_file_path: {events_log_file_path}")
print(f"send_log_file_path: {send_log_file_path}")

# send_log_file_path = os.path.join(BASE_DIR, "..", "logs", "send_log.csv")

def process_sns_event(message):
    event_type = message.get("eventType")

    print(f"📩 Event Type: {event_type}")

    if event_type == "Bounce":
        handle_bounce(message)

    elif event_type == "Complaint":
        handle_complaint(message)

    elif event_type == "Delivery":
        handle_delivery(message)

    else:
        print("ℹ️ Ignored event:", event_type)


def handle_bounce(message):
    bounce = message["bounce"]
    bounce_type = bounce["bounceType"]
    message_id = message.get("mail", {}).get("messageId", "")
    batch_id = get_batch_id(message_id)

    for r in bounce["bouncedRecipients"]:
        email = r["emailAddress"]

        if bounce_type == "Permanent":
            print(f"❌ Remove email: {email}")
            log_event(email, "Bounce", message_id,batch_id,"Permanent")
        else:
            print(f"⚠️ Temporary issue: {email}")
            log_event(email, "Bounce", message_id,batch_id, "Transient")


def handle_complaint(message):
    message_id = message.get("mail", {}).get("messageId", "")
    batch_id = get_batch_id(message_id)
    print("⚠️ Complaint received")

    # If email available:
    if "complaint" in message:
        for r in message["complaint"].get("complainedRecipients", []):
            email = r.get("emailAddress", "")
            log_event(email, "Complaint", message_id,batch_id, "Complaint")


def handle_delivery(message):
    recipients = message["delivery"]["recipients"]
    message_id = message.get("mail", {}).get("messageId", "")
    batch_id = get_batch_id(message_id)

    for email in recipients:
        # print(f"✅ Delivered to: {email}")
        log_event(email, "Delivery", message_id, batch_id,"Delivered")



def log_event(email, event_type, message_id,batch_id,details=""):
    with open(events_log_file_path, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            email,
            event_type,
            datetime.now(timezone.utc).isoformat(),
            message_id,
            details,
            batch_id
        ])

def get_batch_id(message_id):
    try:
        with open(send_log_file_path, "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get("message_id") == message_id:
                    return row.get("batch_id")
    except Exception as e:
        print("Lookup error:", e)

    return "UNKNOWN"