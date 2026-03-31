from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from decimal import Decimal
from .models import Product, Category, ContactMessage
from .forms import ContactForm
from .decorators import admin_only

# ==================== PUBLIC VIEWS ====================

def home(request):
    """Homepage with featured products and categories"""
    featured_products = Product.objects.filter(is_featured=True, is_available=True)[:8]
    categories = Category.objects.all()
    context = {
        'featured_products': featured_products,
        'categories': categories,
    }
    return render(request, 'store/home.html', context)

def search(request):
    """Search products with pagination"""
    query = request.GET.get('q', '')
    products = Product.objects.filter(is_available=True)
    
    if query:
        products = products.filter(
            Q(name__icontains=query) | 
            Q(description__icontains=query) |
            Q(category__name__icontains=query)
        )
    
    # Pagination
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    
    try:
        products_page = paginator.page(page_number)
    except PageNotAnInteger:
        products_page = paginator.page(1)
    except EmptyPage:
        products_page = paginator.page(paginator.num_pages)
    
    context = {
        'products': products_page,
        'query': query,
        'page_obj': products_page,
        'paginator': paginator,
    }
    return render(request, 'store/search.html', context)

def category_products(request, slug):
    """List products in a category with pagination"""
    category = get_object_or_404(Category, slug=slug)
    products = Product.objects.filter(category=category, is_available=True)
    
    # Pagination
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    
    try:
        products_page = paginator.page(page_number)
    except PageNotAnInteger:
        products_page = paginator.page(1)
    except EmptyPage:
        products_page = paginator.page(paginator.num_pages)
    
    context = {
        'category': category,
        'products': products_page,
        'page_obj': products_page,
        'paginator': paginator,
    }
    return render(request, 'store/category.html', context)

def product_detail(request, slug):
    """Display single product details"""
    product = get_object_or_404(Product, slug=slug, is_available=True)
    related_products = Product.objects.filter(
        category=product.category, 
        is_available=True
    ).exclude(slug=slug)[:4]
    
    context = {
        'product': product,
        'related_products': related_products,
    }
    return render(request, 'store/product_detail.html', context)

def contact(request):
    """Contact form page"""
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Thank you! Your message has been sent. We will contact you soon.')
            return redirect('contact')
    else:
        form = ContactForm()
    
    return render(request, 'store/contact.html', {'form': form})

# ==================== ADMIN VIEWS ====================

@admin_only
def admin_dashboard(request):
    """Admin dashboard with stats"""
    products = Product.objects.all()
    categories = Category.objects.all()
    context = {
        'products': products,
        'categories': categories,
        'total_products': products.count(),
        'total_categories': categories.count(),
    }
    return render(request, 'store/admin/dashboard.html', context)

# --- Product CRUD ---

@admin_only
def admin_product_create(request):
    """Create a new product"""
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        category_id = request.POST.get('category')
        description = request.POST.get('description', '').strip()
        price = request.POST.get('price', '').strip()
        is_featured = request.POST.get('is_featured') == 'on'
        is_available = request.POST.get('is_available') == 'on'
        image = request.FILES.get('image')
        
        # Validation
        errors = []
        
        if not name:
            errors.append('Product name is required.')
        
        if not category_id:
            errors.append('Category is required.')
        
        # Price validation - FIX FOR NEGATIVE VALUES
        if price:
            try:
                price_decimal = Decimal(price)
                if price_decimal < 0:
                    errors.append('Price cannot be negative. Please enter a positive number.')
                elif price_decimal > 999999.99:
                    errors.append('Price is too large.')
            except:
                errors.append('Invalid price format.')
        else:
            price_decimal = None
        
        if image:
            # Validate image file size (max 5MB)
            if image.size > 5 * 1024 * 1024:
                errors.append('Image file is too large (max 5MB).')
            
            # Validate image type
            valid_extensions = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
            if image.content_type not in valid_extensions:
                errors.append('Invalid image type. Please upload JPEG, PNG, GIF, or WebP.')
        
        # If errors, show them
        if errors:
            for error in errors:
                messages.error(request, error)
            categories = Category.objects.all()
            return render(request, 'store/admin/product_form.html', {
                'categories': categories, 
                'action': 'Create',
                'form_data': request.POST
            })
        
        # All valid, create product
        if name and category_id:
            category = get_object_or_404(Category, id=category_id)
            Product.objects.create(
                name=name,
                category=category,
                description=description,
                price=price_decimal,
                is_featured=is_featured,
                is_available=is_available,
                image=image
            )
            messages.success(request, 'Product created successfully!')
            return redirect('admin_dashboard')
    
    categories = Category.objects.all()
    return render(request, 'store/admin/product_form.html', {'categories': categories, 'action': 'Create'})

