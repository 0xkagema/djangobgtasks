from django.urls import path
from . import views

urlpatterns = [
    path("api/sales/create/", views.CreateSaleView.as_view(), name="create-sale"),
    path(
        "api/sales/receipt/<uuid:receipt_id>/",
        views.ReceiptStatusView.as_view(),
        name="receipt-status",
    ),
    path("", views.index, name="index"),
    path("sales/create/", views.create_sale, name="create-sale-form"),
    path(
        "sales/receipt/<uuid:receipt_id>/",
        views.receipt_status,
        name="receipt-status-form",
    ),
]
