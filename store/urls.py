from django.urls import path
from . import views

urlpatterns = [
    path('',                        views.index,            name='index'),
    path('product/<int:pk>/',       views.product_detail,   name='product_detail'),
    path('category/<slug:slug5>/',  views.category_products, name='category_products'),
    path('orders/',                 views.order_list,       name='order_list'),
    path('login/',                  views.login_view,       name='login'),
    path('register/',               views.register_view,    name='register'),
    path('logout/',                 views.logout_view,      name='logout'),
]
