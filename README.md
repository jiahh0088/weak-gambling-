# 🎰 Premium Discord weak

A fully-featured, premium Discord gambling bot designed to boost server activity with voice & chat currency earning, refined casino games with button UIs, a banking system, shop with role sales, mute potions, and more.

## ✨ Features

- **💰 Activity-Based Earnings** — Users earn currency from both text chat and voice channels (fully customizable amounts)
- **🎰 Premium Casino Games** — Slots, Coinflip, Dice, Blackjack, Roulette with animated button UIs
- **🏦 Banking System** — Deposit/withdraw with 2% daily interest
- **🛒 Customizable Shop** — Sell roles, mute potions, and custom items
- **🧪 Mute Potions** — Buy timeouts for other users (50K base or 10% of target's balance)
- **⚙️ Auto-Setup** — Creates 4 default roles automatically on first setup
- **📊 Leaderboards & Profiles** — Track stats, streaks, and earnings
- **🎨 Premium UI** — Gold-themed embeds inspired by Brew Bot
- **🔧 Fully Customizable** — Prefix, rewards, mute costs, shop items all configurable via commands

## 🚀 Deployment to Railway

### 1. Create a Discord Bot
1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Click **New Application** → name it
3. Go to **Bot** tab → click **Add Bot**
4. Enable **Message Content Intent**, **Server Members Intent**, **Voice States Intent**
5. Copy your **Token** (keep it secret!)
6. Go to **OAuth2 → URL Generator**:
   - Scopes: `bot`, `applications.commands`
   - Bot Permissions: `Administrator` (or manually select: Send Messages, Embed Links, Attach Files, Read Message History, Manage Roles, Timeout Members, Connect, Speak)
   - Copy the URL and invite the bot to your server

### 2. Deploy to Railway
1. Fork or upload this repo to GitHub
2. Go to [Railway](https://railway.app) and create a new project
3. Select **Deploy from GitHub repo**
4. Choose your repo
5. Go to **Variables** and add:
   - `DISCORD_TOKEN` = your bot token
   - `OWNER_IDS` = your Discord user ID(s) comma-separated (e.g., `123456789,987654321`)
6. Railway will auto-detect `requirements.txt` and deploy
7. Done! The bot will come online

### 3. Local Development
```bash
# Clone the repo
git clone <repo-url>
cd weak

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env and add your DISCORD_TOKEN and OWNER_IDS

# Run the bot
python main.py
```

## 📋 Commands

### Economy
| Command | Description | Cooldown |
|---------|-------------|----------|
| `.balance [@user]` | Check wallet & bank | None |
| `.daily` | Claim daily reward (streaks!) | 24h |
| `.work` | Work for money | 1h |
| `.crime` | Risky money making | 2h |
| `.beg` | Beg for coins | 5m |
| `.pay @user <amount>` | Transfer money | None |
| `.profile [@user]` | Detailed stats | None |
| `.leaderboard` | Top 10 richest | None |

### Gambling
| Command | Description | Payout |
|---------|-------------|--------|
| `.coinflip <amount> [heads/tails]` | Flip a coin | 2x |
| `.dice <amount> [1-6]` | Roll dice | 5x |
| `.slots <amount>` | Slot machine | Up to 25x |
| `.blackjack <amount>` | Beat the dealer | 2x (2.5x for BJ) |
| `.roulette <amount> <type> <choice>` | Spin the wheel | Up to 35x |

### Banking
| Command | Description |
|---------|-------------|
| `.deposit <amount/all>` | Move to bank |
| `.withdraw <amount/all>` | Take from bank |
| `.bank [@user]` | Check bank balance |
| `.interest` | View interest info |

### Shop
| Command | Description |
|---------|-------------|
| `.shop` | Browse items |
| `.buy <item>` | Purchase item |
| `.inventory` | View your items |
| `.mute @user [seconds]` | Buy mute potion |

### Admin
| Command | Permission | Description |
|---------|------------|-------------|
| `.setup` | Admin | Auto-create 4 roles & configure |
| `.settings` | Admin | View current settings |
| `.setprefix <prefix>` | Admin | Change prefix |
| `.setreward <chat/vc> <amount>` | Admin | Customize earnings |
| `.setmutecost <base> <percent>` | Admin | Mute pricing |
| `.setwelcome <amount>` | Admin | New member bonus |
| `.addshopitem <name> <price> @role [stock] [desc]` | Manage Roles | Add role to shop |
| `.removeshopitem <name>` | Manage Roles | Remove from shop |

## ⚙️ Default Roles (Auto-Created)

| Role | Color | Price |
|------|-------|-------|
| High Roller | 🟡 Gold | 100K |
| VIP | 🟣 Purple | 50K |
| Gambler | 🔵 Blue | 25K |
| Rookie | 🟢 Green | 10K |

## 🎨 Customization

All settings are per-server and stored in SQLite:
- **Chat Reward**: Amount earned per message (default: 15)
- **VC Reward**: Amount earned per minute in voice (default: 8)
- **Mute Base Cost**: Starting price for mute potions (default: 50K)
- **Mute Percent**: Percentage of target's balance added (default: 10%)
- **Welcome Bonus**: Starting balance for new users (default: 1K)

## 🗂️ Project Structure

```
weak/
├── main.py              # Bot entry point
├── config.py            # Configuration & constants
├── requirements.txt     # Dependencies
├── railway.toml         # Railway deployment config
├── .env.example         # Environment template
├── cogs/
│   ├── economy.py       # Work, daily, balance, leaderboard
│   ├── games.py         # Slots, coinflip, dice, blackjack, roulette
│   ├── banking.py       # Deposit, withdraw, interest
│   ├── shop.py          # Shop, buy, mute potions
│   ├── setup.py         # Auto-setup, settings
│   └── help.py          # Premium help UI
└── utils/
    ├── database.py      # SQLite database handler
    └── embeds.py        # Premium embed builder
```

## 📜 License

MIT License — feel free to modify and deploy!

---

**Made with 💎 for Discord communities**
