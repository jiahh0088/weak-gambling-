import discord
from discord.ext import commands
from discord.ui import View, Button, Select
import random
import asyncio
from config import *
from utils.database import get_user, update_balance
from utils.embeds import *

class Games(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.active_games = {}

    def check_balance(self, user_id, guild_id, amount):
        async def _check():
            user = await get_user(user_id, guild_id)
            return user["balance"] >= amount
        return _check

    @commands.command(aliases=["cf"])
    async def coinflip(self, ctx, amount: int, choice: str = None):
        if amount < GAME_DEFAULTS["coinflip"]["min"] or amount > GAME_DEFAULTS["coinflip"]["max"]:
            await ctx.send(embed=error_embed(f"Bet must be between `{GAME_DEFAULTS['coinflip']['min']}` and `{GAME_DEFAULTS['coinflip']['max']}`"))
            return

        user = await get_user(ctx.author.id, ctx.guild.id)
        if user["balance"] < amount:
            await ctx.send(embed=error_embed("Insufficient balance!"))
            return

        if not choice:
            view = CoinflipView(ctx, amount)
            embed = game_embed(
                "Coinflip",
                f"**Bet:** `{format_currency(amount)}`

Choose **Heads** or **Tails**!"
            )
            await ctx.send(embed=embed, view=view)
            return

        choice = choice.lower()
        if choice not in ["heads", "tails", "h", "t"]:
            await ctx.send(embed=error_embed("Choose `heads` or `tails`!"))
            return

        await self._play_coinflip(ctx, amount, choice)

    async def _play_coinflip(self, ctx, amount, choice):
        choice = "heads" if choice in ["heads", "h"] else "tails"
        result = random.choice(["heads", "tails"])
        won = choice == result

        await update_balance(ctx.author.id, ctx.guild.id, -amount, "game_bet", "Coinflip bet")

        if won:
            winnings = amount * 2
            await update_balance(ctx.author.id, ctx.guild.id, winnings, "game_win", "Coinflip win")
            async with aiosqlite.connect("data/economy.db") as db:
                await db.execute("UPDATE users SET total_won = total_won + ?, games_played = games_played + 1 WHERE user_id = ? AND guild_id = ?",
                    (winnings - amount, ctx.author.id, ctx.guild.id))
                await db.commit()
            embed = game_embed(
                "🪙 Coinflip - WIN!",
                f"**Result:** `{result.upper()}`
"
                f"**You chose:** `{choice.upper()}`

"
                f"✅ **You won!**
"
                f"**Payout:** `{format_currency(winnings)}`"
            )
            embed.color = EMBED_COLOR_SUCCESS
        else:
            async with aiosqlite.connect("data/economy.db") as db:
                await db.execute("UPDATE users SET total_lost = total_lost + ?, games_played = games_played + 1 WHERE user_id = ? AND guild_id = ?",
                    (amount, ctx.author.id, ctx.guild.id))
                await db.commit()
            embed = game_embed(
                "🪙 Coinflip - LOSS",
                f"**Result:** `{result.upper()}`
"
                f"**You chose:** `{choice.upper()}`

"
                f"❌ **You lost!**
"
                f"**Lost:** `{format_currency(amount)}`"
            )
            embed.color = EMBED_COLOR_ERROR

        await ctx.send(embed=embed)

    @commands.command()
    async def dice(self, ctx, amount: int, number: int = None):
        if amount < GAME_DEFAULTS["dice"]["min"] or amount > GAME_DEFAULTS["dice"]["max"]:
            await ctx.send(embed=error_embed(f"Bet must be between `{GAME_DEFAULTS['dice']['min']}` and `{GAME_DEFAULTS['dice']['max']}`"))
            return

        user = await get_user(ctx.author.id, ctx.guild.id)
        if user["balance"] < amount:
            await ctx.send(embed=error_embed("Insufficient balance!"))
            return

        if not number or number < 1 or number > 6:
            view = DiceView(ctx, amount)
            embed = game_embed(
                "🎲 Dice Roll",
                f"**Bet:** `{format_currency(amount)}`

Pick a number (1-6)!"
            )
            await ctx.send(embed=embed, view=view)
            return

        await self._play_dice(ctx, amount, number)

    async def _play_dice(self, ctx, amount, number):
        roll = random.randint(1, 6)
        won = roll == number

        await update_balance(ctx.author.id, ctx.guild.id, -amount, "game_bet", "Dice bet")

        if won:
            winnings = amount * 5
            await update_balance(ctx.author.id, ctx.guild.id, winnings, "game_win", "Dice win")
            async with aiosqlite.connect("data/economy.db") as db:
                await db.execute("UPDATE users SET total_won = total_won + ?, games_played = games_played + 1 WHERE user_id = ? AND guild_id = ?",
                    (winnings - amount, ctx.author.id, ctx.guild.id))
                await db.commit()
            embed = game_embed(
                "🎲 Dice - WIN!",
                f"**Rolled:** `{roll}`
"
                f"**Your pick:** `{number}`

"
                f"✅ **JACKPOT! 5x Payout!**
"
                f"**Payout:** `{format_currency(winnings)}`"
            )
            embed.color = EMBED_COLOR_SUCCESS
        else:
            async with aiosqlite.connect("data/economy.db") as db:
                await db.execute("UPDATE users SET total_lost = total_lost + ?, games_played = games_played + 1 WHERE user_id = ? AND guild_id = ?",
                    (amount, ctx.author.id, ctx.guild.id))
                await db.commit()
            embed = game_embed(
                "🎲 Dice - LOSS",
                f"**Rolled:** `{roll}`
"
                f"**Your pick:** `{number}`

"
                f"❌ **You lost!**
"
                f"**Lost:** `{format_currency(amount)}`"
            )
            embed.color = EMBED_COLOR_ERROR

        await ctx.send(embed=embed)

    @commands.command()
    async def slots(self, ctx, amount: int = None):
        if not amount:
            embed = game_embed(
                "🎰 Slots",
                "**How to play:**
"
                "`.slots <amount>` to spin!

"
                "**Payouts:**
"
                "🍒🍒🍒 = 2x | 🍋🍋🍋 = 3x | 🍇🍇🍇 = 4x
"
                "🔔🔔🔔 = 5x | 💎💎💎 = 10x | 🎰🎰🎰 = JACKPOT 25x"
            )
            await ctx.send(embed=embed)
            return

        if amount < GAME_DEFAULTS["slots"]["min"] or amount > GAME_DEFAULTS["slots"]["max"]:
            await ctx.send(embed=error_embed(f"Bet must be between `{GAME_DEFAULTS['slots']['min']}` and `{GAME_DEFAULTS['slots']['max']}`"))
            return

        user = await get_user(ctx.author.id, ctx.guild.id)
        if user["balance"] < amount:
            await ctx.send(embed=error_embed("Insufficient balance!"))
            return

        symbols = ["🍒", "🍋", "🍇", "🔔", "💎", "🎰", "7️⃣"]
        weights = [25, 20, 18, 15, 12, 8, 2]

        await update_balance(ctx.author.id, ctx.guild.id, -amount, "game_bet", "Slots bet")

        msg = await ctx.send(embed=game_embed("🎰 Slots", "**Spinning...** 🎰"))

        for _ in range(3):
            await asyncio.sleep(0.5)
            temp = [random.choices(symbols, weights=weights)[0] for _ in range(3)]
            await msg.edit(embed=game_embed("🎰 Slots", f"**{' | '.join(temp)}**"))

        result = [random.choices(symbols, weights=weights)[0] for _ in range(3)]

        payouts = {"🍒": 2, "🍋": 3, "🍇": 4, "🔔": 5, "💎": 10, "🎰": 25, "7️⃣": 50}

        if result[0] == result[1] == result[2]:
            multiplier = payouts.get(result[0], 2)
            winnings = amount * multiplier
            await update_balance(ctx.author.id, ctx.guild.id, winnings, "game_win", f"Slots win {multiplier}x")
            async with aiosqlite.connect("data/economy.db") as db:
                await db.execute("UPDATE users SET total_won = total_won + ?, games_played = games_played + 1 WHERE user_id = ? AND guild_id = ?",
                    (winnings - amount, ctx.author.id, ctx.guild.id))
                await db.commit()
            embed = game_embed(
                "🎰 SLOTS JACKPOT!",
                f"**{' | '.join(result)}**

"
                f"✅ **{multiplier}x WIN!**
"
                f"**Payout:** `{format_currency(winnings)}`"
            )
            embed.color = EMBED_COLOR_SUCCESS
        else:
            async with aiosqlite.connect("data/economy.db") as db:
                await db.execute("UPDATE users SET total_lost = total_lost + ?, games_played = games_played + 1 WHERE user_id = ? AND guild_id = ?",
                    (amount, ctx.author.id, ctx.guild.id))
                await db.commit()
            embed = game_embed(
                "🎰 Slots",
                f"**{' | '.join(result)}**

"
                f"❌ **No match!**
"
                f"**Lost:** `{format_currency(amount)}`"
            )
            embed.color = EMBED_COLOR_ERROR

        await msg.edit(embed=embed)

    @commands.command(aliases=["bj"])
    async def blackjack(self, ctx, amount: int = None):
        if not amount:
            embed = game_embed(
                "🃏 Blackjack",
                "**How to play:**
"
                "`.blackjack <amount>` to start!

"
                "**Rules:**
"
                "• Get closer to 21 than the dealer
"
                "• Hit to draw, Stand to stop
"
                "• Blackjack pays 2.5x
"
                "• Dealer stands on 17+"
            )
            await ctx.send(embed=embed)
            return

        if amount < GAME_DEFAULTS["blackjack"]["min"] or amount > GAME_DEFAULTS["blackjack"]["max"]:
            await ctx.send(embed=error_embed(f"Bet must be between `{GAME_DEFAULTS['blackjack']['min']}` and `{GAME_DEFAULTS['blackjack']['max']}`"))
            return

        user = await get_user(ctx.author.id, ctx.guild.id)
        if user["balance"] < amount:
            await ctx.send(embed=error_embed("Insufficient balance!"))
            return

        game = BlackjackGame(ctx, amount)
        self.active_games[ctx.author.id] = game
        await game.start()

    @commands.command()
    async def roulette(self, ctx, amount: int = None, bet_type: str = None, choice: str = None):
        if not amount:
            embed = game_embed(
                "🎡 Roulette",
                "**How to play:**
"
                "`.roulette <amount> <type> <choice>`

"
                "**Bet Types:**
"
                "• `red` / `black` — 2x payout
"
                "• `even` / `odd` — 2x payout
"
                "• `high` (19-36) / `low` (1-18) — 2x payout
"
                "• `number` — 35x payout (pick 0-36)"
            )
            await ctx.send(embed=embed)
            return

        if amount < GAME_DEFAULTS["roulette"]["min"] or amount > GAME_DEFAULTS["roulette"]["max"]:
            await ctx.send(embed=error_embed(f"Bet must be between `{GAME_DEFAULTS['roulette']['min']}` and `{GAME_DEFAULTS['roulette']['max']}`"))
            return

        user = await get_user(ctx.author.id, ctx.guild.id)
        if user["balance"] < amount:
            await ctx.send(embed=error_embed("Insufficient balance!"))
            return

        if not bet_type or not choice:
            view = RouletteView(ctx, amount)
            embed = game_embed(
                "🎡 Roulette",
                f"**Bet:** `{format_currency(amount)}`

Choose your bet type!"
            )
            await ctx.send(embed=embed, view=view)
            return

        await self._play_roulette(ctx, amount, bet_type, choice)

    async def _play_roulette(self, ctx, amount, bet_type, choice):
        number = random.randint(0, 36)
        colors = {0: "green"}
        for i in range(1, 37):
            colors[i] = "red" if i in [1,3,5,7,9,12,14,16,18,19,21,23,25,27,30,32,34,36] else "black"

        won = False
        multiplier = 0

        if bet_type == "number":
            try:
                num = int(choice)
                if num == number:
                    won = True
                    multiplier = 35
            except:
                pass
        elif bet_type == "red" and colors[number] == "red":
            won = True
            multiplier = 2
        elif bet_type == "black" and colors[number] == "black":
            won = True
            multiplier = 2
        elif bet_type == "even" and number != 0 and number % 2 == 0:
            won = True
            multiplier = 2
        elif bet_type == "odd" and number % 2 == 1:
            won = True
            multiplier = 2
        elif bet_type == "high" and 19 <= number <= 36:
            won = True
            multiplier = 2
        elif bet_type == "low" and 1 <= number <= 18:
            won = True
            multiplier = 2

        await update_balance(ctx.author.id, ctx.guild.id, -amount, "game_bet", "Roulette bet")

        color_emoji = {"red": "🔴", "black": "⚫", "green": "🟢"}

        if won:
            winnings = amount * multiplier
            await update_balance(ctx.author.id, ctx.guild.id, winnings, "game_win", f"Roulette win {multiplier}x")
            async with aiosqlite.connect("data/economy.db") as db:
                await db.execute("UPDATE users SET total_won = total_won + ?, games_played = games_played + 1 WHERE user_id = ? AND guild_id = ?",
                    (winnings - amount, ctx.author.id, ctx.guild.id))
                await db.commit()
            embed = game_embed(
                "🎡 Roulette - WIN!",
                f"**Ball landed on:** {color_emoji[colors[number]]} **{number}**
"
                f"**Your bet:** `{bet_type} {choice}`

"
                f"✅ **{multiplier}x WIN!**
"
                f"**Payout:** `{format_currency(winnings)}`"
            )
            embed.color = EMBED_COLOR_SUCCESS
        else:
            async with aiosqlite.connect("data/economy.db") as db:
                await db.execute("UPDATE users SET total_lost = total_lost + ?, games_played = games_played + 1 WHERE user_id = ? AND guild_id = ?",
                    (amount, ctx.author.id, ctx.guild.id))
                await db.commit()
            embed = game_embed(
                "🎡 Roulette - LOSS",
                f"**Ball landed on:** {color_emoji[colors[number]]} **{number}**
"
                f"**Your bet:** `{bet_type} {choice}`

"
                f"❌ **You lost!**
"
                f"**Lost:** `{format_currency(amount)}`"
            )
            embed.color = EMBED_COLOR_ERROR

        await ctx.send(embed=embed)

class CoinflipView(View):
    def __init__(self, ctx, amount):
        super().__init__(timeout=30)
        self.ctx = ctx
        self.amount = amount

    @discord.ui.button(label="Heads", style=discord.ButtonStyle.primary, emoji="🪙")
    async def heads(self, interaction: discord.Interaction, button: Button):
        if interaction.user != self.ctx.author:
            await interaction.response.send_message("This isn't your game!", ephemeral=True)
            return
        await interaction.response.defer()
        self.stop()
        cog = self.ctx.bot.get_cog("Games")
        await cog._play_coinflip(self.ctx, self.amount, "heads")

    @discord.ui.button(label="Tails", style=discord.ButtonStyle.primary, emoji="🪙")
    async def tails(self, interaction: discord.Interaction, button: Button):
        if interaction.user != self.ctx.author:
            await interaction.response.send_message("This isn't your game!", ephemeral=True)
            return
        await interaction.response.defer()
        self.stop()
        cog = self.ctx.bot.get_cog("Games")
        await cog._play_coinflip(self.ctx, self.amount, "tails")

class DiceView(View):
    def __init__(self, ctx, amount):
        super().__init__(timeout=30)
        self.ctx = ctx
        self.amount = amount
        for i in range(1, 7):
            btn = Button(label=str(i), style=discord.ButtonStyle.primary, emoji="🎲")
            btn.callback = self.make_callback(i)
            self.add_item(btn)

    def make_callback(self, number):
        async def callback(interaction: discord.Interaction):
            if interaction.user != self.ctx.author:
                await interaction.response.send_message("This isn't your game!", ephemeral=True)
                return
            await interaction.response.defer()
            self.stop()
            cog = self.ctx.bot.get_cog("Games")
            await cog._play_dice(self.ctx, self.amount, number)
        return callback

class RouletteView(View):
    def __init__(self, ctx, amount):
        super().__init__(timeout=30)
        self.ctx = ctx
        self.amount = amount

    @discord.ui.button(label="Red", style=discord.ButtonStyle.danger, emoji="🔴")
    async def red(self, interaction: discord.Interaction, button: Button):
        await self._play(interaction, "red", "red")

    @discord.ui.button(label="Black", style=discord.ButtonStyle.secondary, emoji="⚫")
    async def black(self, interaction: discord.Interaction, button: Button):
        await self._play(interaction, "black", "black")

    @discord.ui.button(label="Even", style=discord.ButtonStyle.primary, emoji="2️⃣")
    async def even(self, interaction: discord.Interaction, button: Button):
        await self._play(interaction, "even", "even")

    @discord.ui.button(label="Odd", style=discord.ButtonStyle.primary, emoji="1️⃣")
    async def odd(self, interaction: discord.Interaction, button: Button):
        await self._play(interaction, "odd", "odd")

    @discord.ui.button(label="High", style=discord.ButtonStyle.success, emoji="⬆️")
    async def high(self, interaction: discord.Interaction, button: Button):
        await self._play(interaction, "high", "high")

    @discord.ui.button(label="Low", style=discord.ButtonStyle.success, emoji="⬇️")
    async def low(self, interaction: discord.Interaction, button: Button):
        await self._play(interaction, "low", "low")

    async def _play(self, interaction, bet_type, choice):
        if interaction.user != self.ctx.author:
            await interaction.response.send_message("This isn't your game!", ephemeral=True)
            return
        await interaction.response.defer()
        self.stop()
        cog = self.ctx.bot.get_cog("Games")
        await cog._play_roulette(self.ctx, self.amount, bet_type, choice)

class BlackjackGame:
    def __init__(self, ctx, amount):
        self.ctx = ctx
        self.amount = amount
        self.deck = []
        self.player_hand = []
        self.dealer_hand = []
        self.message = None
        self.view = None

    def create_deck(self):
        suits = ["♠️", "♥️", "♦️", "♣️"]
        ranks = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
        self.deck = [(r, s) for s in suits for r in ranks]
        random.shuffle(self.deck)

    def draw(self):
        return self.deck.pop()

    def hand_value(self, hand):
        value = 0
        aces = 0
        for rank, _ in hand:
            if rank in ["J", "Q", "K"]:
                value += 10
            elif rank == "A":
                value += 11
                aces += 1
            else:
                value += int(rank)
        while value > 21 and aces:
            value -= 10
            aces -= 1
        return value

    def format_hand(self, hand, hide=False):
        if hide:
            return f"{hand[0][0]}{hand[0][1]} | ??"
        return " | ".join([f"{r}{s}" for r, s in hand])

    async def start(self):
        self.create_deck()
        self.player_hand = [self.draw(), self.draw()]
        self.dealer_hand = [self.draw(), self.draw()]

        await update_balance(self.ctx.author.id, self.ctx.guild.id, -self.amount, "game_bet", "Blackjack bet")

        self.view = BlackjackView(self)
        await self.update_message()

    async def update_message(self):
        p_val = self.hand_value(self.player_hand)
        d_val = self.hand_value(self.dealer_hand)

        embed = game_embed(
            "🃏 Blackjack",
            f"**Your hand:** {self.format_hand(self.player_hand)} = `{p_val}`
"
            f"**Dealer hand:** {self.format_hand(self.dealer_hand, hide=True)}

"
            f"**Bet:** `{format_currency(self.amount)}`"
        )

        if self.message:
            await self.message.edit(embed=embed, view=self.view)
        else:
            self.message = await self.ctx.send(embed=embed, view=self.view)

    async def hit(self):
        self.player_hand.append(self.draw())
        p_val = self.hand_value(self.player_hand)

        if p_val > 21:
            await self.end(False)
        elif p_val == 21:
            await self.stand()
        else:
            await self.update_message()

    async def stand(self):
        while self.hand_value(self.dealer_hand) < 17:
            self.dealer_hand.append(self.draw())

        p_val = self.hand_value(self.player_hand)
        d_val = self.hand_value(self.dealer_hand)

        won = False
        blackjack = False

        if p_val > 21:
            won = False
        elif d_val > 21:
            won = True
        elif p_val > d_val:
            won = True
        elif p_val == d_val:
            won = None
        else:
            won = False

        if len(self.player_hand) == 2 and p_val == 21:
            blackjack = True

        await self.end(won, blackjack)

    async def end(self, won, blackjack=False):
        p_val = self.hand_value(self.player_hand)
        d_val = self.hand_value(self.dealer_hand)

        self.view.clear_items()

        if won is True:
            if blackjack:
                winnings = int(self.amount * 2.5)
            else:
                winnings = self.amount * 2
            await update_balance(self.ctx.author.id, self.ctx.guild.id, winnings, "game_win", "Blackjack win")
            async with aiosqlite.connect("data/economy.db") as db:
                await db.execute("UPDATE users SET total_won = total_won + ?, games_played = games_played + 1 WHERE user_id = ? AND guild_id = ?",
                    (winnings - self.amount, self.ctx.author.id, self.ctx.guild.id))
                await db.commit()
            embed = game_embed(
                "🃏 Blackjack - WIN!",
                f"**Your hand:** {self.format_hand(self.player_hand)} = `{p_val}`
"
                f"**Dealer hand:** {self.format_hand(self.dealer_hand)} = `{d_val}`

"
                f"✅ **{'BLACKJACK! ' if blackjack else ''}You win!**
"
                f"**Payout:** `{format_currency(winnings)}`"
            )
            embed.color = EMBED_COLOR_SUCCESS
        elif won is None:
            await update_balance(self.ctx.author.id, self.ctx.guild.id, self.amount, "game_draw", "Blackjack push")
            embed = game_embed(
                "🃏 Blackjack - PUSH",
                f"**Your hand:** {self.format_hand(self.player_hand)} = `{p_val}`
"
                f"**Dealer hand:** {self.format_hand(self.dealer_hand)} = `{d_val}`

"
                f"🤝 **Push! Bet returned.**"
            )
            embed.color = EMBED_COLOR_WARNING
        else:
            async with aiosqlite.connect("data/economy.db") as db:
                await db.execute("UPDATE users SET total_lost = total_lost + ?, games_played = games_played + 1 WHERE user_id = ? AND guild_id = ?",
                    (self.amount, self.ctx.author.id, self.ctx.guild.id))
                await db.commit()
            embed = game_embed(
                "🃏 Blackjack - LOSS",
                f"**Your hand:** {self.format_hand(self.player_hand)} = `{p_val}`
"
                f"**Dealer hand:** {self.format_hand(self.dealer_hand)} = `{d_val}`

"
                f"❌ **You lost!**
"
                f"**Lost:** `{format_currency(self.amount)}`"
            )
            embed.color = EMBED_COLOR_ERROR

        await self.message.edit(embed=embed, view=self.view)
        if self.ctx.author.id in self.ctx.bot.get_cog("Games").active_games:
            del self.ctx.bot.get_cog("Games").active_games[self.ctx.author.id]

class BlackjackView(View):
    def __init__(self, game):
        super().__init__(timeout=60)
        self.game = game

    @discord.ui.button(label="Hit", style=discord.ButtonStyle.primary, emoji="👊")
    async def hit(self, interaction: discord.Interaction, button: Button):
        if interaction.user != self.game.ctx.author:
            await interaction.response.send_message("This isn't your game!", ephemeral=True)
            return
        await interaction.response.defer()
        await self.game.hit()

    @discord.ui.button(label="Stand", style=discord.ButtonStyle.danger, emoji="🛑")
    async def stand(self, interaction: discord.Interaction, button: Button):
        if interaction.user != self.game.ctx.author:
            await interaction.response.send_message("This isn't your game!", ephemeral=True)
            return
        await interaction.response.defer()
        await self.game.stand()

async def setup(bot):
    await bot.add_cog(Games(bot))
