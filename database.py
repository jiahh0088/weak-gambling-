import sqlite3
import aiosqlite
import asyncio
from datetime import datetime

DB_PATH = "data/economy.db"

async def init_db():
    import os
    os.makedirs("data", exist_ok=True)
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                guild_id INTEGER,
                balance INTEGER DEFAULT 1000,
                bank INTEGER DEFAULT 0,
                total_won INTEGER DEFAULT 0,
                total_lost INTEGER DEFAULT 0,
                games_played INTEGER DEFAULT 0,
                daily_streak INTEGER DEFAULT 0,
                last_daily TEXT,
                last_work TEXT,
                last_crime TEXT,
                last_beg TEXT,
                chat_cooldown TEXT,
                vc_joined TEXT,
                vc_earned INTEGER DEFAULT 0,
                chat_earned INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        await db.execute('''
            CREATE TABLE IF NOT EXISTS guild_settings (
                guild_id INTEGER PRIMARY KEY,
                prefix TEXT DEFAULT ".",
                chat_reward INTEGER DEFAULT 15,
                vc_reward INTEGER DEFAULT 8,
                mute_base_cost INTEGER DEFAULT 50000,
                mute_percent INTEGER DEFAULT 10,
                log_channel INTEGER,
                shop_channel INTEGER,
                welcome_bonus INTEGER DEFAULT 1000,
                setup_done INTEGER DEFAULT 0
            )
        ''')
        await db.execute('''
            CREATE TABLE IF NOT EXISTS shop_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id INTEGER,
                name TEXT,
                price INTEGER,
                description TEXT,
                role_id INTEGER,
                stock INTEGER DEFAULT -1,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        await db.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                guild_id INTEGER,
                type TEXT,
                amount INTEGER,
                description TEXT,
                timestamp TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        await db.execute('''
            CREATE TABLE IF NOT EXISTS user_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                guild_id INTEGER,
                item_id INTEGER,
                quantity INTEGER DEFAULT 1,
                purchased_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        await db.execute('''
            CREATE TABLE IF NOT EXISTS mutes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id INTEGER,
                target_id INTEGER,
                muter_id INTEGER,
                cost INTEGER,
                duration INTEGER,
                muted_at TEXT DEFAULT CURRENT_TIMESTAMP,
                expires_at TEXT
            )
        ''')
        await db.execute('''
            CREATE TABLE IF NOT EXISTS buffs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                guild_id INTEGER,
                buff_type TEXT,
                multiplier REAL,
                expires_at TEXT
            )
        ''')
        await db.commit()

async def get_user(user_id, guild_id):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT * FROM users WHERE user_id = ? AND guild_id = ?", (user_id, guild_id)
        ) as cursor:
            row = await cursor.fetchone()
            if not row:
                await db.execute(
                    "INSERT INTO users (user_id, guild_id, balance) VALUES (?, ?, ?)",
                    (user_id, guild_id, 1000)
                )
                await db.commit()
                return {"user_id": user_id, "guild_id": guild_id, "balance": 1000, "bank": 0, 
                        "total_won": 0, "total_lost": 0, "games_played": 0, "daily_streak": 0,
                        "last_daily": None, "last_work": None, "last_crime": None, "last_beg": None,
                        "chat_cooldown": None, "vc_joined": None, "vc_earned": 0, "chat_earned": 0}
            columns = [description[0] for description in cursor.description]
            return dict(zip(columns, row))

async def update_balance(user_id, guild_id, amount, transaction_type="update", description=""):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE users SET balance = balance + ? WHERE user_id = ? AND guild_id = ?",
            (amount, user_id, guild_id)
        )
        if transaction_type:
            await db.execute(
                "INSERT INTO transactions (user_id, guild_id, type, amount, description) VALUES (?, ?, ?, ?, ?)",
                (user_id, guild_id, transaction_type, amount, description)
            )
        await db.commit()

async def update_bank(user_id, guild_id, amount):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE users SET bank = bank + ? WHERE user_id = ? AND guild_id = ?",
            (amount, user_id, guild_id)
        )
        await db.commit()

async def get_guild_settings(guild_id):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT * FROM guild_settings WHERE guild_id = ?", (guild_id,)) as cursor:
            row = await cursor.fetchone()
            if not row:
                await db.execute(
                    "INSERT INTO guild_settings (guild_id) VALUES (?)", (guild_id,)
                )
                await db.commit()
                return {"guild_id": guild_id, "prefix": ".", "chat_reward": 15, "vc_reward": 8,
                        "mute_base_cost": 50000, "mute_percent": 10, "log_channel": None,
                        "shop_channel": None, "welcome_bonus": 1000, "setup_done": 0}
            columns = [description[0] for description in cursor.description]
            return dict(zip(columns, row))

async def update_guild_setting(guild_id, key, value):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(f"UPDATE guild_settings SET {key} = ? WHERE guild_id = ?", (value, guild_id))
        await db.commit()

async def get_leaderboard(guild_id, limit=10):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT user_id, balance + bank as total FROM users WHERE guild_id = ? ORDER BY total DESC LIMIT ?",
            (guild_id, limit)
        ) as cursor:
            rows = await cursor.fetchall()
            return rows

async def add_transaction(user_id, guild_id, type_, amount, description):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO transactions (user_id, guild_id, type, amount, description) VALUES (?, ?, ?, ?, ?)",
            (user_id, guild_id, type_, amount, description)
        )
        await db.commit()
