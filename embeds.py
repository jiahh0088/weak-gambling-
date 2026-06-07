import discord
from config import *

def premium_embed(title=None, description=None, color=EMBED_COLOR_PRIMARY, thumbnail=None, image=None, footer=None, author=None):
    embed = discord.Embed(
        title=title,
        description=description,
        color=color,
        timestamp=discord.utils.utcnow()
    )
    if thumbnail:
        embed.set_thumbnail(url=thumbnail)
    if image:
        embed.set_image(url=image)
    if footer:
        embed.set_footer(text=footer, icon_url="https://cdn.discordapp.com/emojis/💎.png")
    else:
        embed.set_footer(text="💎 weak • use .help for commands", icon_url=None)
    if author:
        embed.set_author(name=author["name"], icon_url=author.get("icon"))
    return embed

def success_embed(description, title="✅ Success"):
    return premium_embed(title=title, description=description, color=EMBED_COLOR_SUCCESS)

def error_embed(description, title="❌ Error"):
    return premium_embed(title=title, description=description, color=EMBED_COLOR_ERROR)

def info_embed(description, title="ℹ️ Info"):
    return premium_embed(title=title, description=description, color=EMBED_COLOR_INFO)

def warning_embed(description, title="⚠️ Warning"):
    return premium_embed(title=title, description=description, color=EMBED_COLOR_WARNING)

def game_embed(title, description, thumbnail=None):
    embed = premium_embed(title=f"🎰 {title}", description=description, color=EMBED_COLOR_PURPLE)
    if thumbnail:
        embed.set_thumbnail(url=thumbnail)
    return embed

def economy_embed(title, description):
    return premium_embed(title=f"💰 {title}", description=description, color=EMBED_COLOR_PREMIUM)

def shop_embed(title, description):
    return premium_embed(title=f"🛒 {title}", description=description, color=EMBED_COLOR_WARNING)

def bank_embed(title, description):
    return premium_embed(title=f"🏦 {title}", description=description, color=EMBED_COLOR_DARK)

def format_currency(amount):
    if amount >= 1000000:
        return f"{amount/1000000:.2f}M 💎"
    elif amount >= 1000:
        return f"{amount/1000:.1f}K 💎"
    return f"{amount:,} 💎"

def format_number(num):
    return f"{num:,}"
