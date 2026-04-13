#!/usr/bin/env python
"""
Standalone script to run the Telegram bot.
Run with: python run_bot.py
"""

import os
import django
import asyncio
import logging

# Setup Django FIRST
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

# Import asgiref for sync_to_async
from asgiref.sync import sync_to_async

# Now import Telegram bot components
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
    MessageHandler,
    filters,
)
from store.models import Product, Category, ContactMessage
from django.db.models import Q

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Bot configuration
BOT_TOKEN = "8209937028:AAGYXVYvWBJ_rWTfLl9_ELKK43uAJAVwxHE"
MINI_APP_URL = "https://brown-experts-hug.loca.lt"

BOT_COMMANDS = [
    ('start', 'Welcome message and main menu'),
    ('products', 'Browse all products'),
    ('categories', 'View product categories'),
    ('search', 'Search for products'),
    ('contact', 'Get in touch with us'),
    ('help', 'Show available commands'),
]

# User state tracking
user_states = {}


# ==================== ASYNC COMMAND HANDLERS ====================
# NOTE: All handlers now accept optional 'message' parameter for callback queries

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE, message=None):
    """Handle /start command"""
    user = update.effective_user
    msg = message or update.message  # Use provided message or fallback
    
    welcome_text = (
        f"🌸 *Welcome to Flower Shop, {user.first_name}!* 🌸\n\n"
        f"Browse our beautiful collection of artificial flowers and souvenirs.\n\n"
        f"*Tap the button below to open our shop!*"
    )
    
    keyboard = [
        [InlineKeyboardButton("🌸 Open Flower Shop", web_app=WebAppInfo(url=MINI_APP_URL))],
        [
            InlineKeyboardButton("🌺 Browse Products", callback_data="menu_products"),
            InlineKeyboardButton("📂 Categories", callback_data="menu_categories"),
        ],
        [
            InlineKeyboardButton("🔍 Search", callback_data="menu_search"),
            InlineKeyboardButton("📬 Contact Us", callback_data="menu_contact"),
        ],
        [InlineKeyboardButton("❓ Help", callback_data="menu_help")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await msg.reply_text(welcome_text, reply_markup=reply_markup, parse_mode='Markdown')
    
    chat_id = update.effective_chat.id
    if chat_id in user_states:
        del user_states[chat_id]


async def products_command(update: Update, context: ContextTypes.DEFAULT_TYPE, message=None):
    """Handle /products command"""
    msg = message or update.message
    
    # Use select_related to prefetch category, wrap with sync_to_async
    products = await sync_to_async(list)(
        Product.objects.filter(is_available=True)
        .select_related('category')
        .order_by('-created_at')[:20]
    )
    
    if not products:
        await msg.reply_text("🌸 No products available yet. Check back soon!")
        return
    
    text = f"🌺 *Our Products* ({len(products)} total)\n\n"
    for product in products[:5]:
        price = f"${product.price}" if product.price else "Contact for price"
        text += f"*{product.name}*\n📂 {product.category.name}\n💰 {price}\n\n"
    
    keyboard = [[InlineKeyboardButton("🌸 Open Full Shop", web_app=WebAppInfo(url=MINI_APP_URL))]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await msg.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')


async def categories_command(update: Update, context: ContextTypes.DEFAULT_TYPE, message=None):
    """Handle /categories command"""
    msg = message or update.message
    
    categories = await sync_to_async(list)(Category.objects.all().order_by('name'))
    
    if not categories:
        await msg.reply_text("📂 No categories available yet.")
        return
    
    text = "📂 *Product Categories*\n\n"
    keyboard = []
    
    for category in categories:
        product_count = await sync_to_async(
            lambda c=category: c.products.filter(is_available=True).count()
        )()
        text += f"• *{category.name}* ({product_count} products)\n"
        keyboard.append([InlineKeyboardButton(f"🌸 {category.name}", callback_data=f"category_{category.slug}")])
    
    keyboard.append([InlineKeyboardButton("🌸 Open Full Shop", web_app=WebAppInfo(url=MINI_APP_URL))])
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await msg.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')


async def search_command(update: Update, context: ContextTypes.DEFAULT_TYPE, message=None):
    """Handle /search command"""
    msg = message or update.message
    chat_id = update.effective_chat.id
    user_states[chat_id] = {'action': 'search'}
    
    await msg.reply_text(
        "🔍 *Search Products*\n\nType your search query (e.g., 'rose', 'vase'):",
        parse_mode='Markdown'
    )


async def contact_command(update: Update, context: ContextTypes.DEFAULT_TYPE, message=None):
    """Handle /contact command"""
    msg = message or update.message
    
    contact_text = (
        "📬 *Contact Us*\n\n"
        "We'd love to hear from you!\n\n"
        "*Or send us a message right here!*\n"
        "Just type your message and we'll get back to you within 24 hours. 🌸"
    )
    
    keyboard = [
        [InlineKeyboardButton("✉️ Send Message", callback_data="contact_send")],
        [InlineKeyboardButton("🌸 Open Shop", web_app=WebAppInfo(url=MINI_APP_URL))],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await msg.reply_text(contact_text, reply_markup=reply_markup, parse_mode='Markdown')
    user_states[update.effective_chat.id] = {'action': 'contact_message'}


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE, message=None):
    """Handle /help command"""
    msg = message or update.message
    
    help_text = (
        "❓ *Help - Available Commands*\n\n"
        "/start - Welcome message\n"
        "/products - Browse products\n"
        "/categories - View categories\n"
        "/search - Search products\n"
        "/contact - Contact us\n"
        "/help - This help message\n\n"
        "🌸 *Or tap below to open our full shop!*"
    )
    
    keyboard = [
        [InlineKeyboardButton("🌸 Open Flower Shop", web_app=WebAppInfo(url=MINI_APP_URL))],
        [InlineKeyboardButton("🏠 Main Menu", callback_data="menu_start")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await msg.reply_text(help_text, reply_markup=reply_markup, parse_mode='Markdown')


async def handle_callback_query(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle button clicks - PASS query.message to commands"""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    chat_id = query.message.chat_id
    
    # KEY FIX: Pass query.message as the 'message' parameter
    if data == "menu_start":
        await start_command(update, context, message=query.message)
    elif data == "menu_products":
        await products_command(update, context, message=query.message)
    elif data == "menu_categories":
        await categories_command(update, context, message=query.message)
    elif data == "menu_search":
        user_states[chat_id] = {'action': 'search'}
        await query.message.edit_text("🔍 *Search Products*\n\nType your search query:", parse_mode='Markdown')
    elif data == "menu_contact":
        await contact_command(update, context, message=query.message)
    elif data == "menu_help":
        await help_command(update, context, message=query.message)
    elif data == "contact_send":
        user_states[chat_id] = {'action': 'contact_message'}
        await query.message.edit_text("✍️ *Send us a message*\n\nType your message below:", parse_mode='Markdown')
    elif data.startswith("category_"):
        slug = data.replace("category_", "")
        try:
            category = await sync_to_async(Category.objects.get)(slug=slug)
            products = await sync_to_async(list)(
                category.products.filter(is_available=True)
                .select_related('category')[:10]
            )
            
            text = f"📂 *{category.name}*\n"
            if category.description:
                text += f"_{category.description}_\n\n"
            text += f"\n*Products in this category:*\n\n"
            
            if products:
                for product in products:
                    price = f"${product.price}" if product.price else "Contact for price"
                    text += f"• *{product.name}* - {price}\n"
            else:
                text += "No products in this category yet."
            
            keyboard = [[InlineKeyboardButton("🔙 Back", callback_data="menu_categories")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.message.edit_text(text, reply_markup=reply_markup, parse_mode='Markdown')
        except Category.DoesNotExist:
            await query.message.reply_text("❌ Category not found.")


async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle regular text messages"""
    chat_id = update.effective_chat.id
    user = update.effective_user
    text = update.message.text.strip()
    
    state = user_states.get(chat_id, {})
    action = state.get('action')
    
    if action == 'search':
        products = await sync_to_async(list)(
            Product.objects.filter(is_available=True)
            .select_related('category')
            .filter(
                Q(name__icontains=text) | 
                Q(description__icontains=text) | 
                Q(category__name__icontains=text)
            )[:10]
        )
        
        if chat_id in user_states:
            del user_states[chat_id]
        
        if products:
            result_text = f"🔍 *Search Results for '{text}'* ({len(products)} found)\n\n"
            for product in products:
                price = f"${product.price}" if product.price else "Contact for price"
                result_text += f"*{product.name}*\n📂 {product.category.name}\n💰 {price}\n\n"
            
            keyboard = [[InlineKeyboardButton("🌸 Open Full Shop", web_app=WebAppInfo(url=MINI_APP_URL))]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            await update.message.reply_text(result_text, reply_markup=reply_markup, parse_mode='Markdown')
        else:
            await update.message.reply_text(f"😔 No products found for '{text}'.", parse_mode='Markdown')
    
    elif action == 'contact_message':
        await sync_to_async(ContactMessage.objects.create)(
            name=f"{user.first_name} {user.last_name or ''}".strip() or user.username,
            email='',
            phone='',
            subject='Telegram Bot Inquiry',
            message=f"[Telegram] User @{user.username} (ID: {user.id}):\n\n{text}"
        )
        
        if chat_id in user_states:
            del user_states[chat_id]
        
        keyboard = [[InlineKeyboardButton("🏠 Main Menu", callback_data="menu_start")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "✅ *Message received!* 🌸\n\nWe'll get back to you within 24 hours.",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    else:
        await update.message.reply_text(
            "🤔 Try: /start, /products, /categories, /search, /contact, /help",
            parse_mode='Markdown'
        )


# ==================== ERROR HANDLER ====================

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Log errors"""
    logger.error(f"Update {update} caused error: {context.error}", exc_info=context.error)


# ==================== MAIN FUNCTION ====================

def main():
    """Run the Telegram bot"""
    print("🤖 Starting Flower Shop Telegram Bot...")
    print(f"Bot token: {BOT_TOKEN[:10]}...")
    
    # Create application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Register handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("products", products_command))
    application.add_handler(CommandHandler("categories", categories_command))
    application.add_handler(CommandHandler("search", search_command))
    application.add_handler(CommandHandler("contact", contact_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CallbackQueryHandler(handle_callback_query))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message))
    
    # Register error handler
    application.add_error_handler(error_handler)
    
    # Set commands
    async def setup_commands():
        await application.bot.set_my_commands(BOT_COMMANDS)
    
    # Run setup in event loop
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    try:
        loop.run_until_complete(setup_commands())
        print("✅ Bot initialized. Waiting for messages...")
        
        # Start polling
        application.run_polling(drop_pending_updates=True)
    except KeyboardInterrupt:
        print("\n🛑 Bot stopped by user")
    finally:
        loop.close()


if __name__ == "__main__":
    main()