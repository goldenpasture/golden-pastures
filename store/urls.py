from django.urls import path

from . import views

app_name = "store"

urlpatterns = [
    path("", views.home, name="home"),
    path("product/<slug:slug>/", views.product_detail, name="product_detail"),
    path("cart/", views.cart_detail, name="cart_detail"),
    path("cart/add/<int:product_id>/", views.cart_add, name="cart_add"),
    path("cart/update/<int:product_id>/", views.cart_update, name="cart_update"),
    path("cart/remove/<int:product_id>/", views.cart_remove, name="cart_remove"),
    path("checkout/", views.checkout, name="checkout"),
    path("order/<int:order_id>/confirmation/", views.order_confirmation, name="order_confirmation"),
    path("search/", views.search, name="search"),
    path("our-company/", views.our_company, name="our_company"),
    path("services-and-cutting/", views.services, name="services"),
    path("faq/", views.faq, name="faq"),
    path("info-and-contact/", views.contact, name="contact"),
]
