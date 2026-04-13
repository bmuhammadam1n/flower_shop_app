import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.ext import ContextTypes
from store.models import Product, Category, ContactMessage
from . import MINI_APP_URL

logger = logging.getLogger(__name__)

# User state tracking (simple in-memory)
user_states = {}


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    user = update.effective_user
    
    welcome_text = (
        f"🌸 *Welcome to Flower Shop, {user.first_name}!* 🌸\n\n"
        f"Browse our beautiful collection of artificial flowers and souvenirs.\n\n"
        f"*Tap the button below to open our shop!*"
    )
    
    # Keyboard with Mini App button
    keyboard = [
        [
            InlineKeyboardButton(
                "🌸 Open Flower Shop", 
                web_app=WebAppInfo(url=MINI_APP_URL)
            )
        ],
        [
            InlineKeyboardButton("🌺 Browse Products", callback_data="menu_products"),
            InlineKeyboardButton("📂 Categories", callback_data="menu_categories"),
        ],
        [
            InlineKeyboardButton("🔍 Search", callback_data="menu_search"),
            InlineKeyboardButton("📬 Contact Us", callback_data="menu_contact"),
        ],
        [
            InlineKeyboardButton("❓ Help", callback_data="menu_help"),
        ],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        welcome_text,
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )
    
    # Reset user state
    chat_id = update.effective_chat.id
    if chat_id in user_states:
        del user_states[chat_id]


async def products_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /products command"""
    products = Product.objects.filter(is_available=True).order_by('-created_at')[:20]
    
    if not products:
        await update.message.reply_text("🌸 No products available yet. Check back soon!")
        return
    
    text = f"🌺 *Our Products* ({products.count()} total)\n\n"
    
    for product in products[:5]:
        price = f"${product.price}" if product.price else "Contact for price"
        text += f"*{product.name}*\n"
        text += f"📂 {product.category.name}\n"
        text += f"💰 {price}\n\n"
    
    keyboard = [[InlineKeyboardButton("🌸 Open Full Shop", web_app=WebAppInfo(url=MINI_APP_URL))]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')


async def categories_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /categories command"""
    categories = Category.objects.all().order_by('name')
    
    if not categories:
        await update.message.reply_text("📂 No categories available yet.")
        return
    
    text = "📂 *Product Categories*\n\n"
    
    keyboard = []
    for category in categories:
        product_count = category.products.filter(is_available=True).count()
        text += f"• *{category.name}* ({product_count} products)\n"
        keyboard.append([InlineKeyboardButton(
            f"🌸 {category.name}", 
            callback_data=f"category_{category.slug}"
        )])
    
    keyboard.append([InlineKeyboardButton("🌸 Open Full Shop", web_app=WebAppInfo(url=MINI_APP_URL))])
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')


async def search_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /search command"""
    chat_id = update.effective_chat.id
    
    user_states[chat_id] = {'action': 'search'}
    
    await update.message.reply_text(
        "🔍 *Search Products*\n\n"
        "Type your search query (e.g., 'rose', 'vase', 'souvenir'):\n\n"
        "Or tap /cancel to go back.",
        parse_mode='Markdown'
    )


async def contact_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /contact command"""
    contact_text = (
        "📬 *Contact Us*\n\n"
        "We'd love to hear from you!\n\n"
        "*Contact Options:*\n"
        "📧 Email: info@flowershop.com\n"
        "📱 Telegram: @flower_shop_support\n\n"
        "*Or send us a message right here!*\n"
        "Just type your message and we'll get back to you within 24 hours. 🌸"
    )
    
    keyboard = [
        [InlineKeyboardButton("✉️ Send Message", callback_data="contact_send")],
        [InlineKeyboardButton("🌸 Open Shop", web_app=WebAppInfo(url=MINI_APP_URL))],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        contact_text,
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )
    
    user_states[update.effective_chat.id] = {'action': 'contact_message'}


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command"""
    help_text = (
        "❓ *Help - Available Commands*\n\n"
        "/start - Welcome message and main menu\n"
        "/products - Browse all available products\n"
        "/categories - View product categories\n"
        "/search - Search for specific products\n"
        "/contact - Get in touch with us\n"
        "/help - Show this help message\n\n"
        "🌸 *Or tap the button below to open our full shop!*"
    )
    
    keyboard = [
        [InlineKeyboardButton("🌸 Open Flower Shop", web_app=WebAppInfo(url=MINI_APP_URL))],
        [InlineKeyboardButton("🏠 Main Menu", callback_data="menu_start")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        help_text,
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )


async def handle_callback_query(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle button clicks"""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    chat_id = query.message.chat_id
    
    if data == "menu_start":
        await start_command(update, context)
    elif data == "menu_products":
        await products_command(update, context)
    elif data == "menu_categories":
        await categories_command(update, context)
    elif data == "menu_search":
        user_states[chat_id] = {'action': 'search'}
        await query.message.edit_text(
            "🔍 *Search Products*\n\nType your search query:",
            parse_mode='Markdown'
        )
    elif data == "menu_contact":
        await contact_command(update, context)
    elif data == "menu_help":
        await help_command(update, context)
    elif data == "contact_send":
        user_states[chat_id] = {'action': 'contact_message'}
        await query.message.edit_text(
            "✍️ *Send us a message*\n\nType your message below:",
            parse_mode='Markdown'
        )
    elif data.startswith("category_"):
        slug = data.replace("category_", "")
        try:
            category = Category.objects.get(slug=slug)
            products = category.products.filter(is_available=True)[:10]
            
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
            
            keyboard = [[InlineKeyboardButton("🔙 Back to Categories", callback_data="menu_categories")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.message.edit_text(text, reply_markup=reply_markup, parse_mode='Markdown')
            
        except Category.DoesNotExist:
            await query.message.reply_text("❌ Category not found.")


async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle regular text messages"""
    from django.db.models import Q
    
    chat_id = update.effective_chat.id
    user = update.effective_user
    text = update.message.text.strip()
    
    state = user_states.get(chat_id, {})
    action = state.get('action')
    
    if action == 'search':
        products = Product.objects.filter(
            is_available=True
        ).filter(
            Q(name__icontains=text) | 
            Q(description__icontains=text) |
            Q(category__name__icontains=text)
        )[:10]
        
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
            await update.message.reply_text(
                f"😔 No products found for '{text}'.\n\nTry different keywords or browse /categories",
                parse_mode='Markdown'
            )
    
    elif action == 'contact_message':
        ContactMessage.objects.create(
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
            "✅ *Message received!* 🌸\n\n"
            "Thank you for contacting us. We'll get back to you within 24 hours.\n\n"
            "Tap below to return to the main menu.",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    
    else:
        await update.message.reply_text(
            "🤔 I didn't understand that.\n\n"
            "Try one of these commands:\n"
            "/start - Main menu\n"
            "/products - Browse products\n"
            "/categories - View categories\n"
            "/search - Search products\n"
            "/contact - Contact us\n"
            "/help - Get help",
            parse_mode='Markdown'
        )