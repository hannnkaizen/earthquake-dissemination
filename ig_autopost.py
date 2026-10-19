# ig_autopost.py
import os
import time
from instagrapi import Client
from APInPASS import IG_USERNAME, IG_PASSWORD, BASE_DIR

SESSION_FILE = os.path.join(BASE_DIR, "ig_personal_session.json")


def get_instagram_client():
  """Authenticates using cached session settings to bypass password checkpoints."""
  cl = Client()

  if os.path.exists(SESSION_FILE):
    try:
      cl.load_settings(SESSION_FILE)
      cl.login(IG_USERNAME, IG_PASSWORD)
      print("[+] Authenticated via saved Instagram session.")
      return cl
    except Exception as e:
      print(f"[-] Session expired ({e}). Performing fresh login...")

  cl.login(IG_USERNAME, IG_PASSWORD)
  cl.dump_settings(SESSION_FILE)
  print("[+] Instagram session cached successfully.")
  return cl


def post_to_instagram(image_path, caption_text, publish_story=True):
  """Uploads local media to personal Instagram Feed and Story."""
  if not os.path.exists(image_path):
    print(f"[-] Local file not found: {image_path}")
    return False

  try:
    cl = get_instagram_client()

    # 1. Post to Feed
    print(f"[*] Uploading {os.path.basename(image_path)} to Instagram Feed...")
    feed_post = cl.photo_upload(path=image_path, caption=caption_text)
    print(f"[+] Posted to Instagram Feed! Media PK: {feed_post.pk}")

    time.sleep(5)

    # 2. Post to Story
    if publish_story:
      print(
          f"[*] Uploading {os.path.basename(image_path)} to Instagram Story..."
      )
      story_post = cl.photo_upload_to_story(path=image_path)
      print(f"[+] Posted to Instagram Story! Media PK: {story_post.pk}")

    return True

  except Exception as e:
    print(f"[-] Instagram Auto-Post Failed: {e}")
    return False