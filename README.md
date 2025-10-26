# SmartShop

E-commerce backend sample sử dụng Django + DRF + PostgreSQL + Redis.

## Yêu cầu hệ thống

- Git
- Docker và Docker Compose

## Cài đặt & Khởi động

1. Clone repository:

```bash
git clone https://github.com/Quoc152/SmartShop.git
cd SmartShop
```

2. Copy file môi trường mẫu (nếu chưa có):

```bash
cp .env.example .env  # file .env đã có sẵn các giá trị mặc định cho development
```

3. Build và khởi động services:

```bash
# Build images và start containers (PostgreSQL + Redis + Django)
docker-compose up -d --build

# Kiểm tra logs để đảm bảo services đã start thành công
docker-compose logs -f
```

4. Tạo dữ liệu mẫu:

```bash
# Tạo 100 users, 100 categories, 10,000 products
docker-compose exec web python manage.py seed_data
```

## Truy cập & Sử dụng

1. Django Admin:

- URL: http://localhost:8000/admin/
- Tài khoản có sẵn:
  - Username: `admin`
  - Password: `admin123`

2. API Documentation:

- Swagger UI: http://localhost:8000/swagger/

3. Tài khoản test:

- Seed script tạo 100 users (user0..user99) với password là `password`
- Ví dụ: username=user1, password=password

## API Endpoints

1. Admin APIs (yêu cầu admin login):

- Categories CRUD: `/api/categories/`
- Inventory Logs: `/api/inventory-logs/`
- Restock: `/api/restock/`

2. Customer APIs (public):

- Browse/Search Products: `/api/products/?q=search_term`
- Create Order: `/api/purchase/`

## Testing & Benchmarking

1. Run test suite:

```bash
docker-compose exec web python manage.py test
```

2. Run benchmark (so sánh performance với/không cache):

```bash
# Từ máy host
python bench/compare_cache.py --url http://localhost:8000/api/products/?page=1 --requests 100

# Hoặc từ trong container
docker-compose exec web python bench/compare_cache.py --url http://127.0.0.1:8000/api/products/?page=1 --requests 100
```

## Database Migrations & Logs

- Migrations được tự động apply khi container start
- Logs được lưu tại: `logs/django.log`
- Xem logs:

```bash
docker-compose exec web cat /app/logs/django.log
```

## Development Tools

1. Export OpenAPI/Swagger:

- Visit http://localhost:8000/swagger/?format=openapi
- Có thể import vào Postman

2. Postman Collection:

- File có sẵn: `postman/SmartShop.postman_collection.json`
