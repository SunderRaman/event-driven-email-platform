import pandas as pd
import boto3
import time

from pathlib import Path
from datetime import datetime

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
    SLEEP_BETWEEN_EMAILS
)
# -----------------------------------
# PATHS
# -----------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

retry_queue_path = BASE_DIR / "logs" / "retry_queue.csv"

send_log_path = BASE_DIR / "logs" / f"{LOG_FILE}.csv"

send_df = pd.read_csv(send_log_path)

# Keep only required columns
send_df = send_df[['email', 'name']]

# Remove duplicates
send_df = send_df.drop_duplicates(subset=['email'])

print(f"Unique emails in send log: {len(send_df)}")
# -----------------------------------
# LOAD RETRY QUEUE
# -----------------------------------

retry_df = pd.read_csv(retry_queue_path)

print(f"Total retry records in {retry_queue_path}: {len(retry_df)}")

# -----------------------------------
# FILTER PENDING RETRIES
# -----------------------------------
retry_df = retry_df.merge(
    send_df,
    on='email',
    how='left'
)

pending_df = retry_df[
    retry_df['retry_status'] == 'PENDING'
].copy()

print(f"Pending retries found: {len(pending_df)}")


if len(pending_df) == 0:
    print("No pending retries.")
    exit()

# -----------------------------------
# CREATE RETRY BATCH ID
# -----------------------------------

# RETRY_BATCH_ID = datetime.now().strftime("%Y%m%d_%H%M") + "_RETRY1"

print(f"Retry Batch ID: {BATCH_ID}")

# -----------------------------------
# SES CLIENT
# -----------------------------------

ses_client = boto3.client(
    "ses",
    region_name=AWS_REGION
)

# -----------------------------------
# APPEND LOG FUNCTION
# -----------------------------------

def append_log(log):
    print(log)

    # Reuse your existing append_log implementation here

# -----------------------------------
# RESEND LOOP
# -----------------------------------

for idx, row in pending_df.iterrows():

    recipient = {
        "email": row["email"],
        "name": row.get("name", "Respondent")
    }

    print(f"Retrying: {recipient['email']}")

    result = send_email(
        recipient=recipient,
        ses_client=ses_client,
        sender=SENDER,
        subject=SUBJECT,
        body_text=BODY_TEXT,
        body_html=BODY_HTML,
        batch_id=BATCH_ID,
        append_log=append_log
    )

    if result["success"]:

        retry_df.loc[idx, "retry_status"] = "SENT"

    else:

        retry_df.loc[idx, "retry_status"] = "FAILED"

    retry_df.loc[idx, "retry_attempt"] += 1

    time.sleep(SLEEP_BETWEEN_EMAILS)

# -----------------------------------
# SAVE UPDATED RETRY QUEUE
# -----------------------------------

retry_df.to_csv(retry_queue_path, index=False)

print("\nRetry processing completed.")