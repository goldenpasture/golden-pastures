from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy

from store.emails import send_order_shipped_email, send_payment_confirmed_email
from store.models import (
    AnnouncementMessage, Category, ContactMessage, FAQItem, Order, PaymentMethod,
    Product, SiteSettings,
)

from .forms import (
    AnnouncementForm, CategoryForm, FAQForm, OrderStatusForm, PaymentMethodForm,
    ProductForm, SiteSettingsForm,
)

staff_required = user_passes_test(lambda u: u.is_active and u.is_staff, login_url="dashboard:login")


class DashboardLoginView(LoginView):
    template_name = "dashboard/login.html"
    redirect_authenticated_user = True


class DashboardLogoutView(LogoutView):
    next_page = reverse_lazy("dashboard:login")


@login_required(login_url="dashboard:login")
@staff_required
def home(request):
    context = {
        "product_count": Product.objects.count(),
        "awaiting_count": Order.objects.filter(status=Order.STATUS_AWAITING_PAYMENT).count(),
        "unread_messages": ContactMessage.objects.filter(is_resolved=False).count(),
        "recent_orders": Order.objects.all()[:8],
    }
    return render(request, "dashboard/home.html", context)


# ---------------------------------------------------------------- products
@login_required(login_url="dashboard:login")
@staff_required
def product_list(request):
    products = Product.objects.select_related("category").all()
    return render(request, "dashboard/product_list.html", {"products": products})


@login_required(login_url="dashboard:login")
@staff_required
def product_edit(request, pk=None):
    product = get_object_or_404(Product, pk=pk) if pk else None
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, "Product saved.")
            return redirect("dashboard:product_list")
    else:
        form = ProductForm(instance=product)
    return render(request, "dashboard/product_form.html", {"form": form, "product": product})


@login_required(login_url="dashboard:login")
@staff_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        product.delete()
        messages.success(request, "Product deleted.")
        return redirect("dashboard:product_list")
    return render(request, "dashboard/confirm_delete.html", {"object": product, "type_name": "product"})


# ---------------------------------------------------------------- categories
@login_required(login_url="dashboard:login")
@staff_required
def category_list(request):
    categories = Category.objects.all()
    return render(request, "dashboard/category_list.html", {"categories": categories})


@login_required(login_url="dashboard:login")
@staff_required
def category_edit(request, pk=None):
    category = get_object_or_404(Category, pk=pk) if pk else None
    if request.method == "POST":
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, "Category saved.")
            return redirect("dashboard:category_list")
    else:
        form = CategoryForm(instance=category)
    return render(request, "dashboard/simple_form.html", {"form": form, "title": "Category"})


@login_required(login_url="dashboard:login")
@staff_required
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == "POST":
        category.delete()
        messages.success(request, "Category deleted.")
        return redirect("dashboard:category_list")
    return render(request, "dashboard/confirm_delete.html", {"object": category, "type_name": "category"})


# ---------------------------------------------------------------- orders
@login_required(login_url="dashboard:login")
@staff_required
def order_list(request):
    orders = Order.objects.all()
    status_filter = request.GET.get("status")
    if status_filter:
        orders = orders.filter(status=status_filter)
    return render(
        request, "dashboard/order_list.html",
        {"orders": orders, "status_choices": Order.STATUS_CHOICES, "status_filter": status_filter},
    )


@login_required(login_url="dashboard:login")
@staff_required
def order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk)
    previous_status = order.status
    if request.method == "POST":
        form = OrderStatusForm(request.POST, instance=order)
        if form.is_valid():
            new_status = form.cleaned_data["status"]
            form.save()
            if new_status != previous_status:
                if new_status == Order.STATUS_PAYMENT_CONFIRMED:
                    send_payment_confirmed_email(order)
                elif new_status == Order.STATUS_SHIPPED:
                    send_order_shipped_email(order)
            messages.success(request, f"Order #{order.pk} updated to '{order.get_status_display()}'.")
            return redirect("dashboard:order_detail", pk=order.pk)
    else:
        form = OrderStatusForm(instance=order)
    return render(request, "dashboard/order_detail.html", {"order": order, "form": form})


# ---------------------------------------------------------------- payment methods
@login_required(login_url="dashboard:login")
@staff_required
def payment_method_list(request):
    payment_methods = PaymentMethod.objects.all()
    return render(request, "dashboard/payment_method_list.html", {"payment_methods": payment_methods})


