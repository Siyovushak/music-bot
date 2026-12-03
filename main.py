import os, threading, yt_dlp, asyncio
from flask import Flask
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = os.environ.get("BOT_TOKEN")
app = Flask(__name__)

@app.route("/")
def home():
    return "Bot is running!"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Салом! Номи суруд ё линки YouTube - ро фирист 🎵")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    await update.message.reply_text("🔍 Ҷустуҷӯ дорам...")

    if "youtube.com" in text or "youtu.be" in text:
        url = text
        search = None
    else:
        url = None
        search = text

    try:
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': 'song.%(ext)s',
            'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3', 'preferredquality': '192'}],
            'quiet': True,
            'noplaylist': True,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            if search:
                info = ydl.extract_info(f"ytsearch1:{search}", download=True)
                info = info['entries'][0]
            else:
                info = ydl.extract_info(url, download=True)
            title = info.get('title', 'song')
            filename = "song.mp3"

        with open(filename, 'rb') as f:
            await update.message.reply_audio(audio=f, title=title, performer="Deniz Muz")
        os.remove(filename)
        await update.message.reply_text("✅ Тайёр! Суруди дигар фирист 🎵")
    except Exception as e:
        await update.message.reply_text(f"❌ Хато: {e}")

def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

if __name__ == "__main__":
        threading.Thread(target=run_flask, daemon=True).
        asyncio.set_event_loop(asyncio.new_event_loop())
        application = ApplicationBuilder().token(TOKEN).build()
        application.add_handler(CommandHandler("start", start))
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
        application.run_polling()