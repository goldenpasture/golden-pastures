from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string


def send_order_received_email(order):
    subject = f"We've received your order #{order.pk} - {settings.STORE_NAME}"
    body = render_to_string("store/emails/order_received.txt", {"order": order})
    send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [order.email], fail_silently=True)

    # Quiet internal heads-up so an admin knows to watch for the payment.
    admin_body = render_to_string("store/emails/admin_new_order.txt", {"order": order})
    send_mail(
        f"New order #{order.pk} awaiting payment confirmation",
        admin_body,
        settings.DEFAULT_FROM_EMAIL,
        [settings.STORE_ADMIN_EMAIL],
        fail_silently=True,
    )


def send_payment_confirmed_email(order):
    subject = f"Payment confirmed - order #{order.pk} is being prepared"
    body = render_to_string("store/emails/payment_confirmed.txt", {"order": order})
    send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [order.email], fail_silently=True)


def send_order_shipped_email(order):
    subject = f"Your order #{order.pk} has shipped!"
    body = render_to_string("store/emails/order_shipped.txt", {"order": order})
    send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [order.email], fail_silently=True)


def send_contact_message_email(contact_message):
    subject = f"New message from {contact_message.name} - {settings.STORE_NAME} Contact Form"
    body = render_to_string("store/emails/contact_message.txt", {"contact_message": contact_message})
    send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [settings.STORE_ADMIN_EMAIL], fail_silently=True)


def send_payment_proof_uploaded_email(order):
    """Fires only when a buyer actually uploads a screenshot — cuts through
    the noise of fake/unpaid 'awaiting payment' orders sitting in the dashboard."""
    subject = f"Payment screenshot uploaded - order #{order.pk}"
    body = render_to_string("store/emails/admin_payment_proof.txt", {"order": order})
    send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [settings.STORE_ADMIN_EMAIL], fail_silently=True)