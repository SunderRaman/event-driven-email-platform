import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
LOGS_DIR = BASE_DIR / "logs"

CLICK_FILE_PATH = LOGS_DIR/ "Clicks_06052026_1.csv"
SEND_LOG_PATH = LOGS_DIR / "send_log.csv"
EVENTS_LOG_PATH = LOGS_DIR / "events_log.csv"
OUTPUT_FILE_PATH = LOGS_DIR / "email_analysis_output.csv"

def funnel_analysis(merged,send_df):
    bots_clicks_duration =5
    clean_df = merged[
            (merged['event_to_click_secs'].isna()) | 
            (merged['event_to_click_secs'] >= 5)
    ]
    bots_clicks = merged[
        (merged['event_to_click_secs'] < bots_clicks_duration)
    ]
   
    total_sent = send_df['email'].nunique()
    #delivered = merged[merged['event_time'].notna()]['email'].nunique()
    delivered = events_df[
                    (events_df['event_type'].str.lower() == 'delivery') &
                    (events_df['email'].isin(send_df['email']))
                ]['email'].nunique()
    clicked_raw = merged[merged['click_time'].notna()]['email'].nunique()
    clicked_clean = clean_df[clean_df['click_time'].notna()]['email'].nunique()

    print(f"Sent: {total_sent}")
    print(f"Delivered: {delivered} ({delivered/total_sent:.2%})")
    print(f"Clicks (Raw): {clicked_raw} ({clicked_raw/delivered:.2%})")
    print(f"Clicks (Clean): {clicked_clean} ({clicked_clean/delivered:.2%})")
    print(f"bots (clicks < {bots_clicks_duration} secs): {len(bots_clicks)}")

def classify(x):
    if x < 5:
        return "Bot(Instant)"
    elif x < 30:
        return "Suspicious"
    elif x < 60:
        return "Bot(Deferred)"
    else:
        return "Human"
# Load files
send_df = pd.read_csv(SEND_LOG_PATH)
events_df = pd.read_csv(EVENTS_LOG_PATH)
click_df = pd.read_csv(CLICK_FILE_PATH)
# Convert to datetime
send_df['send_time'] = pd.to_datetime(send_df['timestamp'], utc=True)
events_df['event_time'] = pd.to_datetime(events_df['timestamp'], utc=True)
click_df['click_time'] = pd.to_datetime(click_df['created_at'],format='%d-%m-%Y %H:%M:%S')
click_df['click_time'] = click_df['click_time'].dt.tz_localize('UTC')

start = pd.Timestamp('2026-05-06', tz='UTC')
end   = pd.Timestamp('2026-05-07', tz='UTC')  # exclusive

# Filtering the send_df for a specific date range as per above
send_df = send_df[(send_df['send_time'] >= start) & (send_df['send_time'] < end)]
events_df = events_df[(events_df['event_time'] >= start) & (events_df['event_time'] < end)]

send_df = send_df.sort_values('send_time')
events_df = events_df.sort_values('event_time')
click_df = click_df.sort_values('click_time')

send_set = set(send_df['email'])
event_set = set(events_df['email'])
click_set = set(click_df['email'])

print("Send ∩ Event:", len(send_set & event_set))
print("Send ∩ Click:", len(send_set & click_set))
print("Event ∩ Click:", len(event_set & click_set))
print("All 3:", len(send_set & event_set & click_set))

# 4️⃣ Merge all three
send_event_df = pd.merge_asof(
    send_df,
    events_df,
    by='email',
    left_on='send_time',
    right_on='event_time',
    direction='forward',
    tolerance=pd.Timedelta('5min')
)
# final_df = final_df.rename(columns={'timestamp': 'send_time'})
send_event_df = send_event_df.sort_values('send_time')
click_df = click_df.sort_values('click_time')

# print(send_event_df['send_time'].is_monotonic_increasing)
# print(click_df['click_time'].is_monotonic_increasing)

final_df = pd.merge_asof(
    send_event_df,
    click_df,
    by='email',
    left_on='send_time',
    right_on='click_time',
    direction='forward',
    tolerance=pd.Timedelta('2D')
)


# email = "jxxxx666@zzzzyy.com"

# print(f"Send times for {email}:")
# print(send_df[send_df['email'] == email][['send_time']])
# print(click_df[click_df['email'] == email][['click_time']])
# print(events_df[events_df['email'] == email][['event_time']])
print(f"Total records after merging: {len(final_df)}")
final_df = final_df[
    (final_df['event_time'] >= final_df['send_time']) &
    (abs(final_df['click_time'] - final_df['event_time']) <= pd.Timedelta('2d'))
]               


# 5️⃣ Calculate time differences
final_df['send_to_event_secs'] = (final_df['event_time'] - final_df['send_time']).dt.total_seconds()
final_df['event_to_click_secs'] = (final_df['click_time'] - final_df['event_time']).dt.total_seconds()
final_df['click_type'] = final_df['event_to_click_secs'].apply(classify)

final_df_clean = (
    final_df
    .rename(columns={
        'message_id_x': 'message_id',
        'batch_id_x': 'batch_id'
    })
    [[
        'message_id',
        'email',
        'name',
        'status',
        'batch_id',
        'send_time',
        'event_type',
        'event_time',
        'click_time',
        'send_to_event_secs',
        'event_to_click_secs',
        'click_type'
    ]]
)

funnel_analysis(final_df,send_df)

# 6️⃣ Sort for analysis
final_df_clean = final_df_clean.sort_values(by='send_time', ascending=False)
final_df_clean.to_csv(OUTPUT_FILE_PATH, index=False)


print(final_df_clean.head())