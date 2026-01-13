import os
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    MessageHandler,
    CommandHandler,
    ContextTypes,
    filters
)
from openai import OpenAI

import os

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


client = OpenAI(api_key=OPENAI_API_KEY)

user_memory = {}

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    first_name = update.message.from_user.first_name

    user_memory[user_id] = [
        {
            "role": "system",
            "content": (
                "Kamu adalah AI bernama ZENNGPT. "
                "Developer kamu adalah ZennDev. "
                "Kamu ramah, santai, dan pakai bahasa Indonesia."
            )
        }
    ]

    await update.message.reply_text(
        f"""
👋 Halo {first_name}!

Aku *ZENNGPT* 🤖  
AI buatan *ZennDev* 👨‍💻

Aku bisa:
• Ngobrol santai  
• Jawab pertanyaan  
• Bantu coding  
• Jadi teman curhat 😄  

Langsung ketik apa aja ya!
""",
        parse_mode="Markdown"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    user_text = update.message.text
    text_lower = user_text.lower()

    if "nama kamu siapa" in text_lower or "siapa nama kamu" in text_lower:
        await update.message.reply_text("Nama aku ZENNGPT 🤖")
        return

    if "developer kamu siapa" in text_lower or "pembuat kamu siapa" in text_lower:
        await update.message.reply_text("Developer aku adalah ZennDev 👨‍💻")
        return

    if user_id not in user_memory:
        user_memory[user_id] = [
            {
                "role": "system",
                "content": (
                    "Kamu adalah AI bernama ZENNGPT. "
                    "Developer kamu adalah ZennDev. "
                    "Kamu ramah, santai, dan pakai bahasa Indonesia."
                )
            }
        ]

    user_memory[user_id].append(
        {"role": "user", "content": user_text}
    )

    if len(user_memory[user_id]) > 12:
        user_memory[user_id] = user_memory[user_id][-12:]

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=user_memory[user_id]
    )

    ai_reply = response.choices[0].message.content

    user_memory[user_id].append(
        {"role": "assistant", "content": ai_reply}
    )

    await update.message.reply_text(ai_reply)

app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()
app.add_handler(CommandHandler("start", start_command))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

print("ZENNGPT ONLINE 🤖🔥")
app.run_polling()
