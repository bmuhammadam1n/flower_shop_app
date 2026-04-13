# 🌸 Flower Shop

A Django-based informational shop for artificial flowers and souvenirs — with **Telegram Bot** and **Mini App** integration!

---

## ✨ Features

### 🌐 Web App
- 🏠 Homepage with featured products & hero section
- 🔍 Search functionality with pagination
- 📂 Category browsing with product grids
- 📄 Product detail pages with related products
- 📬 Contact form with database storage
- 🎛️ Custom admin panel + Django admin
- 📊 CSV import/export for bulk product management
- 🎨 Beautiful Burgundy & Cream responsive theme

### 🤖 Telegram Bot
- 📱 Launch Mini App directly from bot
- 🌺 Browse products via chat commands
- 📂 View categories with inline buttons
- 🔍 Search products by keyword
- 📬 Send inquiries that save to database
- ❓ Help command with available commands list

### 🚀 Telegram Mini App
- 🎨 Native Telegram theme support (light/dark mode)
- 👤 Auto-fill contact form with Telegram user data
- 🔙 Back button navigation
- 📩 "Inquire" button for product questions
- 🌐 Full web app experience inside Telegram

---

<table>
  <tr>
    <td width="60%">
      <img width="100%" alt="image" src="https://github.com/user-attachments/assets/c3dd790f-2b1d-432e-857a-18dd3273895f"  style="border-radius: 15px; />
    </td>
    <td width="40%">
      <img width="100%" alt="image" src="https://github.com/user-attachments/assets/fea0c96b-8c9c-46ef-a663-9ba41ef9310f"  style="border-radius: 15px;/><br><br>
       <img width="100%"  alt="image" src="https://github.com/user-attachments/assets/fd2b134e-95ba-4e0c-b14c-eeef8eab03f3"  style="border-radius: 15px;/>
    </td>
  </tr>
</table>
     
---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Django 6.0.3, Python 3.12 |
| **Database** | SQLite (development), PostgreSQL ready |
| **Frontend** | HTML5, CSS3, Vanilla JavaScript |
| **Telegram** | python-telegram-bot v20+, Telegram WebApp SDK |
| **Async** | asyncio, asgiref.sync_to_async |
| **DevOps** | Git, GitHub, localtunnel/ngrok for testing |

---

## 🚀 Quick Start

### 1. Clone & Setup

```bash
# Clone the repository
git clone https://github.com/bmuhammadam1n/flower-shop_app.git
cd flower-shop_app

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Database Setup

```bash
# Run migrations
python manage.py migrate

# Create admin user
python manage.py createsuperuser
# Follow prompts to set username/email/password
```

### 3. Run the Web App

```bash
python manage.py runserver
```
→ Visit: `http://127.0.0.1:8000/`

---

## 🤖 Telegram Bot Setup

### 1. Create Bot via BotFather

1. Open Telegram → Search `@BotFather`
2. Send `/newbot`
3. Follow prompts to create your bot
4. **Save the token** (e.g., `1234567890:AAH_ABC123xyz...`)

### 2. Configure Bot Settings

In BotFather:
```
/setcommands → Select your bot → Paste:
start - Welcome message and main menu
products - Browse all products
categories - View product categories
search - Search for products
contact - Get in touch with us
help - Show available commands

/setmenubutton → Select your bot → Set:
Button text: 🌸 Open Shop
URL: https://your-tunnel-url.loca.lt  (from Step 3)
```

### 3. Setup HTTPS Tunnel (for Mini App)

```bash
# Install localtunnel (if not installed)
npm install -g localtunnel

# Start tunnel (while Django runs on port 8000)
npx localtunnel --port 8000
```
→ Copy the HTTPS URL (e.g., `https://awesome-flowers.loca.lt`)

### 4. Update Bot Configuration

Edit `run_bot.py`:
```python
BOT_TOKEN = "YOUR_ACTUAL_BOT_TOKEN_HERE"
MINI_APP_URL = "https://awesome-flowers.loca.lt"  # Your tunnel URL
```

### 5. Run the Telegram Bot

```bash
# In a new terminal (keep Django running in another)
source venv/bin/activate
python run_bot.py
```
→ Bot starts and waits for Telegram messages ✅

---

## 📱 Using the App

### Web Browser
1. Go to `http://127.0.0.1:8000/` (local) or your production URL
2. Browse products, search, view details
3. Use contact form to send inquiries

### Telegram Bot
1. Open Telegram → Search your bot username
2. Send `/start` for welcome message
3. Use commands:
   - `/products` - Browse latest products
   - `/categories` - View category list
   - `/search roses` - Search for products
   - `/contact` - Get contact info
   - `/help` - Show all commands
4. Tap "🌸 Open Shop" button to launch Mini App

### Telegram Mini App
1. In bot chat, tap the menu button "🌸 Open Shop" OR inline button
2. Full web app opens inside Telegram
3. Browse, search, contact — all with native Telegram UI

---

## 📁 Project Structure

