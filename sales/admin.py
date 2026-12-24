from django.contrib import admin
from .models import Sale, SaleReceipt

@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ('product_name', 'quantity', 'price', 'sale_date', 'customer_email')
    search_fields = ('product_name', 'customer_email')
    list_filter = ('sale_date',)

@admin.register(SaleReceipt)
class SaleReceiptAdmin(admin.ModelAdmin):
    list_display = ('receipt_number', 'sale', 'receipt_status', 'receipt_file')
    search_fields = ('receipt_number',)
    list_filter = ('receipt_status',)
