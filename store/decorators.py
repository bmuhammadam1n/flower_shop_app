from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import redirect

def admin_only(view_func):
    """Decorator to allow only staff/admin users"""
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            return redirect('home')  # Redirect non-admins to home
        return view_func(request, *args, **kwargs)
    return wrapper

# Alternative: Use Django's built-in
# from django.contrib.admin.views.decorators import staff_member_required