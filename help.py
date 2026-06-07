import discord
from discord.ext import commands
from discord.ui import View, Select, Button
from config import *
from utils.embeds import *

class HelpSelect(Select):
    def __init__(self, ctx, bot):
        self.ctx = ctx
        self.bot = bot
        options = [
            discord.SelectOption(label="Economy", emoji="💰", description="Work, daily, balance, pay, profile"),
            discord.SelectOption(label="Gambling", emoji="🎰", description="Slots, coinflip, dice, blackjack, roulette"),
            discord.SelectOption(label="Banking", emoji="🏦", description="Deposit, withdraw, bank, interest"),
            discord.SelectOption(label="Shop", emoji="🛒", description="Shop, buy, inventory, mute"),
            discord.SelectOption(label="Admin", emoji="⚙️", description="Setup, settings, addshopitem"),
        ]
        super().__init__(placeholder="📂 Select a category...", options=options, min_values=1, max_values=1)

    async def callback(self, interaction: discord.Interaction):
        if interaction.user != self.ctx.author:
            await interaction.response.send_message("This isn't your help menu!", ephemeral=True)
            return

        category = self.values[0]
        embed = self.get_category_embed(category)
        await interaction.response.edit_message(embed=embed, view=self.view)

    def get_category_embed(self, category):
        if category == "Economy":
            return premium_embed(
                title="💰 Economy Commands",
                description="**`.balance [@user]`** — Check your balance
"
                           "**`.daily`** — Claim daily reward (streaks up to 30x!)
"
                           "**`.work`** — Work for money (1h cooldown)
"
                           "**`.crime`** — Commit crimes (2h cooldown, risky!)
"
                           "**`.beg`** — Beg for coins (5m cooldown)
"
                           "**`.pay @user <amount>`** — Transfer money
"
                           "**`.profile [@user]`** — View detailed profile
"
                           "**`.leaderboard`** — Top 10 richest users",
                color=EMBED_COLOR_PREMIUM
            )
        elif category == "Gambling":
            return premium_embed(
                title="🎰 Gambling Commands",
                description="**`.coinflip <amount> [heads/tails]`** — 2x payout
"
                           "**`.dice <amount> [1-6]`** — 5x payout on match
"
                           "**`.slots <amount>`** — Match 3 symbols for up to 25x!
"
                           "**`.blackjack <amount>`** — Beat the dealer (2.5x for blackjack!)
"
                           "**`.roulette <amount> <type> <choice>`** — Up to 35x!

"
                           "**Bet Limits:** 100 — 500,000 💎",
                color=EMBED_COLOR_PURPLE
            )
        elif category == "Banking":
            return premium_embed(
                title="🏦 Banking Commands",
                description="**`.deposit <amount/all>`** — Move money to bank
"
                           "**`.withdraw <amount/all>`** — Take money from bank
"
                           "**`.bank [@user]`** — Check bank balance
"
                           "**`.interest`** — Check interest info

"
                           "**Bank Features:**
"
                           "• 2% daily interest (max 100K)
"
                           "• Protected from theft
"
                           "• Separate from gambling balance",
                color=EMBED_COLOR_DARK
            )
        elif category == "Shop":
            return premium_embed(
                title="🛒 Shop Commands",
                description="**`.shop`** — Browse all items
"
                           "**`.buy <item>`** — Purchase an item
"
                           "**`.inventory`** — View your items
"
                           "**`.mute @user [seconds]`** — Buy a mute potion (50K or 10% balance)

"
                           "**Default Items:**
"
                           "🧪 Mute Potion — 50K
"
                           "⚡ XP Boost — 25K
"
                           "🍀 Lucky Charm — 15K
"
                           "🛡️ Shield — 30K",
                color=EMBED_COLOR_WARNING
            )
        elif category == "Admin":
            return premium_embed(
                title="⚙️ Admin Commands",
                description="**`.setup`** — Auto-create 4 roles & configure server
"
                           "**`.settings`** — View current settings
"
                           "**`.setprefix <prefix>`** — Change command prefix
"
                           "**`.setreward <chat|vc> <amount>`** — Customize earnings
"
                           "**`.setmutecost <base> <percent>`** — Mute pricing
"
                           "**`.setwelcome <amount>`** — New member bonus
"
                           "**`.addshopitem <name> <price> @role [stock] [desc]`** — Add role to shop
"
                           "**`.removeshopitem <name>`** — Remove from shop",
                color=EMBED_COLOR_INFO
            )
        return premium_embed(title="Help", description="Select a category above!")

class HelpView(View):
    def __init__(self, ctx, bot):
        super().__init__(timeout=120)
        self.ctx = ctx
        self.add_item(HelpSelect(ctx, bot))

    @discord.ui.button(label="Home", style=discord.ButtonStyle.primary, emoji="🏠")
    async def home(self, interaction: discord.Interaction, button: Button):
        if interaction.user != self.ctx.author:
            await interaction.response.send_message("This isn't your help menu!", ephemeral=True)
            return
        embed = get_main_help_embed(self.ctx.guild)
        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="Close", style=discord.ButtonStyle.danger, emoji="❌")
    async def close(self, interaction: discord.Interaction, button: Button):
        if interaction.user != self.ctx.author:
            await interaction.response.send_message("This isn't your help menu!", ephemeral=True)
            return
        await interaction.message.delete()
        self.stop()

def get_main_help_embed(guild):
    return premium_embed(
        title="🎰 weak — Help",
        description="Welcome to weak - weak!

"
                   "💰 **Earn** currency by chatting & being in voice channels
"
                   "🎰 **Gamble** with refined games featuring button UIs
"
                   "🏦 **Bank** your money safely with interest
"
                   "🛒 **Shop** for roles, mute potions & more

"
                   "**Use the dropdown below to browse commands!**

"
                   "[Support Server] • [Invite Bot] • [Vote]",
        color=EMBED_COLOR_PRIMARY
    )

class Help(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    async def help(self, ctx, command_name: str = None):
        if command_name:
            cmd = self.bot.get_command(command_name)
            if not cmd:
                await ctx.send(embed=error_embed(f"Command `.{command_name}` not found!"))
                return

            embed = premium_embed(
                title=f"📖 Help: .{cmd.name}",
                description=f"**Usage:** `.{cmd.name} {cmd.signature}`

"
                           f"**Aliases:** {', '.join([f`{a}` for a in cmd.aliases]) or 'None'}
"
                           f"**Cooldown:** {cmd._buckets._cooldown.per if cmd._buckets._cooldown else 'None'}s

"
                           f"Use `.help` to see all commands.",
                color=EMBED_COLOR_INFO
            )
            await ctx.send(embed=embed)
            return

        embed = get_main_help_embed(ctx.guild)
        view = HelpView(ctx, self.bot)
        await ctx.send(embed=embed, view=view)

    @commands.command()
    async def commands(self, ctx):
        await ctx.invoke(self.bot.get_command("help"))

async def setup(bot):
    await bot.add_cog(Help(bot))
