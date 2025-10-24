from django.contrib import admin
from .models import Category, Product, InventoryLog, Order, OrderItem

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    search_fields = ('name','slug')
    list_display = ('name','slug','parent')

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    search_fields = ('name','sku')
    list_display = ('sku','name','price','qty','category','active')
    list_filter = ('category','active')
    readonly_fields = ('created_at',)

@admin.register(InventoryLog)
class InventoryLogAdmin(admin.ModelAdmin):
    list_display = ('product','delta','reason','order_id','created_by','created_at')
    list_filter = ('reason',)

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id','user','status','total_amount','created_at')
    inlines = [OrderItemInline]
