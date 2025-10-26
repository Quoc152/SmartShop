from django.contrib import admin
from django.urls import path, include
from rest_framework import routers
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from store import views as store_views

router = routers.DefaultRouter()
router.register(r'products', store_views.ProductViewSet, basename='product')
router.register(r'categories', store_views.CategoryViewSet, basename='category')
router.register(r'inventory-logs', store_views.InventoryLogViewSet, basename='inventorylog')

schema_view = get_schema_view(openapi.Info(title='SmartShop API', default_version='v1'), public=True)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include((router.urls, 'api'))),
    path('api-auth/', include('rest_framework.urls')),
    path('api/purchase/', store_views.purchase, name='purchase'),
    path('api/restock/', store_views.restock, name='restock'),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
]
