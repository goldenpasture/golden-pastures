from django.urls import path

from . import views

app_name = "dashboard"

urlpatterns = [
    path("login/", views.DashboardLoginView.as_view(), name="login"),
    path("logout/", views.DashboardLogoutView.as_view(), name="logout"),
    path("", views.home, name="home"),

    path("products/", views.product_list, name="product_list"),
    path("products/new/", views.product_edit, name="product_create"),
    path("products/<int:pk>/edit/", views.product_edit, name="product_edit"),
    path("products/<int:pk>/delete/", views.product_delete, name="product_delete"),

    path("categories/", views.category_list, name="category_list"),
    path("categories/new/", views.category_edit, name="category_create"),
    path("categories/<int:pk>/edit/", views.category_edit, name="category_edit"),
    path("categories/<int:pk>/delete/", views.category_delete, name="category_delete"),

    path("orders/", views.order_list, name="order_list"),
    path("orders/<int:pk>/", views.order_detail, name="order_detail"),

    path("payment-methods/", views.payment_method_list, name="payment_method_list"),
    path("payment-methods/new/", views.payment_method_edit, name="payment_method_create"),
    path("payment-methods/<int:pk>/edit/", views.payment_method_edit, name="payment_method_edit"),
    path("payment-methods/<int:pk>/delete/", views.payment_method_delete, name="payment_method_delete"),

    path("announcements/", views.announcement_list, name="announcement_list"),
    path("announcements/new/", views.announcement_edit, name="announcement_create"),
    path("announcements/<int:pk>/edit/", views.announcement_edit, name="announcement_edit"),
    path("announcements/<int:pk>/delete/", views.announcement_delete, name="announcement_delete"),

    path("faq/", views.faq_list, name="faq_list"),
    path("faq/new/", views.faq_edit, name="faq_create"),
    path("faq/<int:pk>/edit/", views.faq_edit, name="faq_edit"),
    path("faq/<int:pk>/delete/", views.faq_delete, name="faq_delete"),

    path("settings/", views.site_settings, name="site_settings"),

    path("messages/", views.contact_inbox, name="contact_inbox"),
    path("messages/<int:pk>/toggle/", views.contact_mark_resolved, name="contact_mark_resolved"),
]
