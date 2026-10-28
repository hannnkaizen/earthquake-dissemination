#!/usr/bin/env bash

# ==============================================================================
# INPUT ARGUMENTS
# ==============================================================================
CAPTION_TEXT="${1:-$FIXED_CAPTION}"
IMAGE_PATH="${2:-$FIXED_IMAGE}"
RAW_LOC="${3##* }"
LOCATION="${RAW_LOC//-/ }"
MAG="$4"
ORIGIN_TIME="$5"
MSG_ID="$6"

# Resolve background template image path (.png or .jpg fallback)
GENAP_BASE="/home/han/GitHub/earthquake-dissemination/genap"
GENAP_IMG="$GENAP_BASE"
[ -f "${GENAP_BASE}.png" ] && GENAP_IMG="${GENAP_BASE}.png"
[ -f "${GENAP_BASE}.jpg" ] && GENAP_IMG="${GENAP_BASE}.jpg"

# Define full target output path using $MSG_ID
PROCESSED_IMAGE="/home/han/GitHub/earthquake-dissemination/media/PROCESSED_IMAGE_${MSG_ID}.png"

# ==============================================================================
# IMAGE EDITING & APPENDING (MAGICK PREPROCESSING)
# ==============================================================================
process_image() {
    if [ -f "$IMAGE_PATH" ]; then
        echo "[*] Editing and appending image using ImageMagick..."
        
        # Render image composition and output directly to $PROCESSED_IMAGE
        magick "$GENAP_IMG" \( "$IMAGE_PATH" -resize 225% \) -gravity center -geometry +0+15 -composite \
            -font "Poppins-Bold" \
            -pointsize 44 \
            -fill '#1a499a' \
            -gravity center \
            -annotate +30-460 "${LOCATION}" \
            -pointsize 52 \
            -annotate -220+490 "${MAG}" \
            -pointsize 24 \
            -annotate +150+490 "${ORIGIN_TIME}" \
            "$PROCESSED_IMAGE"

        if [ -f "$PROCESSED_IMAGE" ]; then
            IMAGE_PATH="$PROCESSED_IMAGE"
            echo "[+] Processed image successfully created: $PROCESSED_IMAGE"
        else
            echo "[-] Error: ImageMagick processing failed."
            exit 1
        fi
    else
        echo "[-] WARNING: Main image $IMAGE_PATH not found. Skipping Magick edit."
    fi
}

# Run image preprocessing before clipboard actions
process_image

# ==============================================================================
# CLIPBOARD HELPER FUNCTIONS
# ==============================================================================

# 1. Copy processed image binary to Clipboard (For X, FB, WA)
set_img() {
    if [ -f "$IMAGE_PATH" ]; then
        echo "[+] Loading PROCESSED IMAGE BINARY to clipboard..."
        magick "$IMAGE_PATH" png:- | xclip -selection clipboard -t image/png
        sleep 0.4
    else
        echo "[-] ERROR: Image file not found at $IMAGE_PATH"
    fi
}

# 2. Copy processed image file path string to Clipboard (For Instagram File Chooser)
set_path() {
    if [ -f "$IMAGE_PATH" ]; then
        echo "[+] Loading PROCESSED IMAGE PATH STRING to clipboard..."
        echo -n "$IMAGE_PATH" | xclip -selection clipboard
        sleep 0.4
    fi
}

# 3. Copy caption text to Clipboard
set_txt() {
    echo "[+] Loading CAPTION TEXT to clipboard..."
    echo -n "$CAPTION_TEXT" | xclip -selection clipboard
    sleep 0.4
}

# ==============================================================================
# DISPATCH AUTOMATION SEQUENCE (4 WINDOWS)
# ==============================================================================

# ------------------------------------------------------------------------------
# WINDOW 1: WHATSAPP WEB
# ------------------------------------------------------------------------------
echo -e "\n[*] [4/4] Processing Window 4 (WhatsApp Web)..."
xdotool mousemove 1235 743 click 1 # Choose Group Chat
sleep 0.5

set_img                             # TAG: Paste Processed Image Binary
xdotool key --clearmodifiers ctrl+v # Paste Image (Triggers WA preview window)
sleep 2.0                           # Wait for image preview window to load fully

set_txt                             # TAG: Paste Caption
xdotool key --clearmodifiers ctrl+v # Paste Caption into "Add a caption..."
sleep 0.5

xdotool key Return                  # Send message
sleep 1.0

# ------------------------------------------------------------------------------
# WINDOW 2: FACEBOOK
# ------------------------------------------------------------------------------
echo -e "\n[*] [2/4] Processing Window 2 (Facebook)..."
xdotool mousemove 1328 138 click 1 # Click "What's on your mind?"
sleep 1.5

set_txt                             # TAG: Paste Caption
xdotool key --clearmodifiers ctrl+v # Paste caption
sleep 0.5

set_img                             # TAG: Paste Processed Image Binary
xdotool key --clearmodifiers ctrl+v # Paste Image
sleep 2.0

xdotool mousemove 1465 518 click 1 # Post
sleep 1.5


# ------------------------------------------------------------------------------
# WINDOW 3: INSTAGRAM WEB
# ------------------------------------------------------------------------------
echo -e "\n[*] [3/4] Processing Window 3 (Instagram)..."
xdotool mousemove 76 870 click 1  # "Create"
sleep 0.5
xdotool mousemove 119 902 click 1 # "Post"
sleep 0.5
xdotool mousemove 496 902 click 1 # "Select From Computer"
sleep 1.5

# Dialog GTK File Selector
xdotool key ctrl+l                # Open link path file
sleep 0.5
set_path                          # TAG: Paste Processed Image File Path
xdotool key --clearmodifiers ctrl+v # Paste image path
xdotool key Return                # Confirmation dialog file
sleep 1.0

xdotool mousemove 354 1000 click 1 # Select Crop
sleep 0.5
xdotool mousemove 378 862 click 1 # Original size
sleep 0.5
xdotool mousemove 645 671 click 1 # Crop -> Next
sleep 0.8
xdotool mousemove 758 671 click 1 # Filter -> Next
sleep 0.8

xdotool mousemove 682 755 click 1 # Focus on caption textbox
sleep 0.5
set_txt                           # TAG: Paste Caption
xdotool key --clearmodifiers ctrl+v # Paste Caption
sleep 0.5

xdotool mousemove 758 671 click 1 # Share
sleep 1.5

# ------------------------------------------------------------------------------
# WINDOW 4: X (TWITTER)
# ------------------------------------------------------------------------------
echo -e "\n[*] [1/4] Processing Window 1 (X / Twitter)..."
xdotool mousemove 162 486 click 1 # Click Post button
sleep 1.5

set_txt                             # TAG: Paste Caption
xdotool key --clearmodifiers ctrl+v # Paste caption
sleep 0.5

set_img                             # TAG: Paste Processed Image Binary
xdotool key --clearmodifiers ctrl+v # Paste image
sleep 2.0

xdotool key ctrl+Return             # Execute send tweet
sleep 1.0


sleep 5
xdotool mousemove 758 671 click 1   # Done for instagram


echo -e "\n[+] DISPATCH COMPLETED SUCCESSFULLY WITH EDITED IMAGE!"