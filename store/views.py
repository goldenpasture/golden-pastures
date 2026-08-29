from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from urllib.parse import quote
from .cart import Cart
from .emails import (
    send_contact_message_email, send_order_received_email,
   
)
from .forms import CheckoutForm, ContactForm
from .models import Category, FAQItem, Order, OrderItem, Product, SiteSettings


def home(request):
    categories = Category.objects.all()
    products = Product.objects.filter(is_active=True).select_related("category")

    category_slug = request.GET.get("category")
    if category_slug:
        products = products.filter(category__slug=category_slug)

    context = {
        "categories": categories,
        "products": products,
        "active_category": category_slug,
    }

    if not category_slug:
        context["featured_products"] = Product.objects.filter(
            is_active=True, is_featured=True
        ).select_related("category")[:8]

        context["recent_products"] = Product.objects.filter(
            is_active=True
        ).select_related("category").order_by("-created_at")[:8]

    return render(request, "store/home.html", context)


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    related = (
        Product.objects.filter(category=product.category, is_active=True)
        .exclude(pk=product.pk)[:4]
    )
    return render(request, "store/product_detail.html", {"product": product, "related": related})


@require_POST
def cart_add(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    cart = Cart(request)
    quantity = int(request.POST.get("quantity", 1) or 1)
    cart.add(product, quantity=max(1, quantity))
    messages.success(request, f"Added {product.name} to your cart.")
    next_url = request.POST.get("next") or "store:cart_detail"
    return redirect(next_url)


@require_POST
def cart_update(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    cart = Cart(request)
    quantity = int(request.POST.get("quantity", 1) or 1)
    cart.set_quantity(product, quantity)
    return redirect("store:cart_detail")


@require_POST
def cart_remove(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    Cart(request).remove(product)
    return redirect("store:cart_detail")


def cart_detail(request):
    return render(request, "store/cart.html", {"cart": Cart(request)})


def checkout(request):
    cart = Cart(request)
    if cart.is_empty():
        messages.info(request, "Your cart is empty — add something tasty first.")
        return redirect("store:home")

    site_settings = SiteSettings.load()
    subtotal = cart.get_total_price()
    shipping_fee = site_settings.shipping_fee_for(subtotal)
    order_total = subtotal + shipping_fee

    whatsapp_link = ""
    if site_settings.support_whatsapp:
        lines = ["Hi, I'd like to order:"]
        for item in cart:
            lines.append(f"- {item['quantity']} x {item['product'].name}")
        lines.append(f"Total: ${order_total}")
        whatsapp_link = f"https://wa.me/{site_settings.support_whatsapp}?text={quote(chr(10).join(lines))}"

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                order = form.save(commit=False)
                order.status = Order.STATUS_NO_PROOF
                order.shipping_fee = shipping_fee
                order.save()
                for item in cart:
                    OrderItem.objects.create(
                        order=order, product=item["product"],
                        product_name=item["product"].name,
                        unit_price=item["price"], quantity=item["quantity"],
                    )
                order.recalculate_total()

            send_order_received_email(order)
            cart.clear()
            return redirect("store:order_confirmation", order_id=order.pk)
    else:
        form = CheckoutForm()

    return render(request, "store/checkout.html", {
        "form": form, "cart": cart,
        "shipping_fee": shipping_fee, "order_total": order_total,
        "whatsapp_link": whatsapp_link,
    })


def order_confirmation(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    site_settings = SiteSettings.load()

    whatsapp_link = ""
    if site_settings.support_whatsapp:
        message = f"Hi, I'd like to pay for order #{order.pk} — total ${order.total}"
        whatsapp_link = f"https://wa.me/{site_settings.support_whatsapp}?text={quote(message)}"

    return render(request, "store/order_confirmation.html", {
        "order": order,
        "settings_obj": site_settings,
        "whatsapp_link": whatsapp_link,
    })
def search(request):
    query = request.GET.get("q", "").strip()
    products = Product.objects.none()
    if query:
        products = Product.objects.filter(is_active=True).filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )
    return render(request, "store/search.html", {"products": products, "query": query})


def our_company(request):
    return render(request, "store/our_company.html", {"settings_obj": SiteSettings.load()})


def services(request):
    return render(request, "store/services.html", {"settings_obj": SiteSettings.load()})


def faq(request):
    faqs = FAQItem.objects.filter(is_active=True)
    return render(request, "store/faq.html", {"faqs": faqs})


def contact(request):
    settings_obj = SiteSettings.load()
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            contact_message = form.save()
            send_contact_message_email(contact_message)
            messages.success(request, "Your message has been sent. We'll get back to you soon.")
            return redirect("store:contact")
    else:
        form = ContactForm()
    return render(request, "store/contact.html", {"form": form, "settings_obj": settings_obj})