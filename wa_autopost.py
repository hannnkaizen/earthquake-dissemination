# wa_autopost.py
import asyncio
import os
from urllib.parse import quote
from playwright.async_api import async_playwright
from APInPASS import BASE_DIR, TARGET_WA_PHONE

SESSION_DIR = os.path.join(BASE_DIR, "wa_session_data")


async def send_whatsapp_message_async(
    phone_number=TARGET_WA_PHONE, message_text=""
):
  async with async_playwright() as p:
    browser = await p.chromium.launch_persistent_context(
        user_data_dir=SESSION_DIR,
        headless=True,
    )
    page = await browser.new_page()

    encoded_text = quote(message_text)
    url = (
        f"https://web.whatsapp.com/send?phone={phone_number}&text={encoded_text}"
    )

    await page.goto(url)

    send_button = page.locator(
        'button[aria-label="Send"], span[data-icon="send"]'
    )
    await send_button.wait_for(state="visible", timeout=60000)
    await send_button.click()

    await asyncio.sleep(3)
    await browser.close()
    print(f"[+] WhatsApp message dispatched to {phone_number}")


def send_whatsapp_message(
    message_text, phone_number=TARGET_WA_PHONE
):
  asyncio.run(
      send_whatsapp_message_async(
          phone_number=phone_number, message_text=message_text
      )
  )