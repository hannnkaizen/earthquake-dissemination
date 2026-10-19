# Dissemination.py
import csv
from datetime import datetime, timedelta, timezone
import os
import re
from telethon import TelegramClient, events

from APInPASS import (
    API_HASH,
    API_ID,
    BASE_DIR,
    CHANNEL_TARGET,
    MAX_BACKLOG_DAYS,
    MAX_FILE_SIZE_MB,
    MAX_MESSAGE_LIMIT,
    TARGET_WA_PHONE,
)
from ig_autopost import post_to_instagram
from wa_autopost import send_whatsapp_message

MEDIA_DIR = os.path.join(BASE_DIR, "media")
OUTPUT_TXT = os.path.join(BASE_DIR, "telegram_dissemination.txt")
OUTPUT_CSV = os.path.join(BASE_DIR, "dissemination_parsed.csv")

CONTENT_PATTERN = re.compile(
    r"Info Gempa Mag:(?P<magnitude>[\d.]+),\s*"
    r"(?P<event_time>[^,]+),\s*"
    r"Lok:\s*(?P<lat>[\d.]+\s*(?:LS|LU))\s*-\s*(?P<lon>[\d.]+\s*(?:BT|BB))\s*"
    r"\((?P<location>[^)]+)\),\s*"
    r"Kedlmn:\s*(?P<depth>\d+\s*km)"
    r"(?:\s*::(?P<source>\w+))?",
    re.IGNORECASE,
)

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
]

os.makedirs(MEDIA_DIR, exist_ok=True)

if not os.path.exists(OUTPUT_CSV):
  with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=CSV_FIELDNAMES)
    writer.writeheader()

client = TelegramClient(
    "dissemination_session",
    API_ID,
    API_HASH,
    connection_retries=None,
    retry_delay=5,
    auto_reconnect=True,
)


def save_to_csv(msg_id, msg_date, media_path, caption_text):
  match = CONTENT_PATTERN.search(caption_text) if caption_text else None

  if match:
    data = match.groupdict()
    row = {
        "id": msg_id,
        "log_time": str(msg_date),
        "media_path": media_path,
        "magnitude": data.get("magnitude", ""),
        "event_time": data.get("event_time", ""),
        "latitude": data.get("lat", ""),
        "longitude": data.get("lon", ""),
        "location_description": data.get("location", ""),
        "depth": data.get("depth", ""),
        "source": data.get("source") or "BMKG",
    }
  else:
    row = {
        "id": msg_id,
        "log_time": str(msg_date),
        "media_path": media_path,
        "magnitude": "",
        "event_time": "",
        "latitude": "",
        "longitude": "",
        "location_description": caption_text,
        "depth": "",
        "source": "",
    }

  with open(OUTPUT_CSV, "a", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=CSV_FIELDNAMES)
    writer.writerow(row)


async def process_and_save(message, log_prefix="[REALTIME]"):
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
    with open(OUTPUT_TXT, "a", encoding="utf-8") as f:
      f.write(
          f"[{message.date}] - ID: {message.id}\nMedia  :"
          f" {media_status}\nContent: {caption_text}\n"
          + "-" * 50
          + "\n"
      )

    save_to_csv(message.id, message.date, media_status, caption_text)

    # Dispatch to Instagram & WhatsApp only during live events
    if log_prefix == "[REALTIME]":
      if media_status != "No media" and os.path.exists(media_status):
        post_to_instagram(
            image_path=media_status,
            caption_text=caption_text,
            publish_story=True,
        )

      if caption_text:
        send_whatsapp_message(
            phone_number=TARGET_WA_PHONE, message_text=caption_text
        )


@client.on(events.NewMessage(chats=CHANNEL_TARGET))
async def handle_new_message(event):
  print(f"\n[!] New event received at {event.message.date}")
  await process_and_save(event.message, log_prefix="[REALTIME]")


async def main():
  print(f"[*] Standby: monitoring channel @{CHANNEL_TARGET} in real-time...")
  await client.run_until_disconnected()


with client:
  client.loop.run_until_complete(main())