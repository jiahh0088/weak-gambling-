import discord
from discord.ext import commands
from discord.ui import View, Button
import random
from datetime import datetime, timedelta
from config import *
from utils.database import get_user, update_balance, get_guild_settings, get_leaderboard
from utils.embeds import *

class Economy(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(aliases=["bal", "money", "credits"])
    async def balance(self, ctx, member: discord.Member = None):
        member = member or ctx.author
        user_data = await get_user(member.id, ctx.guild.id)
        total = user_data["balance"] + user_data["bank"]

        embed = economy_embed(
            f"{member.display_name}'s Wallet",
            f"**💎 Balance:** `{format_currency(user_data['balance'])}`
"
            f"**🏦 Bank:** `{format_currency(user_data['bank'])}`
"
            f"**📊 Total:** `{format_currency(total)}`

"
            f"**🎰 Games Played:** `{format_number(user_data['games_played'])}`
"
            f"**📈 Total Won:** `{format_currency(user_data['total_won'])}`
"
            f"**📉 Total Lost:** `{format_currency(user_data['total_lost'])}`
"
            f"**🔥 Daily Streak:** `{user_data['daily_streak']}x`"
        )
        embed.set_thumbnail(url=member.display_avatar.url)
        await ctx.send(embed=embed)

    @commands.command()
    @commands.cooldown(1, COOLDOWN_DAILY, commands.BucketType.user)
    async def daily(self, ctx):
        user_data = await get_user(ctx.author.id, ctx.guild.id)
        last_daily = user_data.get("last_daily")
        streak = user_data.get("daily_streak", 0)

        now = datetime.utcnow()
        if last_daily:
            last = datetime.fromisoformat(last_daily)
            if (now - last) < timedelta(days=2):
                streak = min(streak + 1, 30)
            else:
                streak = 1
        else:
            streak = 1

        base = 500 + (streak * 100)
        bonus = random.randint(50, 500)
        total = base + bonus

        await update_balance(ctx.author.id, ctx.guild.id, total, "daily", f"Daily reward - Streak {streak}x")
        async with aiosqlite.connect("data/economy.db") as db:
            await db.execute(
                "UPDATE users SET last_daily = ?, daily_streak = ? WHERE user_id = ? AND guild_id = ?",
                (now.isoformat(), streak, ctx.author.id, ctx.guild.id)
            )
            await db.commit()

        embed = success_embed(
            f"**💎 Daily Reward Claimed!**

"
            f"**Base:** `{format_currency(base)}`
"
            f"**Bonus:** `{format_currency(bonus)}`
"
            f"**Total:** `{format_currency(total)}`
"
            f"**🔥 Streak:** `{streak}x`"
        )
        embed.set_thumbnail(url=ctx.author.display_avatar.url)
        await ctx.send(embed=embed)

    @commands.command()
    @commands.cooldown(1, COOLDOWN_WORK, commands.BucketType.user)
    async def work(self, ctx):
        jobs = [
            ("You worked as a bartender", 200, 800),
            ("You delivered packages", 150, 600),
            ("You worked as a security guard", 300, 900),
            ("You helped build a website", 400, 1200),
            ("You worked as a chef", 250, 750),
            ("You drove for a rideshare", 180, 650),
            ("You worked as a tutor", 350, 1000),
            ("You worked as a mechanic", 300, 850)
        ]
        job, min_pay, max_pay = random.choice(jobs)
        amount = random.randint(min_pay, max_pay)

        await update_balance(ctx.author.id, ctx.guild.id, amount, "work", job)
        async with aiosqlite.connect("data/economy.db") as db:
            await db.execute(
                "UPDATE users SET last_work = ? WHERE user_id = ? AND guild_id = ?",
                (datetime.utcnow().isoformat(), ctx.author.id, ctx.guild.id)
            )
            await db.commit()

        embed = economy_embed(
            "💼 Work Complete!",
            f"{job} and earned **`{format_currency(amount)}`**!"
        )
        await ctx.send(embed=embed)

    @commands.command()
    @commands.cooldown(1, COOLDOWN_CRIME, commands.BucketType.user)
    async def crime(self, ctx):
        crimes = [
            ("You robbed a convenience store", 500, 2000, 0.6),
            ("You hacked an ATM", 1000, 3000, 0.5),
            ("You pickpocketed a tourist", 200, 800, 0.7),
            ("You sold stolen goods", 400, 1500, 0.65),
            ("You ran a scam online", 600, 2500, 0.55),
            ("You stole a car stereo", 300, 1200, 0.6)
        ]
        crime, min_pay, max_pay, success_rate = random.choice(crimes)

        if random.random() < success_rate:
            amount = random.randint(min_pay, max_pay)
            await update_balance(ctx.author.id, ctx.guild.id, amount, "crime", crime)
            embed = economy_embed(
                "🦹 Crime Successful!",
                f"{crime} and got away with **`{format_currency(amount)}`**!"
            )
        else:
            fine = random.randint(100, 500)
            user_data = await get_user(ctx.author.id, ctx.guild.id)
            if user_data["balance"] >= fine:
                await update_balance(ctx.author.id, ctx.guild.id, -fine, "crime_fine", "Got caught committing crime")
                embed = error_embed(
                    "🚔 Crime Failed!",
                    f"{crime} but got caught! You paid a fine of **`{format_currency(fine)}`**."
                )
            else:
                embed = error_embed(
                    "🚔 Crime Failed!",
                    f"{crime} but got caught! You couldn't pay the fine so you got off with a warning."
                )

        async with aiosqlite.connect("data/economy.db") as db:
            await db.execute(
                "UPDATE users SET last_crime = ? WHERE user_id = ? AND guild_id = ?",
                (datetime.utcnow().isoformat(), ctx.author.id, ctx.guild.id)
            )
            await db.commit()
        await ctx.send(embed=embed)

    @commands.command()
    @commands.cooldown(1, COOLDOWN_BEG, commands.BucketType.user)
    async def beg(self, ctx):
        outcomes = [
            ("A kind stranger gave you", 10, 100),
            ("You found", 5, 50),
            ("Someone dropped", 20, 200),
            ("You begged and received", 15, 150),
            ("A generous donor gave you", 50, 500)
        ]
        if random.random() < 0.7:
            text, min_amt, max_amt = random.choice(outcomes)
            amount = random.randint(min_amt, max_amt)
            await update_balance(ctx.author.id, ctx.guild.id, amount, "beg", text)
            embed = economy_embed(
                "🙏 Begging Result",
                f"{text} **`{format_currency(amount)}`**!"
            )
        else:
            embed = error_embed(
                "🙏 Begging Result",
                "Nobody wanted to give you anything. Try again later!"
            )
        await ctx.send(embed=embed)

    @commands.command(aliases=["lb", "top", "rich"])
    async def leaderboard(self, ctx):
        rows = await get_leaderboard(ctx.guild.id, 10)
        if not rows:
            await ctx.send(embed=error_embed("No users found on the leaderboard yet!"))
            return

        embed = premium_embed(
            title=f"🏆 {ctx.guild.name} Leaderboard",
            description="",
            color=EMBED_COLOR_PRIMARY
        )

        medals = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]
        for i, (user_id, total) in enumerate(rows):
            member = ctx.guild.get_member(user_id)
            name = member.display_name if member else f"User {user_id}"
            embed.description += f"{medals[i]} **{name}** — `{format_currency(total)}`
