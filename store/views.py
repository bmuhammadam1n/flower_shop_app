from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib.auth.decorators import login_required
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
        name = request.POST.get('name')
        category_id = request.POST.get('category')
        description = request.POST.get('description')
        price = request.POST.get('price')
        is_featured = request.POST.get('is_featured') == 'on'
        is_available = request.POST.get('is_available') == 'on'
        image = request.FILES.get('image')
        
        if name and category_id:
            category = get_object_or_404(Category, id=category_id)
            Product.objects.create(
                name=name,
                category=category,
                description=description,
                price=price or None,
                is_featured=is_featured,
                is_available=is_available,
                image=image
            )
            messages.success(request, 'Product created successfully!')
            return redirect('admin_dashboard')
        messages.error(request, 'Name and Category are required.')
    
    categories = Category.objects.all()
    return render(request, 'store/admin/product_form.html', {'categories': categories, 'action': 'Create'})

@admin_only
def admin_product_update(request, pk):
    """Update an existing product"""
    product = get_object_or_404(Product, pk=pk)
    
    if request.method == 'POST':
        product.name = request.POST.get('name', product.name)
        product.category = get_object_or_404(Category, id=request.POST.get('category'))
        product.description = request.POST.get('description', product.description)
        product.price = request.POST.get('price') or None
        product.is_featured = request.POST.get('is_featured') == 'on'
        product.is_available = request.POST.get('is_available') == 'on'
        
        if request.FILES.get('image'):
            product.image = request.FILES['image']
        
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
        product.delete()
        messages.success(request, 'Product deleted successfully!')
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