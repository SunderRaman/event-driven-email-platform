from pathlib import Path
import pandas as pd

# -----------------------------
# BASE PATH
# -----------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

events_log_path = BASE_DIR / "logs" / "events_log.csv"
retry_queue_path = BASE_DIR /"logs"/ "retry_queue.csv"
selected_batches = ["20260511_1632"]

print(f"Reading events log from: {events_log_path}")

# -----------------------------
# LOAD EVENTS LOG
# -----------------------------

df = pd.read_csv(events_log_path)

print(f"Total event records: {len(df)}")

# -----------------------------
# FILTER TRANSIENT BOUNCES
# -----------------------------

retry_df = df[
    (df['event_type'] == 'Bounce') &
    (df['details'] == 'Transient') &
    (df['batch_id'].isin(selected_batches))
].copy()

retry_df = retry_df[
    retry_df['batch_id'] != 'UNKNOWN'
]

print(f"Transient bounces found: {len(retry_df)}")

# -----------------------------
# KEEP LATEST PER EMAIL
# -----------------------------

retry_df['timestamp'] = pd.to_datetime(retry_df['timestamp'])

retry_df = retry_df.sort_values(
    by='timestamp',
    ascending=False
)

retry_df = retry_df.drop_duplicates(
    subset=['email'],
    keep='first'
)

print(f"Unique retry candidates: {len(retry_df)}")


retry_df['retry_attempt'] = 0
retry_df['retry_status'] = 'PENDING'

# -----------------------------
# SAVE RETRY QUEUE
# -----------------------------

retry_df.to_csv(retry_queue_path, index=False)

print(f"\nRetry queue created:")
print(retry_queue_path)