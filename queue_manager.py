# queue_manager.py
import csv
import os
import subprocess
import time
from APInPASS import BASE_DIR

OUTPUT_CSV = os.path.join(BASE_DIR, "dissemination_parsed.csv")
XDOTOOL_SCRIPT = os.path.join(BASE_DIR, "xdotool_dispatch.sh")
POLL_INTERVAL = 3  # Check every 3 seconds


def read_csv_records():
  if not os.path.exists(OUTPUT_CSV):
    return [], []

  records = []
  with open(OUTPUT_CSV, "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    fieldnames = reader.fieldnames
    for row in reader:
      records.append(row)
  return records, fieldnames


def write_csv_records(records, fieldnames):
  with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(records)


def process_queue():
  records, fieldnames = read_csv_records()
  if not records:
    return

  updated = False
  for row in records:
    if row.get("status") == "PENDING":
      msg_id = row.get("id")
      caption_text = row.get("location_description", "")
      media_path = row.get("media_path", "")
      location = row.get("location_description")
      mag = row.get("magnitude")
      origin_time = row.get("event_time")

      # Reconstruct BMKG Caption if parsed attributes exist
      if row.get("magnitude"):
        caption_text = (
            f"Info Gempa Mag:{row.get('magnitude')},"
            f" {row.get('event_time')}, Lok: {row.get('latitude')} -"
            f" {row.get('longitude')} ({row.get('location_description')}),"
            f" Kedlmn: {row.get('depth')} ::{row.get('source')}"
        )

      print(f"\n[!] Queue Manager picked PENDING event ID: {msg_id}")
      image_arg = (
          media_path
          if (media_path != "No media" and os.path.exists(media_path))
          else ""
      )

      # Mark as PROCESSING first
      row["status"] = "PROCESSING"
      write_csv_records(records, fieldnames)

      # Trigger xdotool GUI dispatch
      try:
        print(f"[*] Executing xdotool dispatch for ID {msg_id}...")
        subprocess.run([XDOTOOL_SCRIPT, caption_text, image_arg, location, mag, origin_time, msg_id], check=True)
        print(f"[+] Successfully dispatched ID {msg_id} via xdotool!")
        row["status"] = "DONE"
      except subprocess.CalledProcessError as e:
        print(f"[-] xdotool failed for ID {msg_id}: {e}")
        row["status"] = "FAILED"

      updated = True
      break  # Process one item per iteration loop

  if updated:
    write_csv_records(records, fieldnames)


def main():
  print("[*] Queue Manager active. Monitoring CSV for PENDING tasks...")
  while True:
    try:
      process_queue()
    except Exception as e:
      print(f"[-] Error in queue manager loop: {e}")
    time.sleep(POLL_INTERVAL)


if __name__ == "__main__":
  main()