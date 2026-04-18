import os
import time
import requests
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)

# --- ENV VARS ---
TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
SUNO_API_KEY = os.environ["SUNO_API_KEY"]

# --- STATES ---
Q1, Q2, Q3, Q4, Q5 = range(5)

# --- QUESTIONS ---
QUESTIONS = [
    "لمن هذه الأغنية؟ (الاسم والعلاقة، مثلاً: أمي اسمها لودا)",
    "ما المناسبة؟ (مثلاً: عيد ميلاد، زواج، تخرج...)",
    "ما الطابع اللي تحب للأغنية؟ (مرح، رومانسي، خليجي، شعبي...)",
    "في شي معين تحب يتذكر فيها؟ (ذكرى أو لحظة خاصة — اكتب 'لا' إذا ما في)",
    "تبي الأغنية بالعربي ولا إنجليزي؟",
]

# --- BUILD SUNO PROMPT ---
def build_prompt(data):
    memory = f" Include this memory or detail: {data['memory']}." if data["memory"] else ""
    return (
        f"A {data['mood']} Arabic song for {data['relation_name']}. "
        f"Occasion is {data['occasion']}. "
        f"{data['language']} lyrics.{memory} "
        f"Warm and celebratory tone. Mention the name in the lyrics."
    )

# --- CALL SUNO API ---
def generate_song(prompt):
    headers = {
        "Authorization": f"Bearer {SUNO_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "prompt": prompt,
        "make_instrumental": False,
        "wait_audio": False,
    }
    res = requests.post("https://studio-api.suno.ai/api/generate", json=payload, headers=headers)
    res.raise_for_status()
    song_id = res.json()["id"]

    # Poll until ready
    for _ in range(30):
        time.sleep(10)
        status_res = requests.get(
            f"https://studio-api.suno.ai/api/get?id={song_id}",
            headers=headers,
        )
        data = status_res.json()
        if data.get("status") == "complete":
            return data.get("audio_url")
    return None

# --- HANDLERS ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text("أهلاً! 🎵 خليني أساعدك تسوي أغنية شخصية.\n\n" + QUESTIONS[0])
    return Q1

async def q1(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["relation_name"] = update.message.text
    await update.message.reply_text(QUESTIONS[1])
    return Q2

async def q2(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["occasion"] = update.message.text
    await update.message.reply_text(QUESTIONS[2])
    return Q3

async def q3(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["mood"] = update.message.text
    await update.message.reply_text(QUESTIONS[3])
    return Q4

async def q4(update: Update, context: ContextTypes.DEFAULT_TYPE):
    answer = update.message.text.strip()
    context.user_data["memory"] = "" if answer in ["لا", "ما في", "لا يهم", "no"] else answer
    await update.message.reply_text(QUESTIONS[4])
    return Q5

async def q5(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["language"] = update.message.text
    data = context.user_data
    prompt = build_prompt(data)

    await update.message.reply_text("⏳ جاري تجهيز الأغنية... بس لحظة!")

    try:
        audio_url = generate_song(prompt)
        if audio_url:
            await update.message.reply_audio(audio=audio_url, caption="🎵 تفضل أغنيتك!")
        else:
            await update.message.reply_text("⚠️ ما قدرنا نجهز الأغنية، حاول مرة ثانية.")
    except Exception as e:
        await update.message.reply_text(f"⚠️ صار خطأ: {e}")

    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("تم الإلغاء. اكتب /start للبداية من جديد.")
    return ConversationHandler.END

# --- MAIN ---
def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            Q1: [MessageHandler(filters.TEXT & ~filters.COMMAND, q1)],
            Q2: [MessageHandler(filters.TEXT & ~filters.COMMAND, q2)],
            Q3: [MessageHandler(filters.TEXT & ~filters.COMMAND, q3)],
            Q4: [MessageHandler(filters.TEXT & ~filters.COMMAND, q4)],
            Q5: [MessageHandler(filters.TEXT & ~filters.COMMAND, q5)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(conv_handler)
    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
