
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include


urlpatterns = [
    path('admin/', admin.site.urls),

    # سبد یادگیری، علاقه‌مندی‌ها و نظرات
    path('order/', include('order.urls')),

    # صفحات اصلی و حساب کاربری
    path('', include('skills.urls')),
]


if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )
