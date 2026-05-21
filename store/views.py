from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import Product, Category, Brand, Order, Customer, Favourite


# ── Вспомогательная функция ──────────────────────────────────────────────────

def get_fav_ids(user):
    """Возвращает set id товаров в избранном текущего пользователя."""
    if user.is_authenticated:
        return set(
            Favourite.objects.filter(user=user).values_list('product_id', flat=True)
        )
    return set()


# ── Авторизация ──────────────────────────────────────────────────────────────

def login_view(request):
    if request.user.is_authenticated:
        return redirect('index')

    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')

        try:
            user_obj = User.objects.get(email__iexact=email)
            user = authenticate(request, username=user_obj.username, password=password)
        except User.DoesNotExist:
            user = None

        if user is not None:
            login(request, user)
            return redirect('index')

        messages.error(request, 'Неверный email или пароль.')

    return render(request, 'store/login.html')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('index')
    if request.method == 'POST':
        username  = request.POST.get('username', '').strip()
        email     = request.POST.get('email', '').strip().lower()
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')
        if not username:
            messages.error(request, 'Введите имя пользователя.')
        elif not email:
            messages.error(request, 'Введите email.')
        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Пользователь с таким именем уже существует.')
        elif User.objects.filter(email__iexact=email).exists():
            messages.error(request, 'Этот email уже зарегистрирован.')
        elif len(password1) < 8:
            messages.error(request, 'Пароль должен содержать менее 8 символов.')
        elif not any(c.isupper() for c in password1):
            messages.error(request, 'Пароль должен содержать хотя бы одну заглавную букву.')
        elif not any(c.isdigit() for c in password1):
            messages.error(request, 'Пароль должен содержать хотя бы одну цифру.')
        elif password1 != password2:
            messages.error(request, 'Пароли не совпадают.')
        else:
            user = User.objects.create_user(
                username=username, email=email, password=password1
            )
            login(request, user)
            return redirect('index')
    return render(request, 'store/register.html')


def logout_view(request):
    if request.method == 'POST':
        logout(request)
    return redirect('index')


# ── Каталог ──────────────────────────────────────────────────────────────────

def index(request):
    query    = request.GET.get('q', '').strip()
    products = Product.objects.filter(is_active=True).select_related('category', 'brand')
    if query:
        q = query.lower()
        products = [
            p for p in products
            if q in p.name.lower()
            or q in (p.description or '').lower()
            or q in (p.color or '').lower()
            or q in (p.brand.name.lower() if p.brand else '')
            or q in (p.category.name.lower() if p.category else '')
        ]
    categories = Category.objects.all()
    fav_ids    = get_fav_ids(request.user)
    fav_count  = len(fav_ids)
    return render(request, 'store/index.html', {
        'products':   products,
        'categories': categories,
        'query':      query,
        'fav_ids':    fav_ids,
        'fav_count':  fav_count,
    })


def product_detail(request, pk):
    product   = get_object_or_404(Product, pk=pk, is_active=True)
    fav_ids   = get_fav_ids(request.user)
    is_fav    = pk in fav_ids
    fav_count = len(fav_ids)
    return render(request, 'store/product_detail.html', {
        'product':   product,
        'is_fav':    is_fav,
        'fav_count': fav_count,
    })


def category_products(request, slug5):
    category  = get_object_or_404(Category, slug=slug5)
    products  = Product.objects.filter(category=category, is_active=True)
    fav_ids   = get_fav_ids(request.user)
    fav_count = len(fav_ids)
    return render(request, 'store/category.html', {
        'category':  category,
        'products':  products,
        'fav_ids':   fav_ids,
        'fav_count': fav_count,
    })


def order_list(request):
    orders = Order.objects.all().select_related('customer').prefetch_related('items')
    return render(request, 'store/orders.html', {'orders': orders})


# ── Избранное ────────────────────────────────────────────────────────────────

@login_required
def favourites_view(request):
    favs      = (Favourite.objects
                 .filter(user=request.user)
                 .select_related('product__category', 'product__brand'))
    products  = [f.product for f in favs]
    fav_ids   = {p.pk for p in products}
    fav_count = len(products)
    return render(request, 'store/favourites.html', {
        'products':  products,
        'fav_ids':   fav_ids,
        'fav_count': fav_count,
    })


@login_required
def toggle_favourite(request, pk):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    product = get_object_or_404(Product, pk=pk, is_active=True)
    fav, created = Favourite.objects.get_or_create(
        user=request.user, product=product
    )
    if not created:
        fav.delete()
        is_fav = False
    else:
        is_fav = True

    fav_count = Favourite.objects.filter(user=request.user).count()
    return JsonResponse({'is_fav': is_fav, 'fav_count': fav_count})
