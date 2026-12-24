
from celery import shared_task

from django.conf import settings
from django.template.loader import render_to_string
from django.core.files.base import ContentFile
from weasyprint import HTML
from .models import SaleReceipt
from .services.email_service import send_sale_receipt_email


@shared_task
def generate_sale_receipt(receipt_id):

    receipt = SaleReceipt.objects.select_related(
        'sale'
    ).get(id=receipt_id)

    sale = receipt.sale

    try:
        # 1. Prepare template context
        context = {
            'receipt': receipt,
            'sale': sale,
            'total': sale.quantity * sale.price,
        }

        # 2. Render Django template into HTML
        html_string = render_to_string(
            'sales/receipt.html',
            context
        )
        

        # 3. Convert HTML into PDF bytes
        pdf_bytes = HTML(
            string=html_string,
            base_url=str(settings.BASE_DIR)
        ).write_pdf()

        # 4. Save PDF using Django's storage backend
        filename = f"receipt-{receipt.receipt_number}.pdf"

        receipt.receipt_file.save(
            filename,
            ContentFile(pdf_bytes),
            save=False
        )

        # 5. Update receipt status
        receipt.receipt_status = 'completed'

        receipt.save(update_fields=[
            'receipt_file',
            'receipt_status'
        ])

        # send email notification
        send_sale_receipt_email(receipt, pdf_bytes)
       
        return {
            'receipt_id': str(receipt.receipt_number),
            'status': 'completed',
            'file': receipt.receipt_file.url,
        }

    except Exception:
        receipt.receipt_status = 'failed'
        receipt.save(update_fields=['receipt_status'])
        raise
