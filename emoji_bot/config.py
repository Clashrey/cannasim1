import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
OWNER_USER_ID = int(os.getenv("OWNER_USER_ID", "0"))
REQUIRED_CHANNEL = os.getenv("REQUIRED_CHANNEL", "")

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN is not set in environment variables")

if not OWNER_USER_ID:
    raise ValueError("OWNER_USER_ID is not set in environment variables")

if not REQUIRED_CHANNEL:
    raise ValueError("REQUIRED_CHANNEL is not set in environment variables")
