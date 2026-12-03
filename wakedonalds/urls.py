# wakedonalds/urls.py

from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView
from core.views import health_check, menu_view


urlpatterns = [
    # Send visitors on the bare domain to the menu instead of a 404.
    path('', RedirectView.as_view(pattern_name='menu', permanent=False)),
    # Sprint 5 - Task 5.1
    # Must appear before the main admin/ route.
    path('admin/reports/', include('products.urls')),
    path('admin/', admin.site.urls),
    path('i18n/', include('django.conf.urls.i18n')),
    path('api/health/', health_check, name='health-check'),
    path('api/cart/', include('cart.urls')),
    path('api/inventory/', include('inventory.urls')),
    path('', include('orders.tracking_urls')),
    path('', include('orders.urls')),
    path('menu/', menu_view, name='menu'),
    path('api/accounts/', include('accounts.urls')),
    path('api/rewards/', include('rewards.urls')),
]
