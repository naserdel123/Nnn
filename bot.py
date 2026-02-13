import os
import logging
import asyncio
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters
import yt_dlp

# إعداد السجلات (Logs)
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# دالة البحث في يوتيوب
async def search_youtube(query: str):
    ydl_opts = {
        'format': 'best',
        'quiet': True,
        'no_warnings': True,
        'default_search': 'ytsearch1',
        'extract_flat': True,
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            loop = asyncio.get_event_loop()
            # تنفيذ البحث في thread منفصل لتجنب حظر الـ Event Loop
            info = await loop.run_in_executor(None, lambda: ydl.extract_info(query, download=False))
            
            if 'entries' in info and len(info['entries']) > 0:
                video = info['entries'][0]
                title = video.get('title')
                url = f"https://www.youtube.com/watch?v={video.get('id')}"
                return f"<b>{title}</b>\n\n{url}"
            return "No results found."
    except Exception as e:
        logging.error(f"Search error: {e}")
        return "An error occurred during search."

# معالج الرسائل النصية
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.message.text
    if not query:
        return

    # إرسال رسالة انتظار
    status_msg = await update.message.reply_text("Searching...")

    # تنفيذ البحث
    result = await search_youtube(query)

    # تحديث الرسالة بالنتيجة
    await status_msg.edit_text(result, parse_mode='HTML', disable_web_page_preview=False)

def main():
    # الحصول على التوكن من متغيرات البيئة
    token = os.getenv("BOT_TOKEN")
    
    if not token:
        logging.error("No BOT_TOKEN found in environment variables!")
        return

    # بناء التطبيق باستخدام ApplicationBuilder (الإصدار الحديث 20+)
    application = ApplicationBuilder().token(token).build()

    # إضافة معالج للرسائل النصية (البحث)
    # الفلتر يسمح بالرسائل النصية فقط ويتجاهل الأوامر (التي تبدأ بـ /)
    search_handler = MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message)
    application.add_handler(search_handler)

    # تشغيل البوت بنظام الـ Polling
    logging.info("Bot started...")
    application.run_polling()

if __name__ == '__main__':
    main()
    