"

        embed.set_thumbnail(url=ctx.guild.icon.url if ctx.guild.icon else None)
        await ctx.send(embed=embed)

    @commands.command()
    async def pay(self, ctx, member: discord.Member, amount: int):
        if member.bot or member == ctx.author:
            await ctx.send(embed=error_embed("Invalid recipient!"))
            return
        if amount <= 0:
            await ctx.send(embed=error_embed("Amount must be positive!"))
            return

        user_data = await get_user(ctx.author.id, ctx.guild.id)
        if user_data["balance"] < amount:
            await ctx.send(embed=error_embed("You don't have enough balance!"))
            return

        await update_balance(ctx.author.id, ctx.guild.id, -amount, "transfer", f"Paid {member.display_name}")
        await update_balance(member.id, ctx.guild.id, amount, "transfer", f"Received from {ctx.author.display_name}")

        embed = success_embed(
            f"**💸 Transfer Complete!**

"
            f"{ctx.author.mention} sent **`{format_currency(amount)}`** to {member.mention}"
        )
        await ctx.send(embed=embed)

    @commands.command()
    async def profile(self, ctx, member: discord.Member = None):
        member = member or ctx.author
        user_data = await get_user(member.id, ctx.guild.id)

        embed = premium_embed(
            title=f"👤 {member.display_name}'s Profile",
            description=f"**Member since:** <t:{int(member.joined_at.timestamp())}:R>
"
                       f"**Account created:** <t:{int(member.created_at.timestamp())}:R>

"
                       f"**💎 Balance:** `{format_currency(user_data['balance'])}`
"
                       f"**🏦 Bank:** `{format_currency(user_data['bank'])}`
"
                       f"**🎰 Games:** `{format_number(user_data['games_played'])}`
"
                       f"**📈 Won:** `{format_currency(user_data['total_won'])}`
"
                       f"**📉 Lost:** `{format_currency(user_data['total_lost'])}`
"
                       f"**💬 Chat Earned:** `{format_currency(user_data['chat_earned'])}`
"
                       f"**🎙️ VC Earned:** `{format_currency(user_data['vc_earned'])}`
"
                       f"**🔥 Streak:** `{user_data['daily_streak']}x`",
            color=EMBED_COLOR_PURPLE
        )
        embed.set_thumbnail(url=member.display_avatar.url)
        await ctx.send(embed=embed)

async def setup(bot):
    await bot.add_cog(Economy(bot))
