# ============ WINDOWS COMPATIBLE BOT CODE ============
import logging
import random
import sqlite3
from datetime import datetime

# For Windows compatibility
try:
    from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
    from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
except ImportError:
    print("ERROR: Install python-telegram-bot first!")
    print("Open CMD and run: pip install python-telegram-bot")
    exit()

# ========== CONFIG - CHANGE THESE ==========
BOT_TOKEN = "8008829911:AAGM0R6cIetY_tPDnzrkE2cuaoCiA5up8KQ"  # From @BotFather
ADMIN_ID = 6666083091  # Your ID from @userinfobot
BOT_USERNAME = "UserToNum"  # Without @

# Your channels (REPLACE THESE!)
CHANNELS = [
    {"name": "📢 Main", "link": "https://t.me/yourchannel1", "id": "@yourchannel1"},
    {"name": "💬 Group", "link": "https://t.me/yourchannel2", "id": "@yourchannel2"},
    {"name": "📰 News", "link": "https://t.me/yourchannel3", "id": "@yourchannel3"},
]
# ===========================================

# Setup for Windows
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# Database setup for Windows
DB_NAME = "bot_users.db"

def setup_db():
    """Create database - Works on Windows"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (user_id INT PRIMARY KEY, 
                  username TEXT,
                  referrals INT DEFAULT 0,
                  channels_joined INT DEFAULT 0,
                  access INT DEFAULT 0)''')
    conn.commit()
    conn.close()
    print("[Windows] Database created: bot_users.db")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/start command handler"""
    user = update.effective_user
    setup_db()
    
    # Connect to DB
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # Check if user exists
    c.execute("SELECT * FROM users WHERE user_id = ?", (user.id,))
    if not c.fetchone():
        c.execute("INSERT INTO users (user_id, username) VALUES (?, ?)", 
                  (user.id, user.username))
        print(f"[Windows] New user: {user.id}")
    
    conn.commit()
    conn.close()
    
    # Show menu
    await show_menu(update, user.id)

async def show_menu(update: Update, user_id: int):
    """Show main menu"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT referrals, channels_joined, access FROM users WHERE user_id = ?", (user_id,))
    data = c.fetchone() or (0, 0, 0)
    conn.close()
    
    refs, channels, access = data
    
    msg = f"""
🤖 *Indian Number Bot* (Windows Version)

*Requirements:*
1. Join 3 Channels: {channels}/3
2. Invite 5 Friends: {refs}/5

{'🎉 ACCESS GRANTED!' if access else '⏳ Complete requirements!'}
"""
    
    # Create buttons
    buttons = []
    if not access:
        buttons.append([InlineKeyboardButton("✅ Join Channels", callback_data="channels")])
        buttons.append([InlineKeyboardButton("👥 My Referrals", callback_data="referrals")])
    else:
        buttons.append([InlineKeyboardButton("📞 Generate Number", callback_data="generate")])
    
    buttons.append([InlineKeyboardButton("🔄 Refresh", callback_data="refresh")])
    
    keyboard = InlineKeyboardMarkup(buttons)
    
    if update.callback_query:
        await update.callback_query.edit_message_text(msg, reply_markup=keyboard, parse_mode='Markdown')
    else:
        await update.message.reply_text(msg, reply_markup=keyboard, parse_mode='Markdown')

async def button_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle button clicks"""
    query = update.callback_query
    await query.answer()
    
    if query.data == "channels":
        await show_channel_buttons(query)
    elif query.data == "referrals":
        await show_ref_stats(query)
    elif query.data == "generate":
        await make_number(query)
    elif query.data == "refresh":
        await show_menu(update, query.from_user.id)
    elif query.data == "verify":
        await mark_joined(query)

async def show_channel_buttons(query):
    """Show channel join buttons"""
    buttons = []
    for chan in CHANNELS:
        buttons.append([InlineKeyboardButton(f"Join {chan['name']}", url=chan['link'])])
    
    buttons.append([InlineKeyboardButton("✅ I Joined All", callback_data="verify")])
    buttons.append([InlineKeyboardButton("🔙 Back", callback_data="refresh")])
    
    keyboard = InlineKeyboardMarkup(buttons)
    
    await query.edit_message_text(
        "📢 *Join These 3 Channels:*\n\n1. Main Channel\n2. Discussion\n3. News\n\nClick buttons to join, then verify!",
        reply_markup=keyboard,
        parse_mode='Markdown'
    )

