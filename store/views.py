from django.shortcuts import render, get_object_or_404
from .models import Product, Category, Brand, Order, Customer


def index(request):
    products = Product.objects.filter(is_active=True).select_related('category', 'brand')
    categories = Category.objects.all()
    return render(request, 'store/index.html', {
        'products': products,
        'categories': categories,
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
