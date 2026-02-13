import os
import sys
import logging
import asyncio
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters

# Local import
sys.path.append(os.getcwd())
try:
    from execution.run_workflow import run_workflow
except ImportError:
    # If run from inside execution folder
    sys.path.append(os.path.join(os.getcwd(), '..'))
    from run_workflow import run_workflow

load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# Logging
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text="👋 Halo! Saya **InsightAgent**. Kirimkan link (TikTok/YouTube) atau Topik, saya akan buatkan artikel insight untuk Anda."
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_input = update.message.text
    chat_id = update.effective_chat.id
    
    await context.bot.send_message(chat_id=chat_id, text=f"⏳ Sedang memproses: {user_input}...\n(Ini akan memakan waktu 1-2 menit)")
    
    # Run the blocking workflow in a separate thread so the bot doesn't freeze
    loop = asyncio.get_running_loop()
    
    try:
        # Using executor to run sync function in async context
        result = await loop.run_in_executor(None, run_workflow, user_input, "marketplace")
        
        if result.get("success"):
            slug = result['result']['response'].get('slug', 'unknown-slug')
            # You might want to construct the actual URL if you know the frontend domain
            await context.bot.send_message(
                chat_id=chat_id, 
                text=f"✅ **Artikel Sukses Dipublish!**\n\nSlug: `{slug}`\nCek dashboard Supabase/Website untuk melihat hasilnya."
            )
        else:
            await context.bot.send_message(
                chat_id=chat_id, 
                text=f"❌ **Gagal Publish**\nError: {result.get('error')}"
            )
            
    except Exception as e:
        await context.bot.send_message(chat_id=chat_id, text=f"🔥 System Error: {str(e)}")

def main():
    if not TELEGRAM_TOKEN:
        print("ERROR: TELEGRAM_BOT_TOKEN not found in .env")
        return

    application = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    
    start_handler = CommandHandler('start', start)
    msg_handler = MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message)
    
    application.add_handler(start_handler)
    application.add_handler(msg_handler)
    
    print("🤖 Telegram Bot is running...")
    application.run_polling()

if __name__ == '__main__':
    main()
