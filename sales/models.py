from django.db import models
from rest_framework import serializers
import uuid

class Sale(models.Model):
    product_name = models.CharField(max_length=255)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    sale_date = models.DateTimeField(auto_now_add=True)
    customer_email = models.EmailField(blank=True, null=True)

    def __str__(self):
        return f"{self.product_name} - {self.quantity} units at ${self.price}"


class SaleReceipt(models.Model):
    receipt_status_choices = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    sale = models.ForeignKey(
        Sale,
        on_delete=models.CASCADE,
        
    )

    receipt_number = models.UUIDField(
        default=uuid.uuid4,
        editable=False,
        unique=True
    )

    receipt_status = models.CharField(
        max_length=20,
        choices=receipt_status_choices,
        default='pending'
    )

    receipt_file = models.FileField(
        upload_to='receipts/',
        blank=True,
        null=True
    )
class SaleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sale
        fields = '__all__'