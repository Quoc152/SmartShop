from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from store.models import Category, Product
from faker import Faker
import random

User = get_user_model()

class Command(BaseCommand):
    help = 'Seed DB with users, categories and products'

    def handle(self, *args, **options):
        fake = Faker()
        # Users
        # Create users with a default password so they can be used for authentication in tests/dev
        for i in range(100):
            username = f'user{i}'
            email = f'{username}@example.com'
            # create_user will ignore existing usernames if they already exist
            if not User.objects.filter(username=username).exists():
                User.objects.create_user(username=username, email=email, password='password')
        self.stdout.write('Created users (username=user0..user99 password=password)')

        # Categories
        cats = []
        for i in range(100):
            name = fake.unique.word() + f'-{i}'
            cats.append(Category(name=name, slug=name))
        Category.objects.bulk_create(cats, ignore_conflicts=True)
        categories = list(Category.objects.all())
        self.stdout.write('Created categories')

        # Products (10k)
        chunk = 1000
        products = []
        for i in range(10000):
            sku = f'SKU{i:06d}'
            name = fake.sentence(nb_words=4)[:200]
            price = round(random.uniform(5, 500), 2)
            cat = random.choice(categories)
            qty = random.randint(0, 500)
            products.append(Product(sku=sku, name=name, price=price, category=cat, qty=qty))
            if len(products) >= chunk:
                Product.objects.bulk_create(products)
                products = []
                self.stdout.write(f'Inserted {i+1} products')
        if products:
            Product.objects.bulk_create(products)
        self.stdout.write(self.style.SUCCESS('Seeding finished'))
