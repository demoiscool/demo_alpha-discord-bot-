import discord
from discord import app_commands
from discord.ext import commands
import os
from dotenv import load_dotenv
from trading import RobinhoodTrader

load_dotenv()

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)
trader = RobinhoodTrader()


@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"Logged in as {bot.user} (ID: {bot.user.id})")


async def send_response(interaction: discord.Interaction, title: str, content: str):
    message = f"**{title}**\n{content}" if title else content
    if len(message) <= 2000:
        await interaction.followup.send(message)
    else:
        chunks = [message[i:i + 1990] for i in range(0, len(message), 1990)]
        for chunk in chunks:
            await interaction.followup.send(chunk)


@bot.tree.command(name="portfolio", description="View your Robinhood portfolio summary")
async def portfolio(interaction: discord.Interaction):
    await interaction.response.defer()
    result = await trader.ask(
        "Show my portfolio: total value, cash/buying power, and all positions with P&L"
    )
    await send_response(interaction, "Portfolio", result)


@bot.tree.command(name="quote", description="Get a real-time stock quote")
@app_commands.describe(symbol="Stock ticker symbol (e.g. AAPL)")
async def quote(interaction: discord.Interaction, symbol: str):
    await interaction.response.defer()
    result = await trader.ask(
        f"Get the current quote for {symbol.upper()}: price, change, and volume"
    )
    await send_response(interaction, f"{symbol.upper()} Quote", result)


@bot.tree.command(name="buy", description="Place a market buy order")
@app_commands.describe(symbol="Stock ticker symbol", shares="Number of shares to buy")
async def buy(interaction: discord.Interaction, symbol: str, shares: float):
    await interaction.response.defer()
    result = await trader.ask(
        f"Place a market buy order for {shares} shares of {symbol.upper()}"
    )
    await send_response(interaction, "Buy Order", result)


@bot.tree.command(name="sell", description="Place a market sell order")
@app_commands.describe(symbol="Stock ticker symbol", shares="Number of shares to sell")
async def sell(interaction: discord.Interaction, symbol: str, shares: float):
    await interaction.response.defer()
    result = await trader.ask(
        f"Place a market sell order for {shares} shares of {symbol.upper()}"
    )
    await send_response(interaction, "Sell Order", result)


@bot.tree.command(name="orders", description="View recent orders")
async def orders(interaction: discord.Interaction):
    await interaction.response.defer()
    result = await trader.ask(
        "Show my recent orders: symbol, type, quantity, status, and fill price"
    )
    await send_response(interaction, "Recent Orders", result)


@bot.tree.command(name="trade", description="Ask the trading assistant anything")
@app_commands.describe(message="Your trading question or instruction")
async def trade(interaction: discord.Interaction, message: str):
    await interaction.response.defer()
    result = await trader.ask(message)
    await send_response(interaction, "", result)


bot.run(os.getenv("DISCORD_BOT_TOKEN"))
