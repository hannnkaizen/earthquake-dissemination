# Dissemination.py
import csv
import os
import re
from datetime import datetime, timedelta, timezone
from telethon import TelegramClient, events

# APInPASS.py included

from APInPASS import (
    API_HASH,
    API_ID,
    BASE_DIR,
    CHANNEL_TARGET,
    MAX_BACKLOG_DAYS,
    MAX_FILE_SIZE_MB,
    MAX_MESSAGE_LIMIT,
)

MEDIA_DIR = os.path.join(BASE_DIR, "media")
OUTPUT_TXT = os.path.join(BASE_DIR, "telegram_dissemination.txt") # contains eq catalog
OUTPUT_CSV = os.path.join(BASE_DIR, "dissemination_parsed.csv") # contain eq catalog but csv version

# Reading data catalog based on caption on telegram messages
CONTENT_PATTERN = re.compile(
    r"Info Gempa Mag:(?P<magnitude>[\d.]+),\s*"
    r"(?P<event_time>[^,]+),\s*"
    r"Lok:\s*(?P<lat>[\d.]+\s*(?:LS|LU))\s*-\s*(?P<lon>[\d.]+\s*(?:BT|BB))\s*"
    r"\((?P<location>[^)]+)\),\s*"
    r"Kedlmn:\s*(?P<depth>\d+\s*km)"
    r"(?:\s*::(?P<source>\w+))?",
    re.IGNORECASE,
)

# Make the empty csv with its header

CSV_FIELDNAMES = [
    "id",
    "log_time",
    "media_path",
    "magnitude",
    "event_time",
    "latitude",
    "longitude",
    "location_description",
    "depth",
    "source",
    "status", # PENDING / DONE / FAILED
]

os.makedirs(MEDIA_DIR, exist_ok=True)

if not os.path.exists(OUTPUT_CSV):
  with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=CSV_FIELDNAMES)
    writer.writeheader()

# Telegram client

client = TelegramClient(
    "dissemination_session",
    API_ID,
    API_HASH,
    connection_retries=None,
    retry_delay=5,
    auto_reconnect=True,
)

# Fill CSV file based on telegram messages

def save_to_csv(msg_id, msg_date, media_path, caption_text):
  """Inserts the new message at line 2 (top of CSV data, directly below header)."""
  match = CONTENT_PATTERN.search(caption_text) if caption_text else None

  row = {
      "id": msg_id,
      "log_time": str(msg_date),
      "media_path": media_path,
      "magnitude": match.group("magnitude") if match else "",
      "event_time": match.group("event_time") if match else "",
      "latitude": match.group("lat") if match else "",
      "longitude": match.group("lon") if match else "",
      "location_description": match.group("location")
      if match
      else caption_text,
      "depth": match.group("depth") if match else "",
      "source": (
          match.group("source")
          if match and match.group("source")
          else "BMKG"
      ),
      "status": "PENDING",
  }

  # 1. Read existing rows
  existing_rows = []
  if os.path.exists(OUTPUT_CSV):
    with open(OUTPUT_CSV, "r", encoding="utf-8") as f:
      reader = csv.DictReader(f)
      existing_rows = list(reader)

  # 2. Prepend the new event at index 0 (line 2 in file)
  existing_rows.insert(0, row)

  # 3. Rewrite file with header + prepended rows
  with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=CSV_FIELDNAMES)
    writer.writeheader()
    writer.writerows(existing_rows)
    
# Log

async def process_message(message, log_prefix="[REALTIME]"):
  caption_text = message.message if message.message else ""
  media_status = "No media"

  if message.media:
    base_filename = os.path.join(MEDIA_DIR, f"media_{message.id}")
    already_exists = any(
        f.startswith(f"media_{message.id}") for f in os.listdir(MEDIA_DIR)
    )

    if not already_exists:
      downloaded_path = await client.download_media(
          message.media, file=base_filename
      )
      if downloaded_path:
        media_status = downloaded_path
    else:
      existing_files = [
          f for f in os.listdir(MEDIA_DIR) if f.startswith(f"media_{message.id}")
      ]
      media_status = (
          os.path.join(MEDIA_DIR, existing_files[0])
          if existing_files
          else "No media"
      )

  if caption_text or message.media:
    # Append raw text log
    with open(OUTPUT_TXT, "a", encoding="utf-8") as f:
      f.write(
          f"[{message.date}] - ID: {message.id}\nMedia  :"
          f" {media_status}\nContent: {caption_text}\n"
          + "-" * 50
          + "\n"
      )

    # Insert at top of CSV (line 2)
    save_to_csv(message.id, message.date, media_status, caption_text)
    print(
        f"{log_prefix} Inserted message ID {message.id} at line 2 (Status:"
        " PENDING)"
    )

@client.on(events.NewMessage(chats=CHANNEL_TARGET))
async def handle_new_message(event):
  await process_message(event.message, log_prefix="[REALTIME]")


async def main():
  print(
      f"[*] Telethon Listener Active. Monitoring @{CHANNEL_TARGET} for new"
      " alerts..."
  )
  await client.run_until_disconnected()


with client:
  client.loop.run_until_complete(main())