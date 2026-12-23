
from django.contrib import admin
from .models import Cart, Comment


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('user', 'skill', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'skill__name')


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('user', 'skill', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'skill__name', 'text')
