import discord
import asyncio
import time
import os
import requests

TOKEN = os.environ["TOKEN"]
CHANNEL_ID = int(os.environ["CHANNEL_ID"])
NTFY_TOPIC = os.environ["NTFY_TOPIC"]

TIMEOUT = 300  # 5 minutes

intents = discord.Intents.default()
intents.message_content = True
intents.messages = True
intents.guilds = True

client = discord.Client(intents=intents)

last_activity = time.time()
alert_sent = False

def send_ntfy():
    requests.post(
        f"https://ntfy.sh/{NTFY_TOPIC}",
        data="🚨 Natro Macro Alert\nNo honey/pollen updates for 5 minutes.",
        headers={"Priority": "5"}
    )

@client.event
async def on_ready():
    asyncio.create_task(watchdog())
    print("Bot online")

@client.event
async def on_message(message):
    global last_activity, alert_sent
    if message.channel.id == CHANNEL_ID:
        last_activity = time.time()
        alert_sent = False

@client.event
async def on_message_edit(before, after):
    global last_activity, alert_sent
    if after.channel.id == CHANNEL_ID:
        last_activity = time.time()
        alert_sent = False

async def watchdog():
    global alert_sent
    await client.wait_until_ready()
    while True:
        if time.time() - last_activity > TIMEOUT and not alert_sent:
            send_ntfy()
            alert_sent = True
        await asyncio.sleep(10)

client.run(TOKEN)
