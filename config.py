import os
from dotenv import load_dotenv

load_dotenv()

# Telegram API
TG_API_ID = int(os.environ["TG_API_ID"])
TG_API_HASH = os.environ["TG_API_HASH"]

# Alert bot
TG_BOT_TOKEN = os.environ["TG_BOT_TOKEN"]
TG_ALERT_CHAT_ID = os.environ["TG_ALERT_CHAT_ID"]

# Groups to monitor — comma-separated in .env
TARGET_GROUPS = [g.strip() for g in os.environ["TARGET_GROUPS"].split(",") if g.strip()]

# Path for saving captured images
IMAGES_DIR = os.path.join(os.path.dirname(__file__), "data", "captured_images")
