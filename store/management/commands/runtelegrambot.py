from django.core.management.base import BaseCommand
from store.telegram_bot.bot import bot


class Command(BaseCommand):
    help = 'Run the Telegram bot for Flower Shop'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('🤖 Starting Flower Shop Telegram Bot...'))
        self.stdout.write(f'Bot token: {bot.token[:10]}...')
        
        try:
            # Start polling - this is a blocking call that handles the event loop
            bot.start_polling()
        except KeyboardInterrupt:
            self.stdout.write(self.style.WARNING('\n🛑 Bot stopped by user'))
        except Exception as e:
            self.stderr.write(self.style.ERROR(f'❌ Bot error: {e}'))
            raise