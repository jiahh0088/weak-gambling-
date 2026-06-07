import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")
DEFAULT_PREFIX = "."
OWNER_IDS = [int(x) for x in os.getenv("OWNER_IDS", "").split(",") if x]

EMBED_COLOR_PRIMARY = 0xFFD700
EMBED_COLOR_SUCCESS = 0x2ECC71
EMBED_COLOR_ERROR = 0xE74C3C
EMBED_COLOR_INFO = 0x3498DB
EMBED_COLOR_WARNING = 0xF39C12
EMBED_COLOR_PURPLE = 0x9B59B6
EMBED_COLOR_DARK = 0x2C3E50
EMBED_COLOR_PREMIUM = 0x1ABC9C

DEFAULT_CHAT_REWARD = 15
DEFAULT_VC_REWARD_PER_MIN = 8
DEFAULT_MUTE_BASE_COST = 50000
DEFAULT_MUTE_PERCENT = 10
MAX_MUTE_DURATION = 3600
MIN_MUTE_DURATION = 60

COOLDOWN_CHAT = 30
COOLDOWN_DAILY = 86400
COOLDOWN_WORK = 3600
COOLDOWN_CRIME = 7200
COOLDOWN_BEG = 300

BANK_INTEREST_RATE = 0.02
BANK_INTEREST_MAX = 100000

GAME_DEFAULTS = {
    "slots": {"min": 100, "max": 500000},
    "coinflip": {"min": 100, "max": 500000},
    "dice": {"min": 100, "max": 500000},
    "blackjack": {"min": 500, "max": 500000},
    "roulette": {"min": 100, "max": 500000},
    "highcard": {"min": 100, "max": 500000}
}

SHOP_ITEMS = {
    "mute_potion": {"name": "Mute Potion", "price": 50000, "description": "Mute any user for a duration", "emoji": "🧪"},
    "xp_boost": {"name": "XP Boost", "price": 25000, "description": "2x earnings for 1 hour", "emoji": "⚡"},
    "lucky_charm": {"name": "Lucky Charm", "price": 15000, "description": "+5% win chance for 30 min", "emoji": "🍀"},
    "shield": {"name": "Shield", "price": 30000, "description": "Immune to being robbed for 24h", "emoji": "🛡️"}
}

DEFAULT_ROLES = [
    {"name": "High Roller", "color": 0xFFD700, "price": 100000},
    {"name": "VIP", "color": 0x9B59B6, "price": 50000},
    {"name": "Gambler", "color": 0x3498DB, "price": 25000},
    {"name": "Rookie", "color": 0x2ECC71, "price": 10000}
]
