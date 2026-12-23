
from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Skill,
    contactmessage,
    StudentProfile,
    Like,
    Profile,
    UserPreferences,
    SiteSettings,
)


admin.site.site_header = 'مدیریت تبادل مهارت دانشجویان'
admin.site.site_title = 'تبادل مهارت'
admin.site.index_title = 'پنل مدیریت سامانه'


def _thumb(image, size=60, round_=False):
    if not image:
        return '—'

    radius = '50%' if round_ else '6px'

    return format_html(
        '<img src="{}" style="width:{}px;height:{}px;object-fit:cover;border-radius:{}">',
        image.url, size, size, radius
    )


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'image_preview', 'created_at')
    search_fields = ('name', 'category')
    readonly_fields = ('image_preview',)

    @admin.display(description='پیش‌نمایش عکس')
    def image_preview(self, obj):
        return _thumb(obj.image)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'image_preview')
    list_select_related = ('user',)
    search_fields = ('user__username',)
    readonly_fields = ('image_preview',)

    @admin.display(description='پیش‌نمایش عکس')
    def image_preview(self, obj):
        return _thumb(obj.image, round_=True)


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'student_id', 'major')
    list_select_related = ('user',)
    list_filter = ('major',)
    search_fields = ('user__username', 'student_id')


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ('user', 'skill', 'created_at')
    list_select_related = ('user', 'skill')
    list_filter = ('skill',)
    ordering = ('-created_at',)


@admin.register(contactmessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'created_at')
    search_fields = ('name', 'email', 'subject')
    ordering = ('-created_at',)


@admin.register(UserPreferences)
class UserPreferencesAdmin(admin.ModelAdmin):
    list_display = ('user', 'theme', 'font_size', 'font_family')
    list_select_related = ('user',)
    list_filter = ('theme', 'font_size', 'font_family')
    search_fields = ('user__username',)


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    list_display = (
        'site_name',
        'primary_color',
        'theme',
        'font_family',
        'updated_at',
    )

    readonly_fields = ('updated_at', 'logo_preview', 'favicon_preview')

    fieldsets = (
        ('اطلاعات سایت', {
            'fields': ('site_name', 'tagline')
        }),
        ('ظاهر سایت', {
            'fields': (
                'logo',
                'logo_preview',
                'favicon',
                'favicon_preview',
                'primary_color',
                'theme',
                'font_family',
            )
        }),
        ('اطلاعات تکمیلی', {
            'fields': ('updated_at',)
        }),
    )

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.display(description='پیش‌نمایش لوگو')
    def logo_preview(self, obj):
        return _thumb(obj.logo, size=100)

    @admin.display(description='پیش‌نمایش آیکون')
    def favicon_preview(self, obj):
        return _thumb(obj.favicon, size=50)
