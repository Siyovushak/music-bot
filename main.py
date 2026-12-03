import os
import threading
from flask import Flask
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import yt_dlp

TOKEN = os.environ.get("BOT_TOKEN")

app = Flask(__name__)
@app.route('/')
def home():
    return "Bot is alive!"

def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🎵 Салом! Номи суруд ё линки YouTube - ро фирист, ман MP3 мефиристам.")

async def music(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.message.text
    await update.message.reply_text("⏳ Ҷустуҷӯ дорам...")
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': '%(title)s.%(ext)s',
        'postprocessors': [{'key': 'FFmpegExtractAudio','preferredcodec': 'mp3','preferredquality': '192'}],
        'quiet': True,
        'noplaylist': True,
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(f"ytsearch1:{query}", download=True)
            if 'entries' in info:
                info = info['entries'][0]
            filename = ydl.prepare_filename(info).rsplit('.', 1)[0] + ".mp3"
            title = info.get('title', 'Music')
        await update.message.reply_audio(audio=open(filename, 'rb'), title=title)
        os.remove(filename)
    except Exception as e:
        await update.message.reply_text(f"Хато: {e}")

def main():
    threading.Thread(target=run_web, daemon=True).start()
    application = Application.builder().token(TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, music))
    application.run_polling()

if __name__ == "__main__":
    main()
from flask import Flask
import threading
app = Flask(__name__)
@app.route('/')
def home():
    return "Bot is running!"
threading.Thread(target=lambda: app.run(host='0.0.0.0', port=10000)).start()