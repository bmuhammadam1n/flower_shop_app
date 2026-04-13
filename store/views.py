from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from decimal import Decimal, InvalidOperation
from .models import Product, Category, ContactMessage
from .forms import ContactForm
from .decorators import admin_only
import csv
import io
import requests
from django.http import HttpResponse,JsonResponse
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.files.base import ContentFile
import os
from django.http import JsonResponse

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
    # Clear import errors after viewing
    if 'import_errors' in request.session:
        del request.session['import_errors']
    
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


# ==================== CSV IMPORT/EXPORT VIEWS ====================

@admin_only
def export_products_csv(request):
    """Export all products to CSV file"""
    products = Product.objects.select_related('category').all()
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="products_export.csv"'
    
    writer = csv.writer(response)
    
    # Header row
    writer.writerow([
        'name',
        'category_name',  # Category name (not ID for readability)
        'description',
        'price',
        'is_featured',
        'is_available',
        'image_url',  # We'll export the URL, not the file
        'slug'
    ])
    
    # Data rows
    for product in products:
        writer.writerow([
            product.name,
            product.category.name,
            product.description,
            product.price if product.price else '',
            'True' if product.is_featured else 'False',
            'True' if product.is_available else 'False',
            request.build_absolute_uri(product.image.url) if product.image else '',
            product.slug
        ])
    
    messages.success(request, f'Exported {products.count()} products successfully!')
    return response



