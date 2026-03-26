# 🌸 Flower Shop

A Django-based informational shop for artificial flowers and souvenirs.

## Features

- 🏠 Homepage with featured products
- 🔍 Search functionality
- 📂 Category browsing
- 📄 Product detail pages
- 📬 Contact form
- 🎛️ Admin panel for CRUD operations
- 📱 Responsive design
- 🎨 Burgundy & Cream theme

## Tech Stack

- Django 6.0.3
- Python 3.12
- SQLite (development)
- HTML/CSS

## Installation

```bash
# Clone the repository
git clone https://github.com/bmuhammadam1n/flower-shop_app.git
cd flower-shop

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run server
python manage.py runserver
