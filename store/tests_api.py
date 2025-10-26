from django.test import TestCase
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from .models import Category, Product

User = get_user_model()


class ApiFlowTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        # create admin user
        self.admin = User.objects.create_superuser('admin', 'admin@example.com', 'adminpass')
        # create category and products
        self.cat = Category.objects.create(name='c-api', slug='c-api')
        self.p1 = Product.objects.create(sku='API001', name='Searchable product', price=9.99, category=self.cat, qty=10)
        self.p2 = Product.objects.create(sku='API002', name='Other product', price=5.00, category=self.cat, qty=0)

    def test_purchase_endpoint_success(self):
        # purchase 2 of p1
        resp = self.client.post('/api/purchase/', {'user_id': None, 'items': [{'product_id': self.p1.id, 'quantity': 2}]}, format='json')
        self.assertEqual(resp.status_code, 201)
        self.p1.refresh_from_db()
        self.assertEqual(self.p1.qty, 8)

    def test_purchase_insufficient(self):
        resp = self.client.post('/api/purchase/', {'user_id': None, 'items': [{'product_id': self.p2.id, 'quantity': 1}]}, format='json')
        self.assertEqual(resp.status_code, 400)

    def test_restock_and_inventorylog_and_search(self):
        # restock requires admin
        self.client.login(username='admin', password='adminpass')
        resp = self.client.post('/api/restock/', {'items': [{'product_id': self.p2.id, 'quantity': 5, 'reason': 'seed'}]}, format='json')
        self.assertEqual(resp.status_code, 200)
        self.p2.refresh_from_db()
        self.assertEqual(self.p2.qty, 5)

        # inventory logs endpoint (admin)
        resp = self.client.get('/api/inventory-logs/')
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertTrue(len(data) >= 1)

        # search products
        resp = self.client.get('/api/products/?q=Searchable')
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        # expect at least one result in results key (DRF pagination)
        self.assertIn('results', data)
        self.assertTrue(any('Searchable' in p['name'] for p in data['results']))
