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
]