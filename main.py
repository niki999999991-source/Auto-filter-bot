from pyrogram import Client, filters
from motor.motor_asyncio import AsyncIOMotorClient
import os

# Render/Environment Variables වලින් දත්ත ලබා ගැනීම
API_ID = int(os.environ.get("API_ID", 0))
API_HASH = os.environ.get("API_HASH", "")
BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
MONGO_DB_URL = os.environ.get("DATABASE_URL", "")

app = Client("MyFileShareBot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)
db = AsyncIOMotorClient(MONGO_DB_URL).file_bot
files = db.files

@app.on_message(filters.document | filters.video)
async def save_file(client, message):
    file_id = message.document.file_id if message.document else message.video.file_id
    file_name = (message.document.file_name if message.document else message.video.file_name)
    await files.update_one({"name": file_name}, {"$set": {"file_id": file_id}}, upsert=True)
    await message.reply_text(f"සුරැකිණි: {file_name}")

@app.on_message(filters.text & ~filters.command(["start"]))
async def auto_filter(client, message):
    query = message.text
    results = await files.find({"name": {"$regex": query, "$options": "i"}}).to_list(length=5)
    if results:
        for res in results:
            await client.send_cached_media(message.chat.id, res['file_id'], caption=f"හමු වූයේ: {res['name']}")

app.run()
