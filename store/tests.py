from django.test import TestCase
from .models import Product, Category
from .services import perform_purchase, InsufficientStockError

class InventoryTest(TestCase):
    def setUp(self):
        self.cat = Category.objects.create(name='c1', slug='c1')
        self.p = Product.objects.create(sku='T001', name='Test', price=10, category=self.cat, qty=5)

    def test_purchase_ok(self):
        order = perform_purchase(None, [{'product_id': self.p.id, 'quantity': 2}])
        self.p.refresh_from_db()
        self.assertEqual(self.p.qty, 3)
        self.assertEqual(order.total_amount, 20)

    def test_insufficient(self):
        with self.assertRaises(InsufficientStockError):
            perform_purchase(None, [{'product_id': self.p.id, 'quantity': 10}])
