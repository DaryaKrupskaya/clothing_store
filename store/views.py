from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from .models import Product, Category, Brand, Order, Customer


def login_view(request):
    if request.user.is_authenticated:
        return redirect('index')

    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')

        try:
            user_obj = User.objects.get(email__iexact=email)
            user = authenticate(
                request,
                username=user_obj.username,
                password=password
            )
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
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip().lower()
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')
        if not username:
            messages.error(request, 'Введите имя пользователя.')
        elif not email:
            messages.error(request, 'Введите email.')
        elif User.objects.filter(username=username).exists():
            messages.error(
                request, 'Пользователь с таким именем уже существует.')
        elif User.objects.filter(email__iexact=email).exists():
            messages.error(request, 'Этот email уже зарегистрирован.')
        elif len(password1) < 8:
            messages.error(
                request, 'Пароль должен содержать не менее 8 символов.')
        elif password1 != password2:
            messages.error(request, 'Пароли не совпадают.')
        else:
            user = User.objects.create_user(
                username=username, email=email, password=password1)
            login(request, user)
            return redirect('index')
    return render(request, 'store/register.html')


def logout_view(request):
    if request.method == 'POST':
        logout(request)
    return redirect('index')


def index(request):
    query = request.GET.get('q', '').strip()
    products = Product.objects.filter(
        is_active=True).select_related('category', 'brand')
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
    return render(request, 'store/index.html', {
        'products':   products,
        'categories': categories,
        'query':      query,
    })


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk, is_active=True)
    return render(request, 'store/product_detail.html', {'product': product})


def category_products(request, slug5):
    category = get_object_or_404(Category, slug=slug5)
    products = Product.objects.filter(category=category, is_active=True)
    return render(request, 'store/category.html', {
        'category': category,
        'products': products,
    })


def order_list(request):
    orders = Order.objects.all().select_related(
        'customer').prefetch_related('items')
    return render(request, 'store/orders.html', {'orders': orders})