```
flower-shop_app/
├── config/                    # Django project settings
│   ├── settings.py           # Database, apps, Telegram config
│   ├── urls.py              # Root URL routing
│   └── wsgi.py              # Production server entry
│
├── store/                    # Main app
│   ├── models.py            # Product, Category, ContactMessage
│   ├── views.py             # Web views + Mini App API endpoints
│   ├── urls.py              # App URL routing
│   ├── admin.py             # Django admin configuration
│   ├── forms.py             # Contact form validation
│   ├── decorators.py        # Admin-only access decorator
│   ├── context_processors.py# Global template variables
│   └── telegram_bot/
│       └── handlers.py      # Telegram command handlers (optional)
│
├── templates/store/         # HTML templates
│   ├── base.html            # Base layout with Telegram SDK
│   ├── home.html            # Homepage with hero & featured
│   ├── search.html          # Search results with pagination
│   ├── category.html        # Category product listing
│   ├── product_detail.html  # Single product view
│   ├── contact.html         # Contact form page
│   └── admin/               # Custom admin templates
│       ├── dashboard.html
│       ├── product_form.html
│       ├── category_form.html
│       ├── confirm_delete.html
│       └── import_csv.html
│
├── static/                  # Static assets
│   ├── css/style.css        # Burgundy & Cream theme
│   └── images/              # Logo, placeholders
│
├── media/                   # User uploads
│   ├── products/            # Product images
│   └── categories/          # Category images
│
├── run_bot.py              # ✅ Telegram bot runner (standalone)
├── manage.py               # Django management commands
├── requirements.txt        # Python dependencies
├── .gitignore             # Git ignore rules
└── README.md              # This file
```

---

## 🔧 Development Workflow

### Adding a New Product
1. Go to `/admin/` → Login with superuser
2. Click "Products" → "Add Product"
3. Fill name, category, price, description, upload image
4. Save → Product appears in web app & Telegram bot

### Testing Changes
```bash
# Terminal 1: Web app
python manage.py runserver

# Terminal 2: HTTPS tunnel
npx localtunnel --port 8000
# Copy new URL → Update MINI_APP_URL in run_bot.py

# Terminal 3: Telegram bot
python run_bot.py

# Test in browser & Telegram
```

### Committing Changes
```bash
git add .
git commit -m "Feature: Added new product category"
git push origin main
```

---

## 🐛 Troubleshooting

### Bot not responding?
```bash
# Check bot token is correct in run_bot.py
# Verify internet connection
# Restart bot: Ctrl+C → python run_bot.py
# Check Telegram: Bot not blocked in settings
```

### Mini App won't open?
```bash
# Ensure localtunnel/ngrok is running
# Update MINI_APP_URL with current tunnel URL
# Add tunnel domain to ALLOWED_HOSTS in config/settings.py:
ALLOWED_HOSTS = ['localhost', '127.0.0.1', '*.loca.lt']
```

### CSS/JS not loading in Mini App?
```bash
# Run collectstatic for production:
python manage.py collectstatic --noinput

# For development, ensure STATIC_URL is correct in settings.py
```

### Django ORM errors in bot?
```bash
# All database calls must be wrapped with sync_to_async:
from asgiref.sync import sync_to_async
products = await sync_to_async(list)(Product.objects.filter(...)[:20])
```

### "Event loop is closed" error?
```bash
# Ensure run_bot.py calls application.run_polling() directly
# Do NOT wrap with asyncio.run() - run_polling() manages its own loop
```

---

## 📦 Dependencies

```txt
# Core
Django>=4.2
Pillow>=10.0          # Image processing

# Telegram
python-telegram-bot>=20.0
asgiref>=3.7          # For sync_to_async

# Optional (CSV import)
pandas>=2.0
openpyxl>=3.0
requests>=2.31.0      # For image download from URLs
```

Install all:
```bash
pip install -r requirements.txt
```

---

## 🔐 Security Notes

### For Development
- `DEBUG = True` in `config/settings.py`
- Use SQLite database
- Bot token in code (OK for local testing)

### For Production
```python
# config/settings.py
DEBUG = False
ALLOWED_HOSTS = ['yourdomain.com', 'www.yourdomain.com']

# Use environment variables for secrets:
# .env file (add to .gitignore)
TELEGRAM_BOT_TOKEN=your_token_here
SECRET_KEY=your_django_secret_key

# In settings.py:
import os
from dotenv import load_dotenv
load_dotenv()
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
```

### Telegram Bot Security
- Bot token grants full access — never commit to public repo
- Use Telegram's `initData` to verify user authenticity in Mini App
- Validate all user input server-side

---

## 🌐 Deployment Options

### Option 1: PythonAnywhere (Free Tier)
```bash
# Push to GitHub
git push origin main

# On PythonAnywhere:
# 1. Create new web app → Django
# 2. Point to your GitHub repo
# 3. Set environment variables in "Web" tab
# 4. Reload app
```

### Option 2: Render (Free Tier)
```bash
# Build Command: pip install -r requirements.txt
# Start Command: gunicorn config.wsgi:application
# Add env vars in Render dashboard
```

### Option 3: VPS (Ubuntu + Nginx + Gunicorn)
```bash
# Full control, requires server management
# Use supervisor to run bot as background service
```

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add: amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

Please ensure:
- ✅ Code follows PEP 8 style
- ✅ New features include basic tests
- ✅ Documentation is updated
- ✅ No sensitive data in commits

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

## 🙏 Acknowledgments

- [Django Documentation](https://docs.djangoproject.com/)
- [python-telegram-bot Library](https://python-telegram-bot.org/)
- [Telegram Bot API](https://core.telegram.org/bots/api)
- [Telegram Mini Apps Guide](https://core.telegram.org/bots/webapps)
- [BotFather](https://t.me/botfather) for bot creation

---

## 💬 Support

Found a bug or have a feature request?
- 🐛 [Open an Issue](https://github.com/bmuhammadam1n/flower-shop_app/issues)
- 💡 [Request a Feature](https://github.com/bmuhammadam1n/flower-shop_app/issues/new)

---

> 🌸 *Crafted with love for beautiful artificial flowers and handmade souvenirs.*

**Happy shopping!** 💐✨
