from django.urls import path
from . import views

urlpatterns=[
    path('',views.skill_list, name='skill_list'),
    path('search/', views.skill_search, name='skill_search'),
    path('<int:skill_id>/', views.skill_detail, name='skill_detail'),
    path('skill/<int:pk>/like/', views.toggle_like, name='toggle_like'),
    path('login/', views.login, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.logout, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
]