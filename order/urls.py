
from django.urls import path
from . import views

urlpatterns = [
    # Cart
    path('cart/<int:skill_id>', views.add_cart, name='add_cart'),
    path('cart', views.cart_list, name='cart_list'),

    # Like
    path('like/<int:skill_id>', views.add_like, name='add_like'),
    path('like', views.like_list, name='like_list'),

    # Comment
    path('comment/<int:skill_id>', views.add_comment, name='add_comment'),
    path('comment', views.comment_list, name='comment_list'),
]
