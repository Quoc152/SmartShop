#!/bin/bash
set -e

echo "🚀 Starting SmartShop Django backend..."

# === Wait for Postgres to be ready ===
echo "⏳ Checking PostgreSQL connection..."
until python -c "import psycopg2; import os;
try:
    conn = psycopg2.connect(
        dbname=os.getenv('POSTGRES_DB'),
        user=os.getenv('POSTGRES_USER'),
        password=os.getenv('POSTGRES_PASSWORD'),
        host=os.getenv('DATABASE_HOST'),
        port=os.getenv('DATABASE_PORT')
    )
    conn.close()
    print('✅ PostgreSQL is ready')
except Exception:
    import sys; sys.exit(1)
" 2>/dev/null; do
  sleep 2
done

# === Apply migrations & collect static ===
echo "📦 Applying migrations..."
python manage.py migrate --noinput

echo "📁 Collecting static files..."
python manage.py collectstatic --noinput

# === Auto create superuser if not exists ===
echo "👑 Checking for Django superuser..."
python manage.py shell <<EOF
from django.contrib.auth import get_user_model
User = get_user_model()
import os
username = os.getenv('DJANGO_ADMIN_USER')
email = os.getenv('DJANGO_ADMIN_EMAIL')
password = os.getenv('DJANGO_ADMIN_PASS')
if not User.objects.filter(username=username).exists():
    User.objects.create_superuser(username, email, password)
    print(f"✅ Superuser '{username}' created.")
else:
    print(f"ℹ️ Superuser '{username}' already exists.")
EOF

# === Start Django server ===
echo "🌐 Starting Django development server..."
python manage.py runserver 0.0.0.0:8000
