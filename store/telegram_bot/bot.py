import logging
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
    MessageHandler,
    filters,
)
from . import TELEGRAM_BOT_TOKEN, BOT_COMMANDS
from .handlers import (
    start_command,
    products_command,
    categories_command,
    search_command,
    contact_command,
    help_command,
    handle_callback_query,
    handle_text_message,
)

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


class FlowerShopBot:
    """Telegram bot for Flower Shop catalog"""
    
    def __init__(self, token=None):
        self.token = token or TELEGRAM_BOT_TOKEN
        self.application = None
        
    def setup(self):
        """Initialize the bot application"""
        # Create application
        self.application = Application.builder().token(self.token).build()
        
        # Register command handlers
        self.application.add_handler(CommandHandler("start", start_command))
        self.application.add_handler(CommandHandler("products", products_command))
        self.application.add_handler(CommandHandler("categories", categories_command))
        self.application.add_handler(CommandHandler("search", search_command))
        self.application.add_handler(CommandHandler("contact", contact_command))
        self.application.add_handler(CommandHandler("help", help_command))
        
        # Register callback query handler (for buttons)
        self.application.add_handler(CallbackQueryHandler(handle_callback_query))
        
        # Register text message handler (for search input)
        self.application.add_handler(MessageHandler(
            filters.TEXT & ~filters.COMMAND, 
            handle_text_message
        ))
        
        logger.info("✅ FlowerShopBot initialized")
        
    def start_polling(self):
        """Start the bot - blocking call"""
        if not self.application:
            self.setup()
        
        # Set bot commands (sync version)
        import asyncio
        asyncio.run(self.application.bot.set_my_commands(
            [(cmd, desc) for cmd, desc in BOT_COMMANDS.items()]
        ))
        
        logger.info("🤖 FlowerShopBot starting...")
        # run_polling() is blocking and handles its own event loop
        self.application.run_polling(
            drop_pending_updates=True,
        )
    
    def stop(self):
        """Stop the bot"""
        if self.application:
            self.application.stop()
            logger.info("🛑 FlowerShopBot stopped")


# Create bot instance
bot = FlowerShopBot()