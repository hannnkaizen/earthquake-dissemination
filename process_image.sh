#!/usr/bin/env bash

# Usage: ./process_image.sh "RAW_IMAGE_PATH" "LOCATION" "MAG" "ORIGIN_TIME"

RAW_IMAGE="/home/han/GitHub/earthquake-dissemination/media/media_101298.jpg"
LOCATION="Labuan Bajo"
MAG="5.3"
ORIGIN_TIME="27-Okt-26 18:57:28 WIB"

GENAP_IMG="/home/han/GitHub/earthquake-dissemination/genap.png"
OUTPUT_IMAGE="/home/han/GitHub/earthquake-dissemination/media/processed_dispatch.png"

if [ ! -f "$RAW_IMAGE" ]; then
    echo "[-] Error: Raw image file '$RAW_IMAGE' not found."
    exit 1
fi

echo "[*] Running ImageMagick preprocessing..."

# 1. Menimpa RAW_IMAGE di tengah-tengah kanvas GENAP_IMG (-composite)
# 2. Menambahkan teks anotasi dengan offset Y berbeda agar tidak saling tumpang tindih
magick "$GENAP_IMG" \( "$RAW_IMAGE" -resize 225% \) -gravity center -geometry +0+15 -composite \
    -font "Poppins-Bold" \
    -pointsize 44 \
    -fill '#1a499a' \
    -gravity center \
    -annotate +30-460 "${LOCATION}" \
    -pointsize 52 \
    -annotate -220+490 "${MAG}" \
    -pointsize 24 \
    -annotate +150+490 "${ORIGIN_TIME}" \
    "$OUTPUT_IMAGE"

if [ -f "$OUTPUT_IMAGE" ]; then
    echo "[+] Processed image successfully created: $OUTPUT_IMAGE"
else
    echo "[-] Error: ImageMagick processing failed."
    exit 1
fi