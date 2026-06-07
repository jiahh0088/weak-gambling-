import discord
from discord.ext import commands
from discord.ui import View, Button
from config import *
from utils.database import get_guild_settings, update_guild_setting
from utils.embeds import *

class Setup(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def setup(self, ctx):
        settings = await get_guild_settings(ctx.guild.id)
        if settings.get("setup_done"):
            await ctx.send(embed=warning_embed("Server is already set up! Use `.settings` to customize."))
            return

        embed = premium_embed(
            title="⚙️ Server Setup",
            description="Setting up your gambling bot... This will create 4 default roles and configure the server.",
            color=EMBED_COLOR_INFO
        )
        msg = await ctx.send(embed=embed)

        created_roles = []
        for role_data in DEFAULT_ROLES:
            try:
                role = await ctx.guild.create_role(
                    name=role_data["name"],
                    color=discord.Color(role_data["color"]),
                    reason="weak Auto-Setup"
                )
                created_roles.append((role_data["name"], role.id, role_data["price"]))

                # Add to shop
                import aiosqlite
                async with aiosqlite.connect("data/economy.db") as db:
                    await db.execute(
                        "INSERT INTO shop_items (guild_id, name, price, description, role_id, stock) VALUES (?, ?, ?, ?, ?, ?)",
                        (ctx.guild.id, role_data["name"], role_data["price"], f"Buy the {role_data['name']} role!", role.id, -1)
                    )
                    await db.commit()
            except discord.Forbidden:
                await ctx.send(embed=error_embed(f"I don't have permission to create roles! Please give me 'Manage Roles' permission."))
                return
            except Exception as e:
                print(f"Role creation error: {e}")
                continue

        await update_guild_setting(ctx.guild.id, "setup_done", 1)

        embed = success_embed(
            f"✅ Setup Complete!

"
            f"**Created Roles:**
" +
            "
".join([f"• **{name}** — `{format_currency(price)}`" for name, _, price in created_roles]) +
            f"

**Default Settings:**
"
            f"• Chat reward: `{DEFAULT_CHAT_REWARD}` 💎/msg
"
            f"• VC reward: `{DEFAULT_VC_REWARD_PER_MIN}` 💎/min
"
            f"• Mute base cost: `{format_currency(DEFAULT_MUTE_BASE_COST)}`
"
            f"• Mute percent: `{DEFAULT_MUTE_PERCENT}%`

"
            f"Use `.settings` to customize these values!"
        )
        await msg.edit(embed=embed)

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def settings(self, ctx):
        settings = await get_guild_settings(ctx.guild.id)

        embed = premium_embed(
            title="⚙️ Server Settings",
            description=f"**Prefix:** `{settings['prefix']}`
"
                       f"**Chat Reward:** `{settings['chat_reward']}` 💎
"
                       f"**VC Reward:** `{settings['vc_reward']}` 💎/min
"
                       f"**Mute Base Cost:** `{format_currency(settings['mute_base_cost'])}`
"
                       f"**Mute Percent:** `{settings['mute_percent']}%`
"
                       f"**Welcome Bonus:** `{format_currency(settings['welcome_bonus'])}`

"
                       f"**Commands to customize:**
"
                       f"`.setprefix <prefix>`
"
                       f"`.setreward <chat|vc> <amount>`
"
                       f"`.setmutecost <base> <percent>`
"
                       f"`.setwelcome <amount>`",
            color=EMBED_COLOR_INFO
        )
        await ctx.send(embed=embed)

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def setprefix(self, ctx, prefix: str):
        if len(prefix) > 5:
            await ctx.send(embed=error_embed("Prefix must be 5 characters or less!"))
            return
        await update_guild_setting(ctx.guild.id, "prefix", prefix)
        await ctx.send(embed=success_embed(f"Prefix updated to `{prefix}`"))

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def setreward(self, ctx, type_: str, amount: int):
        if type_.lower() not in ["chat", "vc"]:
            await ctx.send(embed=error_embed("Type must be `chat` or `vc`!"))
            return
        if amount < 1 or amount > 1000:
            await ctx.send(embed=error_embed("Amount must be between 1 and 1000!"))
            return

        key = "chat_reward" if type_.lower() == "chat" else "vc_reward"
        await update_guild_setting(ctx.guild.id, key, amount)
        await ctx.send(embed=success_embed(f"{type_.title()} reward set to `{amount}` 💎!"))

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def setwelcome(self, ctx, amount: int):
        if amount < 0 or amount > 10000:
            await ctx.send(embed=error_embed("Amount must be between 0 and 10000!"))
            return
        await update_guild_setting(ctx.guild.id, "welcome_bonus", amount)
        await ctx.send(embed=success_embed(f"Welcome bonus set to `{format_currency(amount)}`!"))

async def setup(bot):
    await bot.add_cog(Setup(bot))
