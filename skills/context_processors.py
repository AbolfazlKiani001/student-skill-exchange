from .models import SiteSettings, UserPreferences


def site_settings(request):
    settings = SiteSettings.load()

    preferences = None

    if request.user.is_authenticated:
        preferences = UserPreferences.objects.filter(
            user=request.user
        ).first()

    # اگر کاربر «فونت پیش‌فرض سایت» را انتخاب کرده باشد،
    # فونت تعیین‌شده توسط مدیر سایت اعمال می‌شود.
    if (
        preferences
        and preferences.font_family
        and preferences.font_family != 'site'
    ):
        active_font = preferences.font_family
    else:
        active_font = settings.font_family

    return {
        'site_settings': settings,
        'user_preferences': preferences,
        'active_font': active_font,
    }