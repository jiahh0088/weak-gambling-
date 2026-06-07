import discord
from discord.ext import commands
from discord.ui import View, Button, Modal, TextInput
import aiosqlite
from datetime import datetime, timedelta
from config import *
from utils.database import get_user, update_balance, get_guild_settings, update_guild_setting
from utils.embeds import *

class Shop(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    async def shop(self, ctx):
        settings = await get_guild_settings(ctx.guild.id)

        async with aiosqlite.connect("data/economy.db") as db:
            async with db.execute("SELECT * FROM shop_items WHERE guild_id = ?", (ctx.guild.id,)) as cursor:
                items = await cursor.fetchall()

        embed = shop_embed(
            f"🛒 {ctx.guild.name} Shop",
            "Browse and purchase items with your 💎 currency!

"
        )

        # Default items
        for key, item in SHOP_ITEMS.items():
            embed.description += f"**{item['emoji']} {item['name']}** — `{format_currency(item['price'])}`
{item['description']}

"

        # Custom shop items (roles)
        if items:
            embed.description += "**🎭 Custom Roles:**
"
            for item in items:
                role = ctx.guild.get_role(item[5]) if item[5] else None
                stock_text = f" (Stock: {item[6]})" if item[6] >= 0 else ""
                embed.description += f"**{item[2]}** — `{format_currency(item[3])}`{stock_text}
{item[4]}
"

        embed.set_thumbnail(url=ctx.guild.icon.url if ctx.guild.icon else None)
        await ctx.send(embed=embed)

    @commands.command()
    async def buy(self, ctx, *, item_name: str):
        user = await get_user(ctx.author.id, ctx.guild.id)

        # Check default items
        for key, item in SHOP_ITEMS.items():
            if item_name.lower() in [key.lower(), item["name"].lower()]:
                if user["balance"] < item["price"]:
                    await ctx.send(embed=error_embed(f"You need `{format_currency(item['price'])}` to buy this!"))
                    return

                await update_balance(ctx.author.id, ctx.guild.id, -item["price"], "shop_purchase", f"Bought {item['name']}")

                if key == "mute_potion":
                    async with aiosqlite.connect("data/economy.db") as db:
                        await db.execute(
                            "INSERT INTO user_items (user_id, guild_id, item_id, quantity) VALUES (?, ?, ?, 1) "
                            "ON CONFLICT(id) DO UPDATE SET quantity = quantity + 1",
                            (ctx.author.id, ctx.guild.id, key)
                        )
                        await db.commit()

                embed = success_embed(f"You purchased **{item['name']}** for `{format_currency(item['price'])}`!")
                await ctx.send(embed=embed)
                return

        # Check custom items (roles)
        async with aiosqlite.connect("data/economy.db") as db:
            async with db.execute(
                "SELECT * FROM shop_items WHERE guild_id = ? AND (LOWER(name) = ? OR LOWER(name) LIKE ?)",
                (ctx.guild.id, item_name.lower(), f"%{item_name.lower()}%")
            ) as cursor:
                item = await cursor.fetchone()

        if item:
            if user["balance"] < item[3]:
                await ctx.send(embed=error_embed(f"You need `{format_currency(item[3])}` to buy this!"))
                return

            role = ctx.guild.get_role(item[5])
            if not role:
                await ctx.send(embed=error_embed("This role no longer exists!"))
                return

            if role in ctx.author.roles:
                await ctx.send(embed=error_embed("You already have this role!"))
                return

            await update_balance(ctx.author.id, ctx.guild.id, -item[3], "shop_purchase", f"Bought role {role.name}")
            await ctx.author.add_roles(role)

            if item[6] > 0:
                async with aiosqlite.connect("data/economy.db") as db:
                    await db.execute("UPDATE shop_items SET stock = stock - 1 WHERE id = ?", (item[0],))
                    await db.commit()

            embed = success_embed(f"You purchased **{role.name}** for `{format_currency(item[3])}`!")
            await ctx.send(embed=embed)
            return

        await ctx.send(embed=error_embed("Item not found! Use `.shop` to see available items."))

    @commands.command()
    @commands.has_permissions(manage_roles=True)
    async def addshopitem(self, ctx, name: str, price: int, role: discord.Role, stock: int = -1, *, description: str = ""):
        if price <= 0:
            await ctx.send(embed=error_embed("Price must be positive!"))
            return

        async with aiosqlite.connect("data/economy.db") as db:
            await db.execute(
                "INSERT INTO shop_items (guild_id, name, price, description, role_id, stock) VALUES (?, ?, ?, ?, ?, ?)",
                (ctx.guild.id, name, price, description or f"Buy the {role.name} role!", role.id, stock)
            )
            await db.commit()

        embed = success_embed(f"Added **{name}** to the shop for `{format_currency(price)}`!")
        await ctx.send(embed=embed)

    @commands.command()
    @commands.has_permissions(manage_roles=True)
    async def removeshopitem(self, ctx, *, name: str):
        async with aiosqlite.connect("data/economy.db") as db:
            await db.execute(
                "DELETE FROM shop_items WHERE guild_id = ? AND LOWER(name) = ?",
                (ctx.guild.id, name.lower())
            )
            await db.commit()

        await ctx.send(embed=success_embed(f"Removed item from shop!"))

    @commands.command()
    async def inventory(self, ctx):
        async with aiosqlite.connect("data/economy.db") as db:
            async with db.execute(
                "SELECT * FROM user_items WHERE user_id = ? AND guild_id = ?",
                (ctx.author.id, ctx.guild.id)
            ) as cursor:
                items = await cursor.fetchall()

        if not items:
            await ctx.send(embed=info_embed("Your inventory is empty!"))
            return

        embed = premium_embed(
            f"🎒 {ctx.author.display_name}'s Inventory",
            "",
            color=EMBED_COLOR_PURPLE
        )
        for item in items:
            embed.description += f"**Item ID:** `{item[3]}` — **Qty:** `{item[4]}`
"
        await ctx.send(embed=embed)

    @commands.command()
    async def mute(self, ctx, member: discord.Member, duration: int = None):
        if member == ctx.author:
            await ctx.send(embed=error_embed("You can't mute yourself!"))
            return
        if member.bot:
            await ctx.send(embed=error_embed("You can't mute bots!"))
            return
        if member.top_role >= ctx.author.top_role and ctx.author != ctx.guild.owner:
            await ctx.send(embed=error_embed("You can only mute members with a lower role!"))
            return

        settings = await get_guild_settings(ctx.guild.id)
        user = await get_user(ctx.author.id, ctx.guild.id)

        base_cost = settings.get("mute_base_cost", DEFAULT_MUTE_BASE_COST)
        percent = settings.get("mute_percent", DEFAULT_MUTE_PERCENT)

        cost = max(base_cost, int(user["balance"] * (percent / 100)))

        if not duration:
            embed = info_embed(
                f"🧪 Mute Potion",
                f"Mute {member.mention} for a duration!

"
                f"**Cost:** `{format_currency(cost)}`
"
                f"**Your balance:** `{format_currency(user['balance'])}`

"
                f"Use `.mute @user <seconds>` to purchase (60s - 3600s)"
            )
            await ctx.send(embed=embed)
            return

        if duration < MIN_MUTE_DURATION or duration > MAX_MUTE_DURATION:
            await ctx.send(embed=error_embed(f"Duration must be between {MIN_MUTE_DURATION}s and {MAX_MUTE_DURATION}s!"))
            return

        if user["balance"] < cost:
            await ctx.send(embed=error_embed(f"You need `{format_currency(cost)}` to mute this user!"))
            return

        # Apply timeout
        try:
            await member.timeout(timedelta(seconds=duration), reason=f"Muted by {ctx.author.display_name} via weak")
            await update_balance(ctx.author.id, ctx.guild.id, -cost, "mute_purchase", f"Muted {member.display_name} for {duration}s")

            expires = datetime.utcnow() + timedelta(seconds=duration)
            async with aiosqlite.connect("data/economy.db") as db:
                await db.execute(
                    "INSERT INTO mutes (guild_id, target_id, muter_id, cost, duration, expires_at) VALUES (?, ?, ?, ?, ?, ?)",
                    (ctx.guild.id, member.id, ctx.author.id, cost, duration, expires.isoformat())
                )
                await db.commit()

            embed = success_embed(
                f"🧪 Mute Successful!

"
                f"{member.mention} has been muted for `{duration}s`
"
                f"**Cost:** `{format_currency(cost)}`"
            )
            await ctx.send(embed=embed)
        except discord.Forbidden:
            await ctx.send(embed=error_embed("I don't have permission to timeout this user!"))

    @commands.command()
    @commands.has_permissions(manage_guild=True)
    async def setmutecost(self, ctx, base: int = None, percent: int = None):
        if base is not None:
            await update_guild_setting(ctx.guild.id, "mute_base_cost", base)
        if percent is not None:
            await update_guild_setting(ctx.guild.id, "mute_percent", percent)

        settings = await get_guild_settings(ctx.guild.id)
        embed = success_embed(
            f"🧪 Mute Cost Settings Updated!

"
            f"**Base Cost:** `{format_currency(settings['mute_base_cost'])}`
"
            f"**Percent:** `{settings['mute_percent']}%` of user's balance"
        )
        await ctx.send(embed=embed)

async def setup(bot):
    await bot.add_cog(Shop(bot))
