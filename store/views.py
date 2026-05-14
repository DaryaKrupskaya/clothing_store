from django.shortcuts import render, get_object_or_404
from .models import Product, Category, Brand, Order, Customer


def index(request):
    query = request.GET.get('q', '').strip()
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
    orders = Order.objects.all().select_related('customer').prefetch_related('items')
    return render(request, 'store/orders.html', {'orders': orders})
