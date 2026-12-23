
from django.urls import path
from . import views


urlpatterns = [
    # سبد یادگیری
    path('cart/', views.cart_list, name='cart_list'),
    path('cart/add/<int:skill_id>/', views.add_cart, name='add_cart'),
    path('cart/remove/<int:cart_id>/', views.remove_cart, name='remove_cart'),

    # علاقه‌مندی‌ها
    path('like/', views.like_list, name='like_list'),
    path('like/add/<int:skill_id>/', views.add_like, name='add_like'),
    path('like/remove/<int:like_id>/', views.remove_like, name='remove_like'),

    # نظرات
    path('comment/', views.comment_list, name='comment_list'),
    path('comment/add/<int:skill_id>/', views.add_comment, name='add_comment'),
]
