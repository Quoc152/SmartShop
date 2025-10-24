# store/views.py
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser, AllowAny
from django.core.cache import cache
from django.db import transaction
from django.db.models import F
from .models import Product, Category, InventoryLog
from .serializers import ProductSerializer, CategorySerializer
from .services import perform_purchase, InsufficientStockError

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminUser]  # only admins can CRUD categories via API

class ProductViewSet(viewsets.ModelViewSet):
    """
    - list/retrieve: public
    - create/update/delete: admin only
    """
    queryset = Product.objects.all().select_related('category')
    serializer_class = ProductSerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [AllowAny()]
        return [IsAdminUser()]

    def list(self, request, *args, **kwargs):
        page = request.query_params.get('page', 1)
        q = request.get_full_path()
        cache_key = f"products_page_{page}_{q}"
        data = cache.get(cache_key)
        if data:
            return Response(data)
        resp = super().list(request, *args, **kwargs)
        cache.set(cache_key, resp.data, timeout=60)
        return resp

@api_view(['POST'])
def purchase(request):
    payload = request.data
    items = payload.get('items', [])
    user_id = payload.get('user_id')
    if not items:
        return Response({'detail': 'No items provided'}, status=400)
    try:
        order = perform_purchase(user_id, items)
    except InsufficientStockError as e:
        return Response({'detail': str(e)}, status=400)
    except Exception as e:
        return Response({'detail': str(e)}, status=400)
    # invalidate cache for affected products
    for it in items:
        pid = it.get('product_id')
        cache.delete(f'product_{pid}')
    return Response({'order_id': order.id, 'total': float(order.total_amount)}, status=201)

@api_view(['POST'])
@permission_classes([IsAdminUser])
def restock(request):
    """
    Body: {"items": [{"product_id": 1, "quantity": 100, "reason": "supplier"}]}
    Admin only. Uses transaction + select_for_update and writes InventoryLog.
    """
    items = request.data.get('items', [])
    if not items:
        return Response({'detail': 'No items'}, status=400)

    # unique product ids ordered to avoid deadlocks
    product_ids = sorted({int(it['product_id']) for it in items})
    with transaction.atomic():
        products_qs = Product.objects.select_for_update().filter(pk__in=product_ids).order_by('id')
        products = {p.id: p for p in products_qs}
        for it in items:
            pid = int(it['product_id']); qty = int(it['quantity']); reason = it.get('reason', 'restock')
            prod = products.get(pid)
            if prod is None:
                return Response({'detail': f'Product {pid} not found'}, status=404)
            # update using F expression
            Product.objects.filter(pk=pid).update(qty=F('qty') + qty)
            InventoryLog.objects.create(product=prod, delta=qty, reason=reason, created_by=request.user if request.user.is_authenticated else None)
        # invalidate caches for affected products
        for pid in product_ids:
            cache.delete(f'product_{pid}')
    return Response({'detail': 'restocked'}, status=200)
