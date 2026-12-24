
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from sales.models import SaleReceipt



def send_sale_receipt_email(receipt: SaleReceipt, pdf_bytes):

    sale = receipt.sale

    context = {
        'receipt': receipt,
        'sale': sale,
        'total': sale.quantity * sale.price,
    }

    html_message = render_to_string(
        'emails/receipt.html',
        context
    )

    plain_message = strip_tags(html_message)

    email = EmailMultiAlternatives(
        subject=f"Your Sale Receipt - {receipt.receipt_number}",
        body=plain_message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[sale.customer_email],
    )

    email.attach_alternative(
        html_message,
        'text/html'
    )

    email.attach(
        f"receipt-{receipt.receipt_number}.pdf",
        pdf_bytes,
        'application/pdf'
    )

    return email.send(fail_silently=False)
