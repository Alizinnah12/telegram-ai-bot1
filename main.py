import os
import requests
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    MessageHandler,
    CommandHandler,
    ContextTypes,
    filters
)

BOT_TOKEN = os.getenv("BOT_TOKEN")
HF_TOKEN = os.getenv("HF_TOKEN")

API_URL = "https://api-inference.huggingface.co/models/timbrooks/instruct-pix2pix"

headers = {
    "Authorization": f"Bearer {HF_TOKEN}"
}

# Start command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📸 Send me a photo with caption.\n\n"
        "Example:\n"
        "anime style\n"
        "make it cyberpunk\n"
        "turn into cartoon"
    )

# Photo handler
async def photo(update: Update, context: ContextTypes.DEFAULT_TYPE):

    try:
        await update.message.reply_text("⏳ Processing image...")

        # Caption prompt
        prompt = update.message.caption

        if not prompt:
            prompt = "make it realistic"

        # Download photo
        photo_file = await update.message.photo[-1].get_file()

        await photo_file.download_to_drive("input.jpg")

        # Read image
        with open("input.jpg", "rb") as f:
            image_bytes = f.read()

        # API request
        response = requests.post(
            API_URL,
            headers=headers,
            data=image_bytes,
            params={
                "inputs": prompt
            },
            timeout=300
        )

        # Error check
        if response.status_code != 200:
            await update.message.reply_text(
                f"❌ API Error:\n{response.text}"
            )
            return

        # Save output
        with open("output.jpg", "wb") as f:
            f.write(response.content)

        # Send result
        await update.message.reply_photo(
            photo=open("output.jpg", "rb"),
            caption=f"✅ Prompt: {prompt}"
        )

    except Exception as e:
        await update.message.reply_text(
            f"⚠️ Error:\n{str(e)}"
        )

# App
app = ApplicationBuilder().token(BOT_TOKEN).build()

app.add_handler(CommandHandler("start", start))

app.add_handler(
    MessageHandler(filters.PHOTO, photo)
)

print("✅ Bot Running...")

app.run_polling()
