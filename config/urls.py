
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),

    # مسیرهای اپلیکیشن سفارش و تعاملات
    path('order/', include('order.urls')),

    # مسیرهای اصلی مهارت‌ها
    path('', include('skills.urls')),
]

urlpatterns += static(
    settings.MEDIA_URL,
    document_root=settings.MEDIA_ROOT
)
