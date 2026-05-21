import os
from pathlib import Path

from dotenv import load_dotenv

# Project Root is parent of config directory
ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

BOT_TOKEN = os.getenv("BOT_TOKEN")
INSTANCE_LOCK_PORT = int(os.getenv("INSTANCE_LOCK_PORT", "47291"))
