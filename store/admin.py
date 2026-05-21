from django.contrib import admin
from .models import Category, Brand, Product, Customer, Order, OrderItem, Favourite


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display  = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ('name', 'country')


class OrderItemInline(admin.TabularInline):
    model  = OrderItem
    extra  = 0
    fields = ('product', 'quantity', 'price')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display   = ('name', 'category', 'brand', 'price', 'size', 'color', 'stock', 'is_active')
    list_filter    = ('category', 'brand', 'size', 'is_active')
    search_fields  = ('name', 'color')
    list_editable  = ('price', 'stock', 'is_active')


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display  = ('full_name', 'email', 'phone', 'created_at')
    search_fields = ('first_name', 'last_name', 'email')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display  = ('id', 'customer', 'status', 'created_at')
    list_filter   = ('status',)
    inlines       = [OrderItemInline]


@admin.register(Favourite)
class FavouriteAdmin(admin.ModelAdmin):
    list_display  = ('user', 'product', 'added_at')
    list_filter   = ('user',)
    search_fields = ('user__username', 'product__name')
    raw_id_fields = ('product',)
