
from django.urls import path
from . import views


urlpatterns = [
    # صفحه اصلی و جستجو
    path('', views.skill_list, name='skill_list'),
    path('search/', views.skill_search, name='skill_search'),

    # جزئیات مهارت و لایک
    path('skill/<int:skill_id>/', views.skill_detail, name='skill_detail'),
    path('skill/<int:pk>/like/', views.toggle_like, name='toggle_like'),

    # حساب کاربری
    path('login/', views.login, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.logout, name='logout'),

    # صفحات کاربر و سایت
    path('profile/', views.profile, name='profile'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
]
