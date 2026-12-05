```markdown
# Smart Automated Multi-Platform Earthquake Dissemination System

An automated, real-time seismic information dissemination pipeline built for **Stasiun Geofisika Kelas III Alor (BMKG)**. This system listens to official BMKG earthquake alerts via Telegram, parses seismic parameters in memory, composites branded infographic templates using ImageMagick, and dispatches alerts simultaneously across **X (Twitter)**, **Facebook**, **Instagram**, and **WhatsApp** in under 3 minutes (*Zero Delay*).

---

## System Architecture

The system uses a decoupled **Producer–Queue–Consumer** architecture to prevent GUI automation delays from blocking incoming Telegram events during earthquake swarms:

```text
[ Telegram Channel (@integrasidata) ]
                 │
                 ▼
┌──────────────────────────────────────────────────┐
│ 1. Ingestion Producer: Dissemination.py          │
│    • Captures real-time MTProto events           │
│    • Downloads raw epicentre map to media/       │
│    • Parses parameters via Regex                 │
│    • Prepends row (status: PENDING) to CSV       │
└────────────────────────┬─────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────┐
│ 2. Queue & Storage: dissemination_parsed.csv     │
└────────────────────────┬─────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────┐
│ 3. Queue Consumer: queue_manager.py              │
│    • Polls CSV for PENDING events                │
│    • Updates status: PENDING -> PROCESSING       │
│    • Triggers Bash/GUI dispatch pipeline         │
│    • Updates status: DONE / FAILED               │
└────────────────────────┬─────────────────────────┘
                         │
          ┌──────────────┴──────────────┐
          ▼                             ▼
┌───────────────────────┐     ┌───────────────────────┐
│ 4a. process_image.sh  │     │ 4b. xdotool_dispatch  │
│  • ImageMagick overlay│     │  • xclip clipboard    │
│  • genap/ganjil.png   │────►│  • 4-window GUI click │
│  • Text annotation    │     │  • X, FB, IG, WA      │
└───────────────────────┘     └───────────────────────┘

```

---

## Project Structure

```text
earthquake-dissemination/
│
├── APInPASS.py                    # Active API credentials, target channels, & paths (gitignored)
├── API.py.example                 # Template configuration file for initial setup
├── Dissemination.py               # Main Telethon listener, media downloader, & CSV queue producer
├── dissemination_session.session  # Persistent SQLite session file for Telegram authentication
│
├── queue_manager.py               # Background worker polling CSV for PENDING alerts
├── start_system.sh                # Master launcher script for listener and queue daemons
├── simulate_3_events.py           # Test utility to seed 3 sample BMKG events into the queue
│
├── process_image.sh               # ImageMagick script to composite maps onto templates & add text
├── xdotool_dispatch.sh            # X11 GUI automation & clipboard switcher for 4 browser windows
├── Separator.sh                   # Helper shell script for string/delimiter formatting
│
├── genap.png                      # 1080x1440 portrait infographic template (even)
├── ganjil.png                     # 1080x1440 portrait infographic template (odd)
│
├── dissemination_parsed.csv       # Primary structured seismic database & dispatch queue
├── dissemination_parsed1.csv      # Secondary/backup CSV archive
├── telegram_dissemination.txt     # Raw chronological text log of incoming Telegram messages
│
├── media/                         # Directory for downloaded raw maps & PROCESSED_IMAGE_*.png
├── __pycache__/                   # Compiled Python bytecode cache
├── LICENSE                        # Repository license
└── README.md                      # Project documentation

```

---

## Prerequisites

### 1. Operating System & Desktop Environment

* **Linux with X11 Display Server** (Tested on Arch Linux / XFCE). *Note: `xdotool` and `xclip` require an active X11 graphical session and will not work in headless Wayland or pure SSH sessions without `DISPLAY`.*
* **Poppins-Bold** font installed on the system for ImageMagick text rendering.

### 2. System Packages

Install `imagemagick`, `xdotool`, and `xclip`:

```bash
# Arch Linux
sudo pacman -S imagemagick xdotool xclip

# Ubuntu / Debian
sudo apt update && sudo apt install imagemagick xdotool xclip

```

### 3. Python Dependencies

Ensure Python 3.8+ is installed along with `telethon`:

```bash
pip install telethon

```

---

## Setup & Configuration

1. **Clone the Repository**
```bash
git clone [https://github.com/your-username/earthquake-dissemination.git](https://github.com/your-username/earthquake-dissemination.git)
cd earthquake-dissemination

```


2. **Configure Credentials**
Copy the example configuration file and populate your Telegram API credentials (`API_ID`, `API_HASH`), target channel, and working directory path:
```bash
cp API.py.example APInPASS.py
nano APInPASS.py

```


3. **Grant Execution Permissions to Bash Scripts**
```bash
chmod +x start_system.sh xdotool_dispatch.sh process_image.sh Separator.sh

```


4. **Authenticate Telegram Session (First Run Only)**
Run `Dissemination.py` interactively once to generate `dissemination_session.session`:
```bash
python3 Dissemination.py

```


Enter your phone number and verification code when prompted, then press `Ctrl+C` once connected.

---

## Desktop Window Layout Setup

Before starting the system, arrange **4 non-overlapping browser windows** side-by-side (tiled layout) on your desktop screen so `xdotool_dispatch.sh` can click and paste accurately:

1. **Window 1:** X (Twitter) — Home feed logged in.
2. **Window 2:** Facebook — Home/Page feed logged in.
3. **Window 3:** Instagram Web — Profile/Home feed logged in.
4. **Window 4:** WhatsApp Web — Active chat list with the target dissemination group visible.

> **Calibrating Coordinates:** If your screen resolution or window positions differ from the defaults in `xdotool_dispatch.sh`, hover your cursor over each target button/input box and run:
> ```bash
> xdotool getmouselocation
> 
> ```
> 
> 
> Update the `mousemove X Y` coordinates in `xdotool_dispatch.sh` accordingly.

---

## Usage

### Start the 24/7 Automated System

Launch both the Telegram listener (`Dissemination.py`) and the queue worker (`queue_manager.py`) in the background:

```bash
./start_system.sh

```

Monitor real-time logs:

```bash
tail -f telethon_listener.log queue_manager.log

```

### Run a Dry-Run Simulation (3 Events)

To test the queue processor, ImageMagick compositing, and 4-window `xdotool` dispatch without waiting for a live earthquake:

1. Ensure `queue_manager.py` is running (or start it in a terminal).
2. Inject 3 sample BMKG events into `dissemination_parsed.csv`:
```bash
python3 simulate_3_events.py

```



---

## License

This project is licensed under the terms specified in the [LICENSE](https://www.google.com/search?q=LICENSE) file.

```

```