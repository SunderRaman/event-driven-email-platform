from urllib import response

import boto3
from botocore.exceptions import ClientError
from datetime import datetime, timezone
import csv
import time
import os
import sys
from dotenv import load_dotenv
from app.email_sender import send_email
from app.utils import (
    AWS_REGION,
    BATCH_ID,
    RECIPIENT_FILE,
    LOG_FILE,
    TEMPLATE_FILE_NAME,
    SUBJECT,
    SENDER,
    BODY_TEXT,
    BODY_HTML,
    SLEEP_BETWEEN_EMAILS,
    SNS_TOPIC_ARN
)

# load_dotenv()
# ----------------------------
# CREATE SES CLIENT
# ----------------------------
# client = boto3.client("ses", region_name=AWS_REGION)
ses_session = boto3.Session(profile_name="ses", region_name=AWS_REGION)
sns_session = boto3.Session(profile_name="sns", region_name=AWS_REGION)
sesv2_client = boto3.client(
    "sesv2",
    region_name=AWS_REGION
)

def get_ses_client(session):
    try:
        ses_client = session.client("ses")
        # Test call to verify credentials
        # ses_client.get_send_quota()
        print("✅ SES client created successfully!")
        return ses_client
    except ClientError as e:
        print("❌ Error creating SES client:", e.response["Error"]["Message"])
        return None

# This is for setting up the configurations in SES (using V2)
def get_ses_config_details():
    sesv2_client.update_configuration_set_event_destination(
        ConfigurationSetName="my-first-configuration-set",
        EventDestinationName="ses-marketing-email-monitoring",
        EventDestination={
            "Enabled": True,
            "MatchingEventTypes": [
                "BOUNCE",
                "COMPLAINT",
                "DELIVERY"
            ],
            "SnsDestination": {
                "TopicArn": SNS_TOPIC_ARN
            }
            }
    )

    response = sesv2_client.get_configuration_set(
            ConfigurationSetName="my-first-configuration-set"
        )
    print(f"Configuration Set is :{response}")

           
def get_sns_client(session):
    try:
        sns_client = session.client("sns")
        # Test call to verify credentials
        sns_client.list_topics()
        print("✅ SNS client created successfully!")
        return sns_client
    except ClientError as e:
        print("❌ Error creating SNS client:", e.response["Error"]["Message"])
        return None 

def load_template(type):
    if type=="HTML":
        with open(f"templates/{TEMPLATE_FILE_NAME}.html", "r", encoding="utf-8") as f:
            return f.read()
    elif type=="TEXT":
        with open(f"templates/{TEMPLATE_FILE_NAME}.txt", "r", encoding="utf-8") as f:
            return f.read()

def load_recipients(file_path):
    recipients = []
    
    with open(file_path, newline='', encoding="utf-8-sig") as csvfile:
        reader = csv.DictReader(csvfile)
        reader.fieldnames = [field.lower() for field in reader.fieldnames]
        print(reader.fieldnames)
        for row in reader:
            recipients.append({
                "name": row["name"],
                "email": row["email"]
            })
    
    return recipients

def append_log(log, path=f"logs/{LOG_FILE}.csv"):
    file_exists = False
    try:
        with open(path, "r", encoding="utf-8"):
            file_exists = True
    except FileNotFoundError:
        pass

    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["timestamp","message_id","email","name","status","batch_id","error"]
        )
        if not file_exists:
            writer.writeheader()
        writer.writerow(log)

def call_sns(session):
    # pass
    sns_client = get_sns_client(session=session)
    print(sns_client)

    try:
        response = sns_client.list_topics()
        print("✅ SNS accessible!")
        print(response["Topics"])
    except Exception as e:
        print("❌ SNS not accessible:", str(e))
    
    return sns_client

def get_sns_topic_details(sns_client):
    response = sns_client.get_topic_attributes(
            TopicArn=SNS_TOPIC_ARN
        )
    print(f"Topic Attributes: {response}")

    response = sns_client.list_subscriptions_by_topic(
             TopicArn=SNS_TOPIC_ARN
        )
    for sub in response["Subscriptions"]:
        print(sub)

def validate_log_file(filepath):

    try:
        with open(filepath, 'a', encoding='utf-8') as f:
            f.flush()

        return True

    except PermissionError:
        # print(f"\nERROR: '{filepath}' is OPEN in Excel.")
        return False

    except Exception as e:
        print(f"\nERROR checking '{filepath}': {e}")
        return False


def validate_all_logs():

    files = [
        "logs/send_log.csv",
        "logs/events_log.csv",
        "logs/retry_queue.csv"
    ]

    failed = []

    for file in files:
        if not validate_log_file(file):
            failed.append(file)

    if failed:
        print("\nProgram stopped.")
        print("Please close these files and rerun:\n")

        for f in failed:
            print(f" - {f}")

        sys.exit(1)

    print("\nAll log files validated successfully.")

if __name__ == "__main__":
    validate_all_logs()

    print("Starting email send process...")
    ses_client = get_ses_client(session=ses_session) 
    # sns_client = get_sns_client(session) 
    # print(boto3.Session().get_credentials().method)
    # get_ses_config_details()    
    # BODY_TEXT= load_template("TEXT")
    # BODY_HTML = load_template("HTML")
    # get_sns_topic_details(sns_client=sns_client)
    recipients = load_recipients(f"data/{RECIPIENT_FILE}")#recipients.csv
    print(f"Total recipients loaded: {len(recipients)}")
    print(f" subject is :{SUBJECT}")
    for cnt,r in enumerate(recipients,start=1):
        try:
            send_email(
                recipient=r,
                ses_client=ses_client,
                sender=SENDER,
                subject=SUBJECT,
                body_text=BODY_TEXT,
                body_html=BODY_HTML,
                batch_id=BATCH_ID,
                append_log=append_log
            )
            time.sleep(SLEEP_BETWEEN_EMAILS)  # to avoid hitting SES rate limits
            if (cnt % 10)==0:
                print(f"Completed sending to {cnt}/{len(recipients)} recipients.")
        except Exception as e:
            print(f"❌ Error sending email to {r['email']}: {str(e)}")
    
    print("Email send process completed.")    
