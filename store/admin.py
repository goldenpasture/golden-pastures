from django.contrib import admin, messages

from .emails import send_order_shipped_email, send_payment_confirmed_email
from .models import Category, Order, OrderItem, PaymentMethod, Product

admin.site.site_header = "Golden Pastures Beef — Admin"
admin.site.site_title = "Golden Pastures Beef Admin"
admin.site.index_title = "Store dashboard"


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "sort_order")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "compare_at_price", "in_stock", "is_active", "is_featured")
    list_editable = ("price", "in_stock", "is_active", "is_featured")
    list_filter = ("category", "is_active", "in_stock", "is_featured")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(PaymentMethod)
class PaymentMethodAdmin(admin.ModelAdmin):
    """
    This is the on/off switch for PayPal, Cash App, Chime, etc.
    Untick 'is_active' (or edit the handle) and it takes effect immediately
    on the live checkout page - no code changes needed.
    """
    list_display = ("name", "handle", "is_active", "sort_order")
    list_editable = ("handle", "is_active", "sort_order")


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product", "product_name", "unit_price", "quantity", "line_total")
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "full_name", "email", "phone", "payment_method", "status", "total", "created_at")
    list_filter = ("status", "payment_method")
    search_fields = ("full_name", "email", "phone")
    readonly_fields = ("subtotal", "total", "created_at", "updated_at")
    inlines = [OrderItemInline]
    actions = ["mark_payment_confirmed", "mark_shipped", "mark_delivered"]

    @admin.action(description="Mark payment confirmed & email customer")
    def mark_payment_confirmed(self, request, queryset):
        count = 0
        for order in queryset:
            order.status = Order.STATUS_PAYMENT_CONFIRMED
            order.save(update_fields=["status"])
            send_payment_confirmed_email(order)
            count += 1
        self.message_user(request, f"{count} order(s) marked as payment confirmed.", messages.SUCCESS)

    @admin.action(description="Mark shipped & email customer")
    def mark_shipped(self, request, queryset):
        count = 0
        for order in queryset:
            order.status = Order.STATUS_SHIPPED
            order.save(update_fields=["status"])
            send_order_shipped_email(order)
            count += 1
        self.message_user(request, f"{count} order(s) marked as shipped.", messages.SUCCESS)

    @admin.action(description="Mark delivered")
    def mark_delivered(self, request, queryset):
        queryset.update(status=Order.STATUS_DELIVERED)
