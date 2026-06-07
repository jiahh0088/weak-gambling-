import discord
from discord.ext import commands
from config import *
from utils.database import get_user, update_balance, update_bank, add_transaction
from utils.embeds import *

class Banking(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(aliases=["dep"])
    async def deposit(self, ctx, amount: str):
        user = await get_user(ctx.author.id, ctx.guild.id)

        if amount.lower() == "all":
            amount = user["balance"]
        else:
            try:
                amount = int(amount)
            except:
                await ctx.send(embed=error_embed("Invalid amount! Use a number or `all`"))
                return

        if amount <= 0:
            await ctx.send(embed=error_embed("Amount must be positive!"))
            return
        if user["balance"] < amount:
            await ctx.send(embed=error_embed("You don't have enough balance!"))
            return

        await update_balance(ctx.author.id, ctx.guild.id, -amount, "bank_deposit", f"Deposited {amount}")
        await update_bank(ctx.author.id, ctx.guild.id, amount)

        embed = bank_embed(
            "🏦 Deposit Successful",
            f"**Deposited:** `{format_currency(amount)}`
"
            f"**New Balance:** `{format_currency(user['balance'] - amount)}`
"
            f"**Bank:** `{format_currency(user['bank'] + amount)}`"
        )
        await ctx.send(embed=embed)

    @commands.command(aliases=["with", "withdraw"])
    async def withdraw(self, ctx, amount: str):
        user = await get_user(ctx.author.id, ctx.guild.id)

        if amount.lower() == "all":
            amount = user["bank"]
        else:
            try:
                amount = int(amount)
            except:
                await ctx.send(embed=error_embed("Invalid amount! Use a number or `all`"))
                return

        if amount <= 0:
            await ctx.send(embed=error_embed("Amount must be positive!"))
            return
        if user["bank"] < amount:
            await ctx.send(embed=error_embed("You don't have enough in your bank!"))
            return

        await update_balance(ctx.author.id, ctx.guild.id, amount, "bank_withdraw", f"Withdrew {amount}")
        await update_bank(ctx.author.id, ctx.guild.id, -amount)

        embed = bank_embed(
            "🏦 Withdrawal Successful",
            f"**Withdrew:** `{format_currency(amount)}`
"
            f"**New Balance:** `{format_currency(user['balance'] + amount)}`
"
            f"**Bank:** `{format_currency(user['bank'] - amount)}`"
        )
        await ctx.send(embed=embed)

    @commands.command()
    async def interest(self, ctx):
        user = await get_user(ctx.author.id, ctx.guild.id)
        interest = min(int(user["bank"] * BANK_INTEREST_RATE), BANK_INTEREST_MAX)

        embed = bank_embed(
            "📈 Bank Interest",
            f"**Current Bank:** `{format_currency(user['bank'])}`
"
            f"**Interest Rate:** `{BANK_INTEREST_RATE * 100}%`
"
            f"**Daily Interest:** `{format_currency(interest)}`
"
            f"**Max Interest:** `{format_currency(BANK_INTEREST_MAX)}`

"
            f"Interest is applied automatically every 24 hours!"
        )
        await ctx.send(embed=embed)

    @commands.command()
    async def bank(self, ctx, member: discord.Member = None):
        member = member or ctx.author
        user = await get_user(member.id, ctx.guild.id)
        total = user["balance"] + user["bank"]

        embed = bank_embed(
            f"🏦 {member.display_name}'s Bank",
            f"**💎 Wallet:** `{format_currency(user['balance'])}`
"
            f"**🏦 Bank:** `{format_currency(user['bank'])}`
"
            f"**📊 Total:** `{format_currency(total)}`

"
            f"**Interest Rate:** `{BANK_INTEREST_RATE * 100}%`
"
            f"**Protection:** Bank balance is safe from theft!"
        )
        embed.set_thumbnail(url=member.display_avatar.url)
        await ctx.send(embed=embed)

async def setup(bot):
    await bot.add_cog(Banking(bot))