@admin_only
def admin_product_update(request, pk):
    """Update an existing product"""
    product = get_object_or_404(Product, pk=pk)
    
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        category_id = request.POST.get('category')
        description = request.POST.get('description', '').strip()
        price = request.POST.get('price', '').strip()
        is_featured = request.POST.get('is_featured') == 'on'
        is_available = request.POST.get('is_available') == 'on'
        image = request.FILES.get('image')
        
        # Validation
        errors = []
        
        if not name:
            errors.append('Product name is required.')
        
        if not category_id:
            errors.append('Category is required.')
        
        # Price validation - FIX FOR NEGATIVE VALUES
        if price:
            try:
                price_decimal = Decimal(price)
                if price_decimal < 0:
                    errors.append('Price cannot be negative. Please enter a positive number.')
                elif price_decimal > 999999.99:
                    errors.append('Price is too large.')
            except:
                errors.append('Invalid price format.')
        else:
            price_decimal = None
        
        if image:
            # Validate image file size (max 5MB)
            if image.size > 5 * 1024 * 1024:
                errors.append('Image file is too large (max 5MB).')
            
            # Validate image type
            valid_extensions = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
            if image.content_type not in valid_extensions:
                errors.append('Invalid image type. Please upload JPEG, PNG, GIF, or WebP.')
        
        # If errors, show them
        if errors:
            for error in errors:
                messages.error(request, error)
            categories = Category.objects.all()
            return render(request, 'store/admin/product_form.html', {
                'product': product,
                'categories': categories,
                'action': 'Update',
                'form_data': request.POST
            })
        
        # All valid, update product
        product.name = name
        product.category = get_object_or_404(Category, id=category_id)
        product.description = description
        product.price = price_decimal
        product.is_featured = is_featured
        product.is_available = is_available
        
        if image:
            product.image = image
        
        product.save()
        messages.success(request, 'Product updated successfully!')
        return redirect('admin_dashboard')
    
    categories = Category.objects.all()
    return render(request, 'store/admin/product_form.html', {
        'product': product,
        'categories': categories,
        'action': 'Update'
    })

@admin_only
def admin_product_delete(request, pk):
    """Delete a product"""
    product = get_object_or_404(Product, pk=pk)
    
    if request.method == 'POST':
        product_name = product.name
        product.delete()
        messages.success(request, f'Product "{product_name}" deleted successfully!')
        return redirect('admin_dashboard')
    
    return render(request, 'store/admin/confirm_delete.html', {'product': product})

# --- Category CRUD ---

@admin_only
def admin_category_create(request):
    """Create a new category"""
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()
        
        if not name:
            messages.error(request, 'Category name is required.')
        elif Category.objects.filter(name__iexact=name).exists():
            messages.error(request, 'A category with this name already exists.')
        else:
            Category.objects.create(
                name=name,
                description=description
            )
            messages.success(request, f'Category "{name}" created successfully!')
            return redirect('admin_dashboard')
    
    return render(request, 'store/admin/category_form.html', {
        'action': 'Create',
        'submit_url': 'admin_category_create'
    })

@admin_only
def admin_category_update(request, pk):
    """Update an existing category"""
    category = get_object_or_404(Category, pk=pk)
    
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()
        
        if not name:
            messages.error(request, 'Category name is required.')
        elif Category.objects.filter(name__iexact=name).exclude(pk=pk).exists():
            messages.error(request, 'A category with this name already exists.')
        else:
            category.name = name
            category.description = description
            category.save()
            messages.success(request, f'Category "{name}" updated successfully!')
            return redirect('admin_dashboard')
    
    return render(request, 'store/admin/category_form.html', {
        'category': category,
        'action': 'Update',
        'submit_url': 'admin_category_update',
        'pk': pk
    })

@admin_only
def admin_category_delete(request, pk):
    """Delete a category"""
    category = get_object_or_404(Category, pk=pk)
    product_count = category.products.count()
    
    if request.method == 'POST':
        category_name = category.name
        category.delete()
        messages.success(request, f'Category "{category_name}" deleted.')
        return redirect('admin_dashboard')
    
    return render(request, 'store/admin/confirm_delete.html', {
        'category': category,
        'product_count': product_count,
        'type': 'category'
    })