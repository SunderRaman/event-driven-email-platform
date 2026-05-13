
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

def load_template(type):
    if type=="HTML":
        with open(f"templates/{TEMPLATE_FILE_NAME}.html", "r", encoding="utf-8") as f:
            return f.read()
    elif type=="TEXT":
        with open(f"templates/{TEMPLATE_FILE_NAME}.txt", "r", encoding="utf-8") as f:
            return f.read()

AWS_REGION = os.getenv("AWS_REGION")   
BATCH_ID = f"{datetime.now().strftime('%Y%m%d_%H%M')}"
RECIPIENT_FILE =  "recipients_test.csv"  # "recipients_11052026_19_00.csv"   
LOG_FILE ="send_log"
TEMPLATE_FILE_NAME = "r6_template_reminder"
SUBJECT = os.getenv("SUBJECT")  #"Invitation for a short study"
SENDER = os.getenv("SENDER") 
# RECIPIENT = "sunderramanv@yahoo.com"  # must be verified in sandbox
BODY_TEXT = load_template("TEXT")
BODY_HTML = load_template("HTML")
SLEEP_BETWEEN_EMAILS = float(os.getenv("SLEEP_BETWEEN_EMAILS", 0.15))
SNS_TOPIC_ARN = os.getenv("SNS_TOPIC_ARN") # arn:aws:sns:<region>:<account-id>:<topic-name>