@admin_only
def import_products_csv(request):
    """Import products from CSV file - DEBUG VERSION"""
    if request.method == 'POST':
        csv_file = request.FILES.get('csv_file')
        create_categories = request.POST.get('create_categories') == 'on'
        skip_images = request.POST.get('skip_images') == 'on'
        
        debug_messages = []
        
        if not csv_file:
            messages.error(request, '❌ Please select a CSV file.')
            return redirect('import_products_csv')
        
        debug_messages.append(f"✓ File received: {csv_file.name}")
        debug_messages.append(f"✓ File size: {csv_file.size} bytes")
        
        # Validate file type
        if not csv_file.name.endswith('.csv'):
            messages.error(request, '❌ Please upload a CSV file (not Excel or other format).')
            return redirect('import_products_csv')
        
        # Decode file
        try:
            decoded_file = csv_file.read().decode('utf-8')
            io_string = io.StringIO(decoded_file)
            reader = csv.DictReader(io_string)
            debug_messages.append(f"✓ File decoded successfully")
            debug_messages.append(f"✓ CSV columns: {reader.fieldnames}")
        except Exception as e:
            messages.error(request, f'❌ Error reading CSV file: {str(e)}')
            return redirect('import_products_csv')
        
        # Validate required columns
        required_columns = ['name', 'category_name']
        if not reader.fieldnames:
            messages.error(request, '❌ CSV file is empty or invalid.')
            return redirect('import_products_csv')
        
        missing_columns = [col for col in required_columns if col not in reader.fieldnames]
        if missing_columns:
            messages.error(request, f'❌ Missing required columns: {", ".join(missing_columns)}')
            messages.info(request, f'ℹ️ Available columns: {", ".join(reader.fieldnames)}')
            return redirect('import_products_csv')
        
        debug_messages.append(f"✓ All required columns present")
        
        # Count total rows
        rows = list(reader)
        total_rows = len(rows)
        debug_messages.append(f"✓ Total rows to process: {total_rows}")
        
        if total_rows == 0:
            messages.error(request, '❌ CSV file has no data rows (only header).')
            return redirect('import_products_csv')
        
        # Process rows
        success_count = 0
        error_count = 0
        errors = []
        
        for row_num, row in enumerate(rows, start=2):  # Start at 2 (header is row 1)
            try:
                debug_messages.append(f"\n--- Processing Row {row_num} ---")
                
                # Validate name
                name = row.get('name', '').strip()
                if not name:
                    errors.append(f'Row {row_num}: Product name is required.')
                    error_count += 1
                    debug_messages.append(f"✗ Error: Name is empty")
                    continue
                
                debug_messages.append(f"✓ Name: {name}")
                
                # Validate category
                category_name = row.get('category_name', '').strip()
                if not category_name:
                    errors.append(f'Row {row_num}: Category name is required for "{name}".')
                    error_count += 1
                    debug_messages.append(f"✗ Error: Category is empty")
                    continue
                
                debug_messages.append(f"✓ Category: {category_name}")
                
                # Get or create category
                try:
                    category = Category.objects.get(name__iexact=category_name)
                    debug_messages.append(f"✓ Category found (ID: {category.id})")
                except Category.DoesNotExist:
                    if create_categories:
                        category = Category.objects.create(
                            name=category_name,
                            description=f'Auto-created category for {category_name}'
                        )
                        debug_messages.append(f"✓ Category created (ID: {category.id})")
                        messages.info(request, f'Created new category: {category_name}')
                    else:
                        errors.append(f'Row {row_num}: Category "{category_name}" not found. Enable "Create categories if not exist" to auto-create.')
                        error_count += 1
                        debug_messages.append(f"✗ Error: Category not found and auto-create disabled")
                        continue
                
                # Validate price
                price_str = row.get('price', '').strip()
                price = None
                if price_str:
                    try:
                        price = Decimal(price_str)
                        if price < 0:
                            errors.append(f'Row {row_num}: Negative price not allowed for "{name}".')
                            error_count += 1
                            debug_messages.append(f"✗ Error: Negative price {price}")
                            continue
                        debug_messages.append(f"✓ Price: ${price}")
                    except InvalidOperation:
                        errors.append(f'Row {row_num}: Invalid price format "{price_str}" for "{name}".')
                        error_count += 1
                        debug_messages.append(f"✗ Error: Invalid price format")
                        continue
                else:
                    debug_messages.append(f"✓ Price: Not set (optional)")
                
                # Handle image
                image = None
                image_url = row.get('image_url', '').strip()
                if image_url and not skip_images:
                    try:
                        debug_messages.append(f"✓ Attempting to download image from: {image_url[:50]}...")
                        response = requests.get(image_url, timeout=10)
                        if response.status_code == 200:
                            filename = os.path.basename(image_url.split('?')[0])
                            if not filename.endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp')):
                                filename = f'{name.replace(" ", "_")[:50]}.jpg'
                            
                            image = SimpleUploadedFile(
                                filename,
                                ContentFile(response.content).read(),
                                content_type='image/jpeg'
                            )
                            debug_messages.append(f"✓ Image downloaded successfully")
                        else:
                            debug_messages.append(f"⚠ Image download failed (status: {response.status_code})")
                    except Exception as e:
                        debug_messages.append(f"⚠ Image download error: {str(e)}")
                        errors.append(f'Row {row_num}: Could not download image for "{name}". Image skipped.')
                else:
                    if image_url and skip_images:
                        debug_messages.append(f"⚠ Image URL present but skip_images enabled")
                    elif not image_url:
                        debug_messages.append(f"✓ No image URL provided")
                
                # Check for duplicate
                if Product.objects.filter(name__iexact=name, category=category).exists():
                    errors.append(f'Row {row_num}: Product "{name}" already exists in category "{category_name}". Skipped.')
                    error_count += 1
                    debug_messages.append(f"✗ Error: Duplicate product")
                    continue
                
                # Create product
                Product.objects.create(
                    name=name,
                    category=category,
                    description=row.get('description', '').strip(),
                    price=price,
                    is_featured=row.get('is_featured', '').strip().lower() == 'true',
                    is_available=row.get('is_available', '').strip().lower() == 'true',
                    image=image
                )
                
                success_count += 1
                debug_messages.append(f"✓ Product created successfully!")
                
            except Exception as e:
                errors.append(f'Row {row_num}: Unexpected error - {str(e)}')
                error_count += 1
                debug_messages.append(f"✗ Unexpected error: {str(e)}")
                import traceback
                debug_messages.append(traceback.format_exc())
        
        # Show results
        if success_count > 0:
            messages.success(request, f'✅ Successfully imported {success_count} product(s)!')
        
        if error_count > 0:
            messages.warning(request, f'⚠️ {error_count} row(s) had errors.')
        
        # Store errors in session for display
        if errors:
            request.session['import_errors'] = errors[:20]  # Limit to 20 errors
        
        # Store debug messages for admin to review (optional)
        # request.session['import_debug'] = debug_messages[-50:]  # Last 50 messages
        
        return redirect('import_products_csv')
    
    return render(request, 'store/admin/import_csv.html')


