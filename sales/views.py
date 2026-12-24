from django.db import transaction
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Sale, SaleReceipt, SaleSerializer
from .tasks import generate_sale_receipt
from drf_yasg.utils import swagger_auto_schema
from .forms import SaleForm
from django.shortcuts import get_object_or_404, render


def index(request):
    return render(request, "index.html", {"form": SaleForm()})


def create_sale(request):

    if request.method != "POST":
        return render(
            request, "sales/partials/sale_form.html", {"form": SaleForm()}, status=405
        )

    form = SaleForm(request.POST)

    if not form.is_valid():
        return render(request, "sales/partials/sale_form.html", {"form": form})

    with transaction.atomic():

        sale = form.save()

        receipt = SaleReceipt.objects.create(sale=sale)

        transaction.on_commit(
            lambda: generate_sale_receipt.apply_async(args=[receipt.id], countdown=5)
        )

    return render(request, "sales/partials/receipt_pending.html", {"receipt": receipt})


def receipt_status(request, receipt_id):

    receipt = get_object_or_404(
        SaleReceipt.objects.select_related("sale"), receipt_number=receipt_id
    )

    if receipt.receipt_status == "completed":
        template = "sales/partials/receipt_completed.html"

    elif receipt.receipt_status == "failed":
        template = "sales/partials/receipt_failed.html"

    else:
        template = "sales/partials/receipt_pending.html"

    return render(request, template, {"receipt": receipt})


class ReceiptStatusView(APIView):
    @swagger_auto_schema(
        operation_description="Get the status of a sale receipt.",
        responses={
            200: "Receipt status retrieved successfully.",
            404: "Receipt not found.",
        },
    )
    def get(self, request, receipt_id):

        receipt = get_object_or_404(
            SaleReceipt.objects.select_related("sale"), receipt_number=receipt_id
        )

        response_data = {
            "receipt_id": str(receipt.receipt_number),
            "status": receipt.receipt_status,
        }

        if receipt.receipt_status == "completed":
            response_data["receipt_url"] = request.build_absolute_uri(
                receipt.receipt_file.url
            )

        elif receipt.receipt_status == "failed":
            response_data["message"] = "Receipt generation failed."

        else:
            response_data["message"] = "Receipt is being generated."

        return Response(response_data)


class CreateSaleView(APIView):

    @swagger_auto_schema(
        operation_description="Create a new sale and initiate receipt generation.",
        request_body=SaleSerializer,
        responses={
            202: "Sale created and receipt generation started.",
            400: "Invalid input data.",
        },
    )
    def post(self, request):

        serializer = SaleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        with transaction.atomic():

            sale = serializer.save()

            receipt = SaleReceipt.objects.create(sale=sale)

            transaction.on_commit(lambda: generate_sale_receipt.delay(receipt.id))

        return Response(
            {
                "message": "Sale created. Receipt generation started.",
                "sale_id": sale.id,
                "receipt_id": str(receipt.receipt_number),
                "status": receipt.receipt_status,
            },
            status=status.HTTP_202_ACCEPTED,
        )