async def mark_joined(query):
    """Mark channels as joined"""
    user_id = query.from_user.id
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("UPDATE users SET channels_joined = 3 WHERE user_id = ?", (user_id,))
    
    # Check if all requirements met
    c.execute("SELECT referrals FROM users WHERE user_id = ?", (user_id,))
    refs = c.fetchone()[0]
    
    if refs >= 5:
        c.execute("UPDATE users SET access = 1 WHERE user_id = ?", (user_id,))
        msg = "✅ All done! You can generate numbers now!"
    else:
        msg = "✅ Channels verified! Need 5 referrals."
    
    conn.commit()
    conn.close()
    
    await query.edit_message_text(msg, parse_mode='Markdown')

async def show_ref_stats(query):
    """Show referral stats"""
    user_id = query.from_user.id
    ref_code = f"REF{user_id}{random.randint(1000, 9999)}"
    share_link = f"https://t.me/{BOT_USERNAME}?start=ref_{ref_code}"
    
    msg = f"""
👥 *Your Referrals*

🔗 Your Code: `{ref_code}`
📤 Share: {share_link}

Need 5 referrals to unlock!
"""
    
    buttons = [
        [InlineKeyboardButton("📤 Share Link", callback_data="share")],
        [InlineKeyboardButton("🔙 Back", callback_data="refresh")]
    ]
    keyboard = InlineKeyboardMarkup(buttons)
    
    await query.edit_message_text(msg, reply_markup=keyboard, parse_mode='Markdown')

async def make_number(query):
    """Generate fake Indian number"""
    # Generate Indian number
    prefixes = ['70', '77', '78', '79', '80', '81', '82', '83', '84', '85', 
                '86', '87', '88', '89', '90', '91', '92', '93', '94', '95', 
                '96', '97', '98', '99']
    prefix = random.choice(prefixes)
    number = f"+91 {prefix} {random.randint(1000, 9999)} {random.randint(100, 999)}"
    
    msg = f"""
📞 *Generated Number (FAKE)*

🇮🇳 `{number}`
🏙️ {random.choice(['Delhi', 'Mumbai', 'Bangalore', 'Chennai'])}
🕐 {datetime.now().strftime('%H:%M')}

⚠️ *This is a RANDOM fake number!*
"""
    
    buttons = [
        [InlineKeyboardButton("🔄 Generate Another", callback_data="generate")],
        [InlineKeyboardButton("🏠 Main Menu", callback_data="refresh")]
    ]
    keyboard = InlineKeyboardMarkup(buttons)
    
    await query.edit_message_text(msg, reply_markup=keyboard, parse_mode='Markdown')

async def admin_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin command"""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ Access denied!")
        return
    
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM users")
    total = c.fetchone()[0]
    conn.close()
    
    await update.message.reply_text(f"📊 Total users: {total}")

def main():
    """Start bot - Windows compatible"""
    print("=" * 50)
    print("🤖 INDIAN NUMBER BOT - WINDOWS VERSION")
    print("=" * 50)
    
    # Check token
    if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        print("\n❌ ERROR: You forgot to add your bot token!")
        print("1. Get token from @BotFather")
        print("2. Edit bot.py file")
        print("3. Replace: BOT_TOKEN = 'YOUR_ACTUAL_TOKEN'")
        input("\nPress Enter to exit...")
        return
    
    # Create app
    app = Application.builder().token(BOT_TOKEN).build()
    
    # Add handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("admin", admin_cmd))
    app.add_handler(CallbackQueryHandler(button_click))
    
    # Start
    print(f"\n✅ Bot configured for Windows")
    print(f"📁 Database: {DB_NAME}")
    print(f"📢 Channels: {len(CHANNELS)}")
    print("\n🚀 Starting bot... (Press Ctrl+C to stop)")
    print("-" * 50)
    
    app.run_polling()

if __name__ == "__main__":
    main()
    