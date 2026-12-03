
import os
import asyncio
import threading
import tempfile

import yt_dlp
from flask import Flask
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

TOKEN = os.environ.get("BOT_TOKEN")

app = Flask(__name__)


@app.route("/")
def home():
    return "Bot is running!"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Салом! Номи суруд ё линк аз YouTube фирист 🎵"
    )


def download_song(text, folder):
    is_url = "youtube.com" in text or "youtu.be" in text

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": os.path.join(folder, "song.%(ext)s"),
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }],
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        if is_url:
            info = ydl.extract_info(text, download=True)
        else:
            result = ydl.extract_info(
                f"ytsearch1:{text}", download=True
            )

            entries = result.get("entries") or []

            if not entries:
                raise ValueError("Суруд ёфт нашуд!")

            info = entries[0]

    title = info.get("title", "Song")
    filename = os.path.join(folder, "song.mp3")

    if not os.path.exists(filename):
        raise FileNotFoundError("Файли MP3 сохта нашуд!")

    return title, filename


async def handle_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    message = update.effective_message

    if not message or not message.text:
        return

    text = message.text.strip()

    if not text:
        return

    status = await message.reply_text("🔍 Ҷустуҷӯ дорам...")

    try:
        with tempfile.TemporaryDirectory() as folder:
            title, filename = await asyncio.to_thread(
                download_song, text, folder
            )

            with open(filename, "rb") as audio:
                await message.reply_audio(
                    audio=audio,
                    title=title,
                    performer="Music Bot"
                )

        await status.edit_text("✅ Тайёр! Сурудро фиристодам 🎵")

    except Exception as e:
        print("ERROR:", repr(e))
        await status.edit_text(
            "❌ Хато рӯй дод. Лутфан номи суруд ё пайвандро санҷ!"
        )


def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)


if __name__ == "__main__":

    if not TOKEN:
        raise RuntimeError("BOT_TOKEN дар Environment Variables нест!")

    threading.Thread(
        target=run_flask,
        daemon=True
    ).start()

    application = ApplicationBuilder().token(TOKEN).build()

    application.add_handler(
        CommandHandler("start", start)
    )

    application.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_message
        )
    )

    print("BOT STARTED!")

    application.run_polling()
