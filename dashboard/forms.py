from django import forms

from store.models import (
    AnnouncementMessage, Category, FAQItem, Order, PaymentMethod, Product, SiteSettings,
)


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            "name", "slug", "category", "description", "price", "compare_at_price",
            "image", "in_stock", "is_active", "is_featured", "sort_order",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
        }


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name", "slug", "sort_order"]


class PaymentMethodForm(forms.ModelForm):
    class Meta:
        model = PaymentMethod
        fields = ["name", "handle", "instructions", "is_active", "sort_order"]
        widgets = {"instructions": forms.Textarea(attrs={"rows": 2})}


class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = AnnouncementMessage
        fields = ["text", "is_active", "sort_order"]


class FAQForm(forms.ModelForm):
    class Meta:
        model = FAQItem
        fields = ["question", "answer", "is_active", "sort_order"]
        widgets = {"answer": forms.Textarea(attrs={"rows": 3})}


class SiteSettingsForm(forms.ModelForm):
    class Meta:
        model = SiteSettings
        fields = [
            "announcement_enabled", "free_shipping_enabled", "free_shipping_threshold",
            "standard_shipping_fee",
            "contact_email", "contact_phone", "contact_address", "support_whatsapp",
            "company_about", "services_content",
        ]
        widgets = {
            "contact_address": forms.Textarea(attrs={"rows": 2}),
            "company_about": forms.Textarea(attrs={"rows": 4}),
            "services_content": forms.Textarea(attrs={"rows": 4}),
        }


class OrderStatusForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ["status"]