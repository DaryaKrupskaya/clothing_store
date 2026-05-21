from django.db import models
from django.conf import settings


class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name='Название')
    slug = models.SlugField(unique=True, verbose_name='URL-имя')
    description = models.TextField(blank=True, verbose_name='Описание')

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['name']

    def __str__(self):
        return self.name  # как объек


class Brand(models.Model):
    name = models.CharField(max_length=100, verbose_name='Бренд')
    country = models.CharField(
        max_length=100, blank=True, verbose_name='Страна')

    class Meta:
        verbose_name = 'Бренд'
        verbose_name_plural = 'Бренды'

    def __str__(self):
        return self.name


class Product(models.Model):
    SIZE_CHOICES = [
        ('XS', 'XS'), ('S', 'S'), ('M', 'M'), ('L',
                                               'L'), ('XL', 'XL'), ('XXL', 'XXL'),
    ]
    name = models.CharField(max_length=200, verbose_name='Название')
    category = models.ForeignKey(Category, on_delete=models.CASCADE,
                                 related_name='products', verbose_name='Категория')
    brand = models.ForeignKey(Brand, on_delete=models.SET_NULL,
                              null=True, blank=True,
                              related_name='products', verbose_name='Бренд')
    description = models.TextField(blank=True, verbose_name='Описание')
    price = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name='Цена')
    size = models.CharField(
        max_length=5, choices=SIZE_CHOICES, verbose_name='Размер')
    color = models.CharField(max_length=50, verbose_name='Цвет')
    image = models.ImageField(upload_to='products/',
                              blank=True, null=True, verbose_name='Фото')
    stock = models.PositiveIntegerField(
        default=0, verbose_name='Остаток на складе')
    created_at = models.DateTimeField(
        auto_now_add=True, verbose_name='Добавлен')
    is_active = models.BooleanField(default=True, verbose_name='Активен')

    class Meta:
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.size})"

    def is_in_stock(self):
        return self.stock > 0


class Customer(models.Model):
    first_name = models.CharField(max_length=100, verbose_name='Имя')
    last_name = models.CharField(max_length=100, verbose_name='Фамилия')
    email = models.EmailField(unique=True, verbose_name='Email')
    phone = models.CharField(max_length=20, blank=True, verbose_name='Телефон')
    address = models.TextField(blank=True, verbose_name='Адрес')
    created_at = models.DateTimeField(
        auto_now_add=True, verbose_name='Зарегистрирован')

    class Meta:
        verbose_name = 'Покупатель'
        verbose_name_plural = 'Покупатели'

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    def full_name(self):
        return f"{self.first_name} {self.last_name}"


class Order(models.Model):
    STATUS_CHOICES = [
        ('new', 'Новый'), ('confirmed', 'Подтверждён'),
        ('shipped', 'Отправлен'), ('delivered',
                                   'Доставлен'), ('cancelled', 'Отменён'),
    ]
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE,
                                 related_name='orders', verbose_name='Покупатель')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES,
                              default='new', verbose_name='Статус')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создан')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Обновлён')
    comment = models.TextField(blank=True, verbose_name='Комментарий')

    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'
        ordering = ['-created_at']

    def __str__(self):
        return f"Заказ #{self.pk} — {self.customer}"

    def total_price(self):
        return sum(item.subtotal() for item in self.items.all())


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE,
                              related_name='items', verbose_name='Заказ')
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, verbose_name='Товар')
    quantity = models.PositiveIntegerField(
        default=1, verbose_name='Количество')
    price = models.DecimalField(max_digits=10, decimal_places=2,
                                verbose_name='Цена на момент заказа')

    class Meta:
        verbose_name = 'Позиция заказа'
        verbose_name_plural = 'Позиции заказа'

    def __str__(self):
        return f"{self.product} × {self.quantity}"

    def subtotal(self):
        return self.price * self.quantity


class Favourite(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='favourites',
        verbose_name='Пользователь',
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='favourited_by',
        verbose_name='Товар',
    )
    added_at = models.DateTimeField(auto_now_add=True, verbose_name='Добавлено')

    class Meta:
        verbose_name = 'Избранное'
        verbose_name_plural = 'Избранное'
        unique_together = ('user', 'product')
        ordering = ['-added_at']

    def __str__(self):
        return f"{self.user} → {self.product}"
