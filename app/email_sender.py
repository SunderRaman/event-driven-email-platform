from datetime import datetime, timezone

def send_email(
    recipient,
    ses_client,
    sender,
    subject,
    body_text,
    body_html,
    batch_id,
    append_log
):

    recipient_email = recipient["email"]
    recipient_name = recipient["name"]

    personalized_text = body_text.format(
        name=recipient_name,
        emailId=recipient_email
    )
    personalized_html = body_html.format(
        name=recipient_name,
        emailId=recipient_email
    )
    try:

        response = ses_client.send_email(
            Source=sender,
            Destination={
                "ToAddresses": [recipient_email],
            },
            Message={
                "Subject": {"Data": subject},
                "Body": {
                    "Text": {"Data": personalized_text}
                #   "Html": {"Data": personalized_html}
                }
            },
            ConfigurationSetName="my-first-configuration-set",
            Tags=[
                {
                    'Name': 'batch_id',
                    'Value': batch_id
                }
            ]
        )

        log = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "message_id": response["MessageId"],
            "email": recipient_email,
            "name": recipient_name,
            "status": "sent",
            "batch_id": batch_id,
            "error": ""
        }

        append_log(log)

        return {
            "success": True,
            "message_id": response["MessageId"]
        }

    except Exception as e:

        log = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "message_id": "",
            "email": recipient_email,
            "name": recipient_name,
            "status": "failed",
            "batch_id": batch_id,
            "error": str(e)
        }

        append_log(log)

        return {
            "success": False,
            "error": str(e)
        }