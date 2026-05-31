import discord
from discord.ext import commands, tasks
import requests
import os
from dotenv import load_dotenv
from flask import Flask
from threading import Thread

# Flask keep_alive - Render ke liye zaroori hai
app = Flask('')

@app.route('/')
def home():
    return "Bot is running!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

# Load token and URL from .env file
load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')
RENEW_URL = os.getenv('RENEW_URL')

# Bot setup
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

# Auto-renew task - har 3 ghante mein
@tasks.loop(hours=3)
async def auto_renew():
    try:
        response = requests.post(RENEW_URL, timeout=30)
        if response.status_code == 200:
            print(f"[SUCCESS] Server renewed at {discord.utils.utcnow()}")
        else:
            print(f"[FAILED] Status code: {response.status_code}")
    except Exception as e:
        print(f"[ERROR] {e}")

@bot.event
async def on_ready():
    print(f"✅ Bot logged in as {bot.user}")
    auto_renew.start()
    print("🔄 Auto-renew task started (every 3 hours)")
    print(f"🔗 Renew URL loaded")

@bot.command()
async def renew(ctx):
    """Manual renew karne ke liye !renew likho"""
    await ctx.send("🔄 Manual renew kar raha hoon...")
    try:
        response = requests.post(RENEW_URL, timeout=30)
        if response.status_code == 200:
            await ctx.send("✅ Server successfully renewed!")
        else:
            await ctx.send(f"❌ Renew failed! Status: {response.status_code}")
    except Exception as e:
        await ctx.send(f"❌ Error: {e}")

@bot.command()
async def status(ctx):
    """Bot status check karne ke liye !status likho"""
    await ctx.send("🤖 Bot is running!\n⏰ Auto-renew every 3 hours")

# Start keep_alive and run bot
keep_alive()
bot.run(TOKEN)