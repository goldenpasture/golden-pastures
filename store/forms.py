from django import forms

from .models import ContactMessage, Order, PaymentMethod


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ["name", "email", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Your name"}),
            "email": forms.EmailInput(attrs={"placeholder": "Your email"}),
            "message": forms.Textarea(attrs={"placeholder": "How can we help?", "rows": 5}),
        }


class CheckoutForm(forms.ModelForm):
    payment_method = forms.ModelChoiceField(
        queryset=PaymentMethod.objects.filter(is_active=True),
        empty_label=None,
        widget=forms.RadioSelect,
    )

    class Meta:
        model = Order
        fields = [
            "full_name", "email", "phone",
            "address_line1", "address_line2", "city", "state", "zip_code",
            "delivery_notes", "payment_method",
        ]
        widgets = {
            "full_name": forms.TextInput(attrs={"placeholder": "Full name"}),
            "email": forms.EmailInput(attrs={"placeholder": "Email address"}),
            "phone": forms.TextInput(attrs={"placeholder": "Phone number"}),
            "address_line1": forms.TextInput(attrs={"placeholder": "Street address"}),
            "address_line2": forms.TextInput(attrs={"placeholder": "Apt, suite, etc. (optional)"}),
            "city": forms.TextInput(attrs={"placeholder": "City"}),
            "state": forms.TextInput(attrs={"placeholder": "State"}),
            "zip_code": forms.TextInput(attrs={"placeholder": "ZIP code"}),
            "delivery_notes": forms.Textarea(attrs={"placeholder": "Delivery notes (optional)", "rows": 3}),
        }


class PaymentProofForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ["payment_proof"]