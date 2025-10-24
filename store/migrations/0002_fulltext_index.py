# store/migrations/0002_fulltext_index.py
from django.db import migrations

class Migration(migrations.Migration):
    dependencies = [
        ('store', '0001_initial'),
    ]

    operations = [
        migrations.RunSQL(
            sql="""
                CREATE INDEX IF NOT EXISTS store_product_search_idx
                ON store_product
                USING GIN (to_tsvector('english', coalesce(name,'') || ' ' || coalesce(description,'')));
            """,
            reverse_sql="""
                DROP INDEX IF EXISTS store_product_search_idx;
            """
        )
    ]
