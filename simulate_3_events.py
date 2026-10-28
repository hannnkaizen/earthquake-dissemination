# simulate_3_events.py
import csv
import os
from APInPASS import BASE_DIR

OUTPUT_CSV = os.path.join(BASE_DIR, "dissemination_parsed.csv")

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
    "status",  # PENDING / PROCESSING / DONE / FAILED
]

# 3 Real BMKG Sample Events
SAMPLE_EVENTS = [
    {
        "id": "86659",
        "log_time": "2026-09-12 19:49:31+00:00",
        "media_path": os.path.join(BASE_DIR, "media", "media_86659.jpg"),
        "magnitude": "2.6",
        "event_time": "13-Sep-26 02:45:49 WIB",
        "latitude": "8.24 LS",
        "longitude": "117.70 BT",
        "location_description": "42 km Timur Laut SUMBAWA-NTB",
        "depth": "14 km",
        "source": "BMKG",
        "status": "PENDING",
    },
    {
        "id": "86660",
        "log_time": "2026-09-12 19:50:40+00:00",
        "media_path": os.path.join(BASE_DIR, "media", "media_86660.jpg"),
        "magnitude": "1.4",
        "event_time": "13-Sep-26 02:47:09 WIB",
        "latitude": "8.33 LS",
        "longitude": "120.17 BT",
        "location_description": "36 km Timur Laut LABUANBAJO-NTT",
        "depth": "8 km",
        "source": "BMKG",
        "status": "PENDING",
    },
    {
        "id": "86661",
        "log_time": "2026-09-12 19:55:31+00:00",
        "media_path": os.path.join(BASE_DIR, "media", "media_86661.jpg"),
        "magnitude": "1.3",
        "event_time": "13-Sep-26 02:47:20 WIB",
        "latitude": "8.40 LS",
        "longitude": "121.52 BT",
        "location_description": "39 km Timur Laut MBAY-NAGEKEO-NTT",
        "depth": "5 km",
        "source": "BMKG",
        "status": "PENDING",
    },
]


def seed_queue():
  file_exists = os.path.exists(OUTPUT_CSV)

  with open(OUTPUT_CSV, "a", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=CSV_FIELDNAMES)
    if not file_exists:
      writer.writeheader()
    for event in SAMPLE_EVENTS:
      writer.writerow(event)

  print(
      f"[+] Injected {len(SAMPLE_EVENTS)} events with status='PENDING' into"
      f" {OUTPUT_CSV}"
  )


if __name__ == "__main__":
  seed_queue()