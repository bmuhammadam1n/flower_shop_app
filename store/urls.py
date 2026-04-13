from django.urls import path
from . import views

urlpatterns = [
    # ... public URLs ...
    path('', views.home, name='home'),
    path('search/', views.search, name='search'),
    path('category/<slug:slug>/', views.category_products, name='category_products'),
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),
    
    # --- Admin Panel URLs ---
    path('admin-panel/', views.admin_dashboard, name='admin_dashboard'),
    
    # Product CRUD
    path('admin-panel/products/create/', views.admin_product_create, name='admin_product_create'),
    path('admin-panel/products/<int:pk>/update/', views.admin_product_update, name='admin_product_update'),
    path('admin-panel/products/<int:pk>/delete/', views.admin_product_delete, name='admin_product_delete'),
    
    # Category CRUD
    path('admin-panel/categories/create/', views.admin_category_create, name='admin_category_create'),
    path('admin-panel/categories/<int:pk>/update/', views.admin_category_update, name='admin_category_update'),
    path('admin-panel/categories/<int:pk>/delete/', views.admin_category_delete, name='admin_category_delete'),

    path('contact/', views.contact, name='contact'),

    path('admin-panel/export-csv/', views.export_products_csv, name='export_products_csv'),
    path('admin-panel/import-csv/', views.import_products_csv, name='import_products_csv'),
    path('admin-panel/download-template/', views.download_csv_template, name='download_csv_template'),
    
    # Telegram Mini App API (Add these)
    path('api/telegram/categories/', views.telegram_mini_app_categories, name='telegram_mini_app_categories'),
    path('api/telegram/products/', views.telegram_mini_app_products, name='telegram_mini_app_products'),
    path('api/telegram/product/<slug:slug>/', views.telegram_mini_app_product, name='telegram_mini_app_product'),
]