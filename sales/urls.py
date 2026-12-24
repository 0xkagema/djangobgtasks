from django.urls import path
from . import views

urlpatterns = [
    path('create/', views.CreateSaleView.as_view(), name='create-sale'),
    path('receipt/<uuid:receipt_id>/', views.ReceiptStatusView.as_view(), name='receipt-status'),

]