@login_required(login_url="dashboard:login")
@staff_required
def payment_method_edit(request, pk=None):
    pm = get_object_or_404(PaymentMethod, pk=pk) if pk else None
    if request.method == "POST":
        form = PaymentMethodForm(request.POST, instance=pm)
        if form.is_valid():
            form.save()
            messages.success(request, "Payment method saved.")
            return redirect("dashboard:payment_method_list")
    else:
        form = PaymentMethodForm(instance=pm)
    return render(request, "dashboard/simple_form.html", {"form": form, "title": "Payment Method"})


@login_required(login_url="dashboard:login")
@staff_required
def payment_method_delete(request, pk):
    pm = get_object_or_404(PaymentMethod, pk=pk)
    if request.method == "POST":
        pm.delete()
        messages.success(request, "Payment method deleted.")
        return redirect("dashboard:payment_method_list")
    return render(request, "dashboard/confirm_delete.html", {"object": pm, "type_name": "payment method"})


# ---------------------------------------------------------------- announcements
@login_required(login_url="dashboard:login")
@staff_required
def announcement_list(request):
    announcements = AnnouncementMessage.objects.all()
    return render(request, "dashboard/announcement_list.html", {"announcements": announcements})


@login_required(login_url="dashboard:login")
@staff_required
def announcement_edit(request, pk=None):
    ann = get_object_or_404(AnnouncementMessage, pk=pk) if pk else None
    if request.method == "POST":
        form = AnnouncementForm(request.POST, instance=ann)
        if form.is_valid():
            form.save()
            messages.success(request, "Announcement saved.")
            return redirect("dashboard:announcement_list")
    else:
        form = AnnouncementForm(instance=ann)
    return render(request, "dashboard/simple_form.html", {"form": form, "title": "Announcement"})


@login_required(login_url="dashboard:login")
@staff_required
def announcement_delete(request, pk):
    ann = get_object_or_404(AnnouncementMessage, pk=pk)
    if request.method == "POST":
        ann.delete()
        messages.success(request, "Announcement deleted.")
        return redirect("dashboard:announcement_list")
    return render(request, "dashboard/confirm_delete.html", {"object": ann, "type_name": "announcement"})


# ---------------------------------------------------------------- FAQ
@login_required(login_url="dashboard:login")
@staff_required
def faq_list(request):
    faqs = FAQItem.objects.all()
    return render(request, "dashboard/faq_list.html", {"faqs": faqs})


@login_required(login_url="dashboard:login")
@staff_required
def faq_edit(request, pk=None):
    faq = get_object_or_404(FAQItem, pk=pk) if pk else None
    if request.method == "POST":
        form = FAQForm(request.POST, instance=faq)
        if form.is_valid():
            form.save()
            messages.success(request, "FAQ item saved.")
            return redirect("dashboard:faq_list")
    else:
        form = FAQForm(instance=faq)
    return render(request, "dashboard/simple_form.html", {"form": form, "title": "FAQ item"})


@login_required(login_url="dashboard:login")
@staff_required
def faq_delete(request, pk):
    faq = get_object_or_404(FAQItem, pk=pk)
    if request.method == "POST":
        faq.delete()
        messages.success(request, "FAQ item deleted.")
        return redirect("dashboard:faq_list")
    return render(request, "dashboard/confirm_delete.html", {"object": faq, "type_name": "FAQ item"})


# ---------------------------------------------------------------- site settings
@login_required(login_url="dashboard:login")
@staff_required
def site_settings(request):
    settings_obj = SiteSettings.load()
    if request.method == "POST":
        form = SiteSettingsForm(request.POST, instance=settings_obj)
        if form.is_valid():
            form.save()
            messages.success(request, "Site settings updated.")
            return redirect("dashboard:site_settings")
    else:
        form = SiteSettingsForm(instance=settings_obj)
    return render(request, "dashboard/site_settings.html", {"form": form})


# ---------------------------------------------------------------- contact inbox
@login_required(login_url="dashboard:login")
@staff_required
def contact_inbox(request):
    contact_messages = ContactMessage.objects.all()
    return render(request, "dashboard/contact_inbox.html", {"contact_messages": contact_messages})


@login_required(login_url="dashboard:login")
@staff_required
def contact_mark_resolved(request, pk):
    msg = get_object_or_404(ContactMessage, pk=pk)
    if request.method == "POST":
        msg.is_resolved = not msg.is_resolved
        msg.save(update_fields=["is_resolved"])
    return redirect("dashboard:contact_inbox")
