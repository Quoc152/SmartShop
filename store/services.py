from django.db import transaction
from django.db.models import F
from .models import Product, Order, OrderItem, InventoryLog

class InsufficientStockError(Exception):
    pass

def perform_purchase(user_id, items):
    """
    items: list of {'product_id': int, 'quantity': int}
    returns Order
    """
    with transaction.atomic():
        product_ids = sorted([int(it['product_id']) for it in items])
        products_qs = Product.objects.select_for_update().filter(pk__in=product_ids).order_by('id')
        products = {p.id: p for p in products_qs}
        order = Order.objects.create(user_id=user_id)
        total = 0
        for it in items:
            pid = int(it['product_id']); qty = int(it['quantity'])
            product = products.get(pid)
            if product is None:
                raise ValueError(f'Product {pid} not found')
            if product.qty < qty:
                raise InsufficientStockError(f'Insufficient stock for {product.sku}')
            Product.objects.filter(pk=pid).update(qty=F('qty') - qty)
            OrderItem.objects.create(order=order, product=product, price=product.price, quantity=qty, line_total=product.price * qty)
            InventoryLog.objects.create(product=product, delta=-qty, reason='purchase', order_id=str(order.id))
            total += product.price * qty
        order.total_amount = total
        order.status = 'CONFIRMED'
        order.save()
    return order
