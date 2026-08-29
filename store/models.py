from decimal import Decimal

from django.db import models
from django.urls import reverse


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=110, unique=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name="products")
    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=160, unique=True)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    compare_at_price = models.DecimalField(
        max_digits=8, decimal_places=2, null=True, blank=True,
        help_text="Optional. Shown crossed out next to the price when higher than the price.",
    )
    image = models.ImageField(upload_to="products/", blank=True, null=True)
    in_stock = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True, help_text="Untick to hide this product from the site.")
    is_featured = models.BooleanField(default=False)
    sort_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["sort_order", "name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("store:product_detail", args=[self.slug])

    @property
    def is_on_sale(self):
        return bool(self.compare_at_price and self.compare_at_price > self.price)


class PaymentMethod(models.Model):
    """
    A manual, tag-based payment option (PayPal, Cash App, Chime, etc).
    Nothing here charges a card automatically - the customer copies the
    handle/tag shown at checkout and pays outside the site, then the order
    sits as 'awaiting confirmation' until an admin marks it paid.
    """
    name = models.CharField(max_length=60, help_text="e.g. PayPal, Cash App, Chime")
    handle = models.CharField(max_length=120, help_text="e.g. $GoldenPasturesBeef or your PayPal.me link")
    instructions = models.TextField(
        blank=True,
        help_text="Shown to the customer at checkout under the handle, e.g. 'Send as Friends & Family'.",
    )
    is_active = models.BooleanField(default=True, help_text="Untick to hide this option at checkout instantly.")
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "name"]

    def __str__(self):
        status = "active" if self.is_active else "hidden"
        return f"{self.name} ({status})"


class Order(models.Model):
    STATUS_NO_PROOF = "no_proof"
    STATUS_AWAITING_PAYMENT = "awaiting_payment"
    STATUS_PAYMENT_CONFIRMED = "payment_confirmed"
    STATUS_SHIPPED = "shipped"
    STATUS_DELIVERED = "delivered"
    STATUS_CANCELLED = "cancelled"

    STATUS_CHOICES = [
        (STATUS_NO_PROOF, "No payment proof yet"),
        (STATUS_AWAITING_PAYMENT, "Awaiting payment confirmation"),
        (STATUS_PAYMENT_CONFIRMED, "Payment confirmed"),
        (STATUS_SHIPPED, "Shipped"),
        (STATUS_DELIVERED, "Delivered"),
        (STATUS_CANCELLED, "Cancelled"),
    ]

    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    address_line1 = models.CharField(max_length=200)
    address_line2 = models.CharField(max_length=200, blank=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    zip_code = models.CharField(max_length=20)
    delivery_notes = models.TextField(blank=True)

    payment_method = models.ForeignKey(PaymentMethod, on_delete=models.SET_NULL, null=True, related_name="orders")
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default=STATUS_NO_PROOF)

    payment_proof = models.ImageField(
        upload_to="payment_proofs/", blank=True, null=True,
        help_text="Screenshot the customer uploaded showing proof of payment.",
    )

    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    shipping_fee = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("0.00"))
    total = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Order #{self.pk} - {self.full_name}"

    def recalculate_total(self):
        self.subtotal = sum((item.line_total for item in self.items.all()), Decimal("0.00"))
        self.total = self.subtotal + self.shipping_fee
        self.save(update_fields=["subtotal", "total"])


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    product_name = models.CharField(max_length=150)
    unit_price = models.DecimalField(max_digits=8, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)

    @property
    def line_total(self):
        return self.unit_price * self.quantity

    def __str__(self):
        return f"{self.quantity} x {self.product_name}"


class SiteSettings(models.Model):
    """
    Singleton (always pk=1) holding everything an admin should be able to
    flip on the fly: the announcement bar, free shipping threshold, and the
    text shown on the static info pages.
    """
    announcement_enabled = models.BooleanField(
        default=True, help_text="Master on/off switch for the scrolling bar above the nav.",
    )
    free_shipping_enabled = models.BooleanField(default=True)
    free_shipping_threshold = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("175.00"))
    standard_shipping_fee = models.DecimalField(
        max_digits=8, decimal_places=2, default=Decimal("15.00"),
        help_text="Flat fee charged at checkout when the order is below the free-shipping threshold.",
    )


    contact_email = models.EmailField(default="goldenpasturesbeef@gmail.com")
    contact_phone = models.CharField(max_length=40, blank=True)
    contact_address = models.TextField(blank=True)
    support_whatsapp = models.CharField(
        max_length=32, blank=True,
        help_text="Digits only with country code, e.g. 1 202 555 0123 (no + or spaces).",
    )

    company_about = models.TextField(
        blank=True, help_text="Shown on the 'Our Company' page.",
        default="Golden Pastures Beef raises cattle on open pasture and delivers "
                "clean, honest beef straight to your door.",
    )
    services_content = models.TextField(
        blank=True, help_text="Shown on the 'Services and Cutting' page.",
        default="We offer custom cutting, bulk orders, and freezer bundles "
                "sized for any household.",
    )

    class Meta:
        verbose_name = "Site Settings"
        verbose_name_plural = "Site Settings"

    def __str__(self):
        return "Site Settings"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    def shipping_fee_for(self, subtotal):
        """Returns the shipping fee that applies to a given cart subtotal."""
        if self.free_shipping_enabled and subtotal >= self.free_shipping_threshold:
            return Decimal("0.00")
        return self.standard_shipping_fee


class AnnouncementMessage(models.Model):
    """One line of rotating text in the announcement bar, e.g.
    'Big Discounts Going on Now!'. Independent of the free-shipping line,
    which is generated automatically from SiteSettings when enabled."""
    text = models.CharField(max_length=200)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "id"]

    def __str__(self):
        return self.text


class FAQItem(models.Model):
    question = models.CharField(max_length=200)
    answer = models.TextField()
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "id"]
        verbose_name = "FAQ item"

    def __str__(self):
        return self.question


class ContactMessage(models.Model):
    """A message a buyer sends to the admin via the Info & Contact page."""
    name = models.CharField(max_length=150)
    email = models.EmailField()
    message = models.TextField()
    is_resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} - {self.created_at:%Y-%m-%d}"