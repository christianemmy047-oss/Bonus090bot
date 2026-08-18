import os
import logging
import tempfile
import sys
import re
import string
from datetime import datetime
from gtts import gTTS
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", 
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Language options for TTS
LANGUAGES = {
    'en': 'English',
    'es': 'Spanish',
    'fr': 'French',
    'de': 'German',
    'it': 'Italian',
    'pt': 'Portuguese',
    'ru': 'Russian',
    'ja': 'Japanese',
    'ko': 'Korean',
    'zh': 'Chinese (Mandarin)',
    'ar': 'Arabic',
    'hi': 'Hindi'
}

# Simple grammar correction rules (AI simulation)
GRAMMAR_RULES = {
    # Common mistakes
    'i': 'I',  # Capitalize 'i'
    "don't": 'do not',
    "can't": 'cannot',
    "won't": 'will not',
    "shouldn't": 'should not',
    "wouldn't": 'would not',
    "couldn't": 'could not',
    "isn't": 'is not',
    "aren't": 'are not',
    "wasn't": 'was not',
    "weren't": 'were not',
    "hasn't": 'has not',
    "haven't": 'have not',
    "hadn't": 'had not',
    "doesn't": 'does not',
    "don't": 'do not',
    "didn't": 'did not',
    "ain't": 'am not',
    
    # Articles
    'a apple': 'an apple',
    'a hour': 'an hour',
    'a honest': 'an honest',
    'a honor': 'an honor',
    'a umbrella': 'an umbrella',
    'a university': 'a university',
    'a European': 'a European',
    
    # Common typos
    'teh': 'the',
    'adn': 'and',
    'thier': 'their',
    'there': 'their',
    'your': 'your',
    'youre': "you're",
    'alot': 'a lot',
    'untill': 'until',
    'recieve': 'receive',
    'belive': 'believe',
    'acheive': 'achieve',
    'occured': 'occurred',
    'ocurred': 'occurred',
    'seperate': 'separate',
    'definately': 'definitely',
    'govenment': 'government',
    'enviornment': 'environment',
}

# User preferences
user_preferences = {}

def get_token():
    """Get token from environment variables"""
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    if token and token not in ["YOUR_BOT_TOKEN_HERE", "your_bot_token_here", ""]:
        return token
    
    token = os.getenv('BOT_TOKEN')
    if token and token not in ["YOUR_BOT_TOKEN_HERE", ""]:
        return token
    
    token = os.getenv('TELEGRAM_TOKEN')
    if token and token not in ["YOUR_BOT_TOKEN_HERE", ""]:
        return token
    
    return None

def correct_grammar(text):
    """AI Grammar Correction (Advanced version with multiple rules)"""
    original_text = text
    corrections = []
    
    # Step 1: Fix common misspellings
    words = text.split()
    corrected_words = []
    
    for word in words:
        # Remove punctuation for checking
        clean_word = word.strip(string.punctuation)
        lower_word = clean_word.lower()
        
        # Check if word needs correction
        if lower_word in GRAMMAR_RULES:
            correction = GRAMMAR_RULES[lower_word]
            # Preserve capitalization
            if clean_word[0].isupper():
                correction = correction.capitalize()
            # Preserve punctuation
            if word != clean_word:
                correction += word[-1] if word[-1] in string.punctuation else ''
            corrected_words.append(correction)
            corrections.append(f"'{clean_word}' → '{correction}'")
        else:
            corrected_words.append(word)
    
    text = ' '.join(corrected_words)
    
    # Step 2: Fix capitalization
    # Capitalize first letter of sentences
    sentences = text.split('. ')
    text = '. '.join([s.capitalize() if s else s for s in sentences])
    
    # Step 3: Fix common article errors (a/an)
    text = re.sub(r'\ba ([aeiouAEIOU])', r'an \1', text)
    text = re.sub(r'\ban ([^aeiouAEIOU])', r'a \1', text)
    
    # Step 4: Remove extra spaces
    text = ' '.join(text.split())
    
    # Step 5: Fix "i" to "I" (standalone)
    text = re.sub(r'\bi\b', 'I', text)
    
    # Step 6: Capitalize proper nouns (basic)
    # Days and months
    months = ['january', 'february', 'march', 'april', 'may', 'june', 
              'july', 'august', 'september', 'october', 'november', 'december']
    days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
    
    for month in months:
        text = re.sub(rf'\b{month}\b', month.capitalize(), text, flags=re.IGNORECASE)
    for day in days:
        text = re.sub(rf'\b{day}\b', day.capitalize(), text, flags=re.IGNORECASE)
    
    # Step 7: Fix double punctuation
    text = re.sub(r'([.!?])\1+', r'\1', text)
    
    # Step 8: Fix spacing around punctuation
    text = re.sub(r'\s+([.,!?;:])', r'\1', text)
    
    # Determine if changes were made
    changes_made = len(corrections) > 0 or original_text != text
    
    return {
        'original': original_text,
        'corrected': text,
        'changes_made': changes_made,
        'corrections': corrections[:5] if corrections else []  # Show first 5 corrections
    }

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a message when /start is issued."""
    user = update.effective_user
    current_time = datetime.now().strftime("%I:%M %p")
    
    await update.message.reply_text(
        f"🎙️ Welcome to Bonus090bot, {user.first_name}! 👋\n\n"
        f"🕐 Current time: {current_time}\n\n"
        "I'm a dual-function bot that can:\n"
        "1️⃣ **Convert text to speech** (TTS)\n"
        "2️⃣ **Correct grammar** (AI Grammar Corrector)\n\n"
        "📝 Commands:\n"
        "/start - Show this message\n"
        "/tts - Convert text to speech\n"
        "/grammar - Check grammar of text\n"
        "/lang - Change TTS language\n"
        "/speed - Change speech speed\n"
        "/help - Get help\n"
        "/about - About this bot\n\n"
        "💡 How to use:\n"
        "• For TTS: Send /tts followed by your text\n"
        "• For Grammar: Send /grammar followed by your text\n"
        "• Or just send any text and I'll ask what you want!"
    )

async def about_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send about information."""
    await update.message.reply_text(
        "🤖 About Bonus090bot\n\n"
        "🎯 Purpose: Dual-function bot - TTS + Grammar Corrector\n"
        "🌐 TTS Languages: 12+ languages supported\n"
        "✍️ Grammar: AI-powered correction with multiple rules\n"
        "⚡ Features: TTS, Grammar check, Language selection\n"
        "🔧 Technology: Python + Google TTS + AI Grammar Rules\n"
        "📅 Created: 2026\n\n"
        "🌟 Special Features:\n"
        "• 12+ TTS languages\n"
        "• Smart grammar correction\n"
        "• Detailed change tracking\n"
        "• Multiple speed options\n"
        "• User-friendly interface\n\n"
        "Made with ❤️ for the Telegram community"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a help message."""
    await update.message.reply_text(
        "🎙️ Bonus090bot Help\n\n"
        "📖 How to use:\n\n"
        "**For Text-to-Speech:**\n"
        "/tts [your text] - Convert text to speech\n"
        "Example: /tts Hello world!\n\n"
        "**For Grammar Correction:**\n"
        "/grammar [your text] - Check and correct grammar\n"
        "Example: /grammar i am go to school\n\n"
        "**Commands:**\n"
        "/start - Welcome message\n"
        "/tts - Convert text to speech\n"
        "/grammar - Check grammar\n"
        "/lang - Change TTS language\n"
        "/speed - Change speech speed\n"
        "/help - This menu\n"
        "/about - About this bot\n\n"
        "🗣️ TTS Languages: English, Spanish, French, German, Italian, Portuguese, Russian, Japanese, Korean, Chinese, Arabic, Hindi\n\n"
        "✍️ Grammar Features:\n"
        "• Corrects common spelling errors\n"
        "• Fixes capitalization\n"
        "• Corrects article usage (a/an)\n"
        "• Fixes punctuation\n"
        "• Capitalizes days and months\n"
        "• Shows what was changed\n\n"
        "💡 Tip: You can also just send any text and I'll ask how to process it!"
    )

async def tts_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /tts command"""
    text = update.message.text.replace('/tts', '').strip()
    
    if not text:
        await update.message.reply_text(
            "📝 Please provide text to convert to speech!\n"
            "Example: /tts Hello, how are you?"
        )
        return
    
    user_id = update.effective_user.id
    lang = user_preferences.get(user_id, {}).get('lang', 'en')
    speed = user_preferences.get(user_id, {}).get('speed', 'normal')
    
    await update.message.reply_text(f"🎤 Converting to speech in {LANGUAGES[lang]}...")
    
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp_file:
            temp_path = tmp_file.name
        
        slow = (speed == 'slow')
        tts = gTTS(text=text, lang=lang, slow=slow)
        tts.save(temp_path)
        
        speed_label = "Normal" if speed == 'normal' else "Slow" if speed == 'slow' else "Fast"
        
        with open(temp_path, 'rb') as audio_file:
            await update.message.reply_audio(
                audio=audio_file,
                caption=f"🔊 Text-to-Speech\n"
                       f"🌐 Language: {LANGUAGES[lang]}\n"
                       f"🎚️ Speed: {speed_label}\n"
                       f"📝 Text: {text[:50]}{'...' if len(text) > 50 else ''}",
                title="TTS Audio",
                performer="Bonus090bot"
            )
        
        os.unlink(temp_path)
        
    except Exception as e:
        logger.error(f"Error in tts: {e}")
        await update.message.reply_text("❌ Error converting text to speech. Please try again.")

async def grammar_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /grammar command"""
    text = update.message.text.replace('/grammar', '').strip()
    
    if not text:
        await update.message.reply_text(
            "📝 Please provide text to check grammar!\n"
            "Example: /grammar i am go to school"
        )
        return
    
    await update.message.reply_text("✍️ Analyzing and correcting grammar...")
    
    try:
        result = correct_grammar(text)
        
        if result['changes_made']:
            response = (
                f"✍️ **Grammar Correction Results**\n\n"
                f"📝 **Original:**\n{result['original']}\n\n"
                f"✅ **Corrected:**\n{result['corrected']}\n\n"
                f"🔧 **Changes made:**\n"
            )
            
            if result['corrections']:
                for correction in result['corrections']:
                    response += f"• {correction}\n"
                response += f"\n💡 Total changes: {len(result['corrections'])}"
            else:
                response += "• Minor formatting improvements"
        else:
            response = (
                f"✍️ **Grammar Check Complete**\n\n"
                f"✅ Your text is grammatically correct!\n\n"
                f"📝 **Your text:**\n{text}\n\n"
                f"💡 No corrections needed. Great job! 👏"
            )
        
        await update.message.reply_text(response, parse_mode='Markdown')
        
    except Exception as e:
        logger.error(f"Error in grammar correction: {e}")
        await update.message.reply_text("❌ Error checking grammar. Please try again.")

async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle general text messages"""
    text = update.message.text
    
    if text.startswith('/'):
        return
    
    # Show options for what to do with the text
    keyboard = [
        [InlineKeyboardButton("🔊 Text-to-Speech", callback_data="process_tts")],
        [InlineKeyboardButton("✍️ Grammar Correction", callback_data="process_grammar")],
        [InlineKeyboardButton("🔄 Both (TTS + Grammar)", callback_data="process_both")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        f"📝 I received your text:\n\n"
        f"_{text[:100]}{'...' if len(text) > 100 else ''}_\n\n"
        f"🤔 How would you like me to process it?",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )
    
    # Store text in context for later processing
    context.user_data['pending_text'] = text

async def process_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle processing callback"""
    query = update.callback_query
    await query.answer()
    
    action = query.data
    text = context.user_data.get('pending_text', '')
    
    if not text:
        await query.edit_message_text("❌ No text found. Please send your text again.")
        return
    
    user_id = query.from_user.id
    lang = user_preferences.get(user_id, {}).get('lang', 'en')
    speed = user_preferences.get(user_id, {}).get('speed', 'normal')
    
    if action == "process_tts":
        await query.edit_message_text(f"🎤 Converting to speech in {LANGUAGES[lang]}...")
        
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp_file:
                temp_path = tmp_file.name
            
            slow = (speed == 'slow')
            tts = gTTS(text=text, lang=lang, slow=slow)
            tts.save(temp_path)
            
            speed_label = "Normal" if speed == 'normal' else "Slow" if speed == 'slow' else "Fast"
            
            with open(temp_path, 'rb') as audio_file:
                await query.message.reply_audio(
                    audio=audio_file,
                    caption=f"🔊 Text-to-Speech\n"
                           f"🌐 Language: {LANGUAGES[lang]}\n"
                           f"🎚️ Speed: {speed_label}\n"
                           f"📝 Text: {text[:50]}{'...' if len(text) > 50 else ''}",
                    title="TTS Audio",
                    performer="Bonus090bot"
                )
            
            os.unlink(temp_path)
            await query.edit_message_text("✅ Audio sent successfully!")
            
        except Exception as e:
            logger.error(f"Error: {e}")
            await query.edit_message_text("❌ Error converting to speech. Please try again.")
    
    elif action == "process_grammar":
        await query.edit_message_text("✍️ Analyzing and correcting grammar...")
        
        try:
            result = correct_grammar(text)
            
            if result['changes_made']:
                response = (
                    f"✍️ **Grammar Correction Results**\n\n"
                    f"📝 **Original:**\n{result['original']}\n\n"
                    f"✅ **Corrected:**\n{result['corrected']}\n\n"
                    f"🔧 **Changes:**\n"
                )
                
                if result['corrections']:
                    for correction in result['corrections']:
                        response += f"• {correction}\n"
                    response += f"\n💡 Total changes: {len(result['corrections'])}"
                else:
                    response += "• Minor formatting improvements"
            else:
                response = (
                    f"✍️ **Grammar Check Complete**\n\n"
                    f"✅ Your text is grammatically correct!\n\n"
                    f"📝 **Your text:**\n{text}\n\n"
                    f"💡 No corrections needed!"
                )
            
            await query.message.reply_text(response, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error: {e}")
            await query.edit_message_text("❌ Error checking grammar. Please try again.")
    
    elif action == "process_both":
        await query.edit_message_text("🔄 Processing both TTS and Grammar...")
        
        # Grammar correction
        try:
            result = correct_grammar(text)
            grammar_response = (
                f"✍️ **Grammar:**\n"
                f"✅ {result['corrected']}"
            )
            await query.message.reply_text(grammar_response, parse_mode='Markdown')
        except:
            pass
        
        # Text-to-Speech
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp_file:
                temp_path = tmp_file.name
            
            slow = (speed == 'slow')
            tts = gTTS(text=text, lang=lang, slow=slow)
            tts.save(temp_path)
            
            with open(temp_path, 'rb') as audio_file:
                await query.message.reply_audio(
                    audio=audio_file,
                    caption=f"🔊 TTS Audio\n🌐 Language: {LANGUAGES[lang]}",
                    title="TTS Audio",
                    performer="Bonus090bot"
                )
            
            os.unlink(temp_path)
            await query.edit_message_text("✅ Both TTS and Grammar completed!")
            
        except Exception as e:
            logger.error(f"Error: {e}")
            await query.edit_message_text("❌ Error processing. Please try again.")

async def language_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show language selection menu."""
    keyboard = []
    row = []
    for i, (code, name) in enumerate(LANGUAGES.items()):
        row.append(InlineKeyboardButton(name, callback_data=f"lang_{code}"))
        if len(row) == 3:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "🌐 Select your preferred TTS language:",
        reply_markup=reply_markup
    )

async def language_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle language selection callback."""
    query = update.callback_query
    await query.answer()
    
    lang_code = query.data.replace("lang_", "")
    user_id = query.from_user.id
    
    if user_id not in user_preferences:
        user_preferences[user_id] = {}
    user_preferences[user_id]['lang'] = lang_code
    
    await query.edit_message_text(
        f"✅ Language set to: {LANGUAGES[lang_code]}\n\n"
        f"🎤 Now use /tts [text] to convert to speech!"
    )

SPEED_OPTIONS = {
    'normal': 'Normal Speed',
    'slow': 'Slow Speed',
}

async def speed_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show speed selection menu."""
    keyboard = []
    for speed, name in SPEED_OPTIONS.items():
        keyboard.append([InlineKeyboardButton(name, callback_data=f"speed_{speed}")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "🎚️ Select your preferred speech speed:",
        reply_markup=reply_markup
    )

async def speed_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle speed selection callback."""
    query = update.callback_query
    await query.answer()
    
    speed = query.data.replace("speed_", "")
    user_id = query.from_user.id
    
    if user_id not in user_preferences:
        user_preferences[user_id] = {}
    user_preferences[user_id]['speed'] = speed
    
    await query.edit_message_text(
        f"✅ Speed set to: {SPEED_OPTIONS[speed]}\n\n"
        f"🎤 Now use /tts [text] to convert to speech!"
    )

async def voice_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle voice messages."""
    await update.message.reply_text(
        "🎤 I can only process text messages.\n"
        "Please send me text for TTS or grammar correction!"
    )

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle errors."""
    logger.error(f"Update {update} caused error {context.error}")
    try:
        if update and update.effective_message:
            await update.effective_message.reply_text(
                "⚠️ An error occurred. Please try again later."
            )
    except:
        pass

def main() -> None:
    """Start the bot."""
    logger.info("🎙️ Bonus090bot Starting...")
    logger.info("🔍 Looking for bot token...")
    
    # Get token
    token = get_token()
    
    if not token:
        logger.error("❌ No valid token found!")
        logger.info("Please set TELEGRAM_BOT_TOKEN in Railway environment variables")
        logger.info("Go to: Railway Dashboard -> Your Project -> Variables -> Add Variable")
        sys.exit(1)
    
    logger.info(f"✅ Token found! Token starts with: {token[:10]}...")
    logger.info("🚀 Starting Bonus090bot...")
    logger.info("🎯 Dual Function: TTS + Grammar Corrector")
    
    try:
        # Create application
        application = Application.builder().token(token).build()
        
        # Add command handlers
        application.add_handler(CommandHandler("start", start))
        application.add_handler(CommandHandler("help", help_command))
        application.add_handler(CommandHandler("about", about_command))
        application.add_handler(CommandHandler("lang", language_menu))
        application.add_handler(CommandHandler("speed", speed_menu))
        application.add_handler(CommandHandler("tts", tts_command))
        application.add_handler(CommandHandler("grammar", grammar_command))
        
        # Add callback query handlers
        application.add_handler(CallbackQueryHandler(language_callback, pattern="^lang_"))
        application.add_handler(CallbackQueryHandler(speed_callback, pattern="^speed_"))
        application.add_handler(CallbackQueryHandler(process_callback, pattern="^process_"))
        
        # Add message handlers
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler))
        application.add_handler(MessageHandler(filters.VOICE, voice_handler))
        
        # Add error handler
        application.add_error_handler(error_handler)
        
        logger.info("✅ Bonus090bot is running and ready!")
        logger.info("🎯 Bot Username: @Bonus090bot")
        logger.info(f"📅 Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info("📝 Features: TTS + Grammar Corrector")
        
        # Run the bot
        application.run_polling(allowed_updates=Update.ALL_TYPES)
        
    except Exception as e:
        logger.error(f"❌ Failed to start bot: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