@admin_only
def download_csv_template(request):
    """Download a sample CSV template"""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="products_import_template.csv"'
    
    writer = csv.writer(response)
    
    # Header row
    writer.writerow([
        'name',
        'category_name',
        'description',
        'price',
        'is_featured',
        'is_available',
        'image_url',
        'slug'
    ])
    
    # Sample rows
    writer.writerow([
        'Artificial Rose Bouquet',
        'Roses',
        'Beautiful handmade artificial rose bouquet with 12 stems',
        '29.99',
        'True',
        'True',
        'https://example.com/rose-bouquet.jpg',
        'artificial-rose-bouquet'
    ])
    
    writer.writerow([
        'Ceramic Vase',
        'Keramika',
        'Hand-painted ceramic vase, perfect for flowers',
        '45.00',
        'False',
        'True',
        '',
        'ceramic-vase'
    ])
    
    return response


# ==================== TELEGRAM MINI APP API ====================

# def telegram_mini_app_categories(request):
#     """API: Get all categories for Telegram Mini App"""
#     categories = Category.objects.all().order_by('name')
#     data = []
    
#     for cat in categories:
#         data.append({
#             'id': cat.id,
#             'name': cat.name,
#             'slug': cat.slug,
#             'product_count': cat.products.filter(is_available=True).count(),
#             'url': request.build_absolute_uri(cat.get_absolute_url())
#         })
    
#     return JsonResponse({'categories': data})


# def telegram_mini_app_products(request):
#     """API: Get products for Telegram Mini App"""
#     category_slug = request.GET.get('category')
    
#     products = Product.objects.filter(is_available=True).order_by('-created_at')[:50]
    
#     if category_slug:
#         products = products.filter(category__slug=category_slug)
    
#     data = []
#     for product in products:
#         data.append({
#             'id': product.id,
#             'name': product.name,
#             'slug': product.slug,
#             'category': product.category.name,
#             'price': str(product.price) if product.price else None,
#             'image': request.build_absolute_uri(product.image.url) if product.image else None,
#             'url': request.build_absolute_uri(product.get_absolute_url())
#         })
    
#     return JsonResponse({'products': data})


# def telegram_mini_app_product(request, slug):
#     """API: Get single product for Telegram Mini App"""
#     try:
#         product = Product.objects.get(slug=slug, is_available=True)
#         data = {
#             'id': product.id,
#             'name': product.name,
#             'description': product.description,
#             'category': product.category.name,
#             'price': str(product.price) if product.price else None,
#             'image': request.build_absolute_uri(product.image.url) if product.image else None,
#             'is_featured': product.is_featured
#         }
#         return JsonResponse(data)
#     except Product.DoesNotExist:
#         return JsonResponse({'error': 'Product not found'}, status=404)


# ==================== TELEGRAM API VIEWS ====================


def telegram_mini_app_categories(request):
    """API: Get all categories"""
    categories = Category.objects.all().order_by('name')
    data = []
    
    for cat in categories:
        data.append({
            'id': cat.id,
            'name': cat.name,
            'slug': cat.slug,
            'product_count': cat.products.filter(is_available=True).count(),
            'url': request.build_absolute_uri(cat.get_absolute_url())
        })
    
    return JsonResponse({'categories': data})


def telegram_mini_app_products(request):
    """API: Get products"""
    category_slug = request.GET.get('category')
    
    products = Product.objects.filter(is_available=True).order_by('-created_at')[:50]
    
    if category_slug:
        products = products.filter(category__slug=category_slug)
    
    data = []
    for product in products:
        data.append({
            'id': product.id,
            'name': product.name,
            'slug': product.slug,
            'category': product.category.name,
            'price': str(product.price) if product.price else None,
            'image': request.build_absolute_uri(product.image.url) if product.image else None,
            'url': request.build_absolute_uri(product.get_absolute_url())
        })
    
    return JsonResponse({'products': data})


def telegram_mini_app_product(request, slug):
    """API: Get single product"""
    try:
        product = Product.objects.get(slug=slug, is_available=True)
        data = {
            'id': product.id,
            'name': product.name,
            'description': product.description,
            'category': product.category.name,
            'price': str(product.price) if product.price else None,
            'image': request.build_absolute_uri(product.image.url) if product.image else None,
            'is_featured': product.is_featured
        }
        return JsonResponse(data)
    except Product.DoesNotExist:
        return JsonResponse({'error': 'Product not found'}, status=404)