import discord
from discord.ext import commands, tasks
import os
import asyncio
import aiosqlite
from config import *
from utils.database import init_db
from utils.embeds import premium_embed, error_embed, warning_embed, success_embed

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.voice_states = True

class weak(commands.Bot):
    def __init__(self):
        super().__init__(
            command_prefix=self.get_prefix,
            intents=intents,
            help_command=None,
            case_insensitive=True
        )
        self.vc_users = {}

    async def get_prefix(self, message):
        if not message.guild:
            return DEFAULT_PREFIX
        from utils.database import get_guild_settings
        settings = await get_guild_settings(message.guild.id)
        return settings.get("prefix", DEFAULT_PREFIX)

    async def setup_hook(self):
        await init_db()
        for filename in os.listdir("./cogs"):
            if filename.endswith(".py"):
                await self.load_extension(f"cogs.{filename[:-3]}")
        print(f"Loaded cogs successfully")

    async def on_ready(self):
        print(f"✅ Logged in as {self.user} | {self.user.id}")
        print(f"🌐 Connected to {len(self.guilds)} guilds")
        await self.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.watching,
                name=".help | weak"
            )
        )
        self.vc_reward_loop.start()

    @tasks.loop(seconds=60)
    async def vc_reward_loop(self):
        from utils.database import get_user, update_balance, get_guild_settings
        current_time = discord.utils.utcnow()
        for guild_id, users in list(self.vc_users.items()):
            settings = await get_guild_settings(guild_id)
            reward_per_min = settings.get("vc_reward", 8)
            for user_id, join_time in list(users.items()):
                try:
                    amount = reward_per_min
                    await update_balance(user_id, guild_id, amount, "vc_reward", "Voice chat activity reward")
                    async with aiosqlite.connect("data/economy.db") as db:
                        await db.execute(
                            "UPDATE users SET vc_earned = vc_earned + ? WHERE user_id = ? AND guild_id = ?",
                            (amount, user_id, guild_id)
                        )
                        await db.commit()
                    self.vc_users[guild_id][user_id] = current_time
                except Exception as e:
                    print(f"VC reward error: {e}")

    @vc_reward_loop.before_loop
    async def before_vc_reward(self):
        await self.wait_until_ready()

    async def on_message(self, message):
        if message.author.bot or not message.guild:
            return
        from utils.database import get_user, update_balance, get_guild_settings
        from datetime import datetime
        settings = await get_guild_settings(message.guild.id)
        user_data = await get_user(message.author.id, message.guild.id)

        chat_reward = settings.get("chat_reward", 15)
        cooldown = user_data.get("chat_cooldown")
        now = datetime.utcnow().isoformat()

        if cooldown:
            last = datetime.fromisoformat(cooldown)
            if (datetime.utcnow() - last).total_seconds() < COOLDOWN_CHAT:
                await self.process_commands(message)
                return

        await update_balance(message.author.id, message.guild.id, chat_reward, "chat_reward", "Chat activity reward")
        async with aiosqlite.connect("data/economy.db") as db:
            await db.execute(
                "UPDATE users SET chat_cooldown = ?, chat_earned = chat_earned + ? WHERE user_id = ? AND guild_id = ?",
                (now, chat_reward, message.author.id, message.guild.id)
            )
            await db.commit()
        await self.process_commands(message)

    async def on_voice_state_update(self, member, before, after):
        if member.bot:
            return
        guild_id = member.guild.id
        user_id = member.id

        if after.channel and not before.channel:
            if guild_id not in self.vc_users:
                self.vc_users[guild_id] = {}
            self.vc_users[guild_id][user_id] = discord.utils.utcnow()
        elif before.channel and not after.channel:
            if guild_id in self.vc_users and user_id in self.vc_users[guild_id]:
                del self.vc_users[guild_id][user_id]
                if not self.vc_users[guild_id]:
                    del self.vc_users[guild_id]

    async def on_command_error(self, ctx, error):
        if isinstance(error, commands.CommandNotFound):
            return
        if isinstance(error, commands.MissingPermissions):
            await ctx.send(embed=error_embed("You don't have permission to use this command."))
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send(embed=error_embed(f"Missing argument: `{error.param.name}`\nUse `.help {ctx.command}` for usage."))
        elif isinstance(error, commands.BadArgument):
            await ctx.send(embed=error_embed(f"Invalid argument provided.\nUse `.help {ctx.command}` for usage."))
        elif isinstance(error, commands.CommandOnCooldown):
            await ctx.send(embed=warning_embed(f"⏰ Command on cooldown. Try again in `{error.retry_after:.1f}s`"))
        else:
            print(f"Command error: {error}")
            await ctx.send(embed=error_embed("An unexpected error occurred. Please try again."))

bot = weak()

@bot.command()
@commands.is_owner()
async def reload(ctx, cog: str):
    await bot.reload_extension(f"cogs.{cog}")
    await ctx.send(embed=success_embed(f"Reloaded `{cog}` cog successfully!"))

@bot.command()
@commands.is_owner()
async def load(ctx, cog: str):
    await bot.load_extension(f"cogs.{cog}")
    await ctx.send(embed=success_embed(f"Loaded `{cog}` cog successfully!"))

if __name__ == "__main__":
    bot.run(TOKEN)
