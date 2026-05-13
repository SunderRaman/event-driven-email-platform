# Event-Driven Email Engagement Platform

A Python-based email engagement platform using AWS SES, SNS, FastAPI, retry orchestration, and event-driven tracking.

## Features
- Bulk email sending via AWS SES
- SNS event tracking
- Bounce classification
- Retry queue generation
- Controlled resend workflows
- Batch-based tracking
- CSV analytics
- FastAPI SNS listener
- Docker-ready deployment support

## Architecture
Email Send
↓
SES
↓
SNS Notifications
↓
FastAPI Listener
↓
Event Logs
↓
Retry Queue
↓
Resend Workflow

## Setup
1. Clone the repository
2. Install dependencies using `requirements.txt`
3. Create `.env` file
4. Start FastAPI SNS listener
5. Run send_email_ses module

## Project Structure

app/                → Core email + retry logic  
analytics/          → CSV analytics utilities  
sample_logs/        → Sample sanitized logs  
sample_data/        → Sample recipient datasets  
sample_templates/   → Sample email templates

## Environment Variables
- AWS_REGION
- SENDER_EMAIL
- SNS_TOPIC_ARN

### Disclaimer
Sample data/templates/logs are synthetic and provided only for demonstration purposes.