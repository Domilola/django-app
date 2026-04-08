from django.urls import path

from . import views

app_name = "orders"

urlpatterns = [
    path("cart/", views.CartDetailView.as_view(), name="cart_detail"),
    path("cart/add/<int:book_id>/", views.CartAddView.as_view(), name="cart_add"),
    path("cart/remove/<int:book_id>/", views.CartRemoveView.as_view(), name="cart_remove"),
    path("checkout/", views.CheckoutView.as_view(), name="checkout"),
    path("checkout/create/", views.CreateCheckoutSessionView.as_view(), name="checkout_create"),
    path("success/<int:order_id>/", views.CheckoutSuccessView.as_view(), name="checkout_success"),
    path("webhook/", views.StripeWebhookView.as_view(), name="webhook"),
]
