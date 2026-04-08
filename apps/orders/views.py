import json

import stripe
from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.views import View
from django.views.generic import TemplateView

from .models import Order
from .services import Cart, create_order_from_cart, send_order_confirmation_email

stripe.api_key = settings.STRIPE_SECRET_KEY

STRIPE_PLACEHOLDERS = ("sk_test_x", "sk_test_xxx")


def _is_stripe_configured():
    key = settings.STRIPE_SECRET_KEY
    return key and not any(key.startswith(p) for p in STRIPE_PLACEHOLDERS)


class CartDetailView(TemplateView):
    template_name = "orders/cart_detail.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        cart = Cart(self.request.session)
        context["cart"] = cart
        context["total_price"] = cart.get_total_price()
        return context


class CartAddView(View):
    def post(self, request, book_id):
        cart = Cart(request.session)
        cart.add(book_id)
        return redirect(request.META.get("HTTP_REFERER", "books:book_list"))


class CartRemoveView(View):
    def post(self, request, book_id):
        cart = Cart(request.session)
        cart.remove(book_id)
        return redirect("orders:cart_detail")


class CheckoutView(TemplateView):
    template_name = "orders/checkout.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        cart = Cart(self.request.session)
        context["cart"] = cart
        context["total_price"] = cart.get_total_price()
        context["stripe_public_key"] = settings.STRIPE_PUBLIC_KEY
        return context


class CreateCheckoutSessionView(View):
    def post(self, request):
        cart = Cart(request.session)
        if len(cart) == 0:
            return redirect("orders:cart_detail")

        first_name = request.POST.get("first_name", "")
        last_name = request.POST.get("last_name", "")
        email = request.POST.get("email", "")

        if not all([first_name, last_name, email]):
            return redirect("orders:checkout")

        order = create_order_from_cart(
            user=request.user,
            cart=cart,
            email=email,
            first_name=first_name,
            last_name=last_name,
        )

        send_order_confirmation_email(order)

        # Якщо Stripe не налаштований — одразу помічаємо як оплачене
        if not _is_stripe_configured():
            order.paid = True
            order.save(update_fields=["paid"])
            return redirect("orders:checkout_success", order_id=order.pk)

        line_items = []
        for item in order.items.select_related("book").all():
            line_items.append({
                "price_data": {
                    "currency": "uah",
                    "unit_amount": int(item.price * 100),
                    "product_data": {
                        "name": item.book.title if item.book else "Книга",
                    },
                },
                "quantity": item.quantity,
            })

        session = stripe.checkout.Session.create(
            mode="payment",
            payment_method_types=["card"],
            line_items=line_items,
            success_url=request.build_absolute_uri(f"/orders/success/{order.pk}/"),
            cancel_url=request.build_absolute_uri("/orders/cart/"),
            client_reference_id=str(order.pk),
            customer_email=email,
        )

        order.stripe_checkout_session_id = session.id
        order.save(update_fields=["stripe_checkout_session_id"])

        return redirect(session.url)


class CheckoutSuccessView(TemplateView):
    template_name = "orders/checkout_success.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["order"] = get_object_or_404(Order, pk=kwargs["order_id"])
        return context


class StripeWebhookView(View):
    def post(self, request):
        payload = request.body
        sig_header = request.headers.get("Stripe-Signature", "")
        webhook_secret = settings.STRIPE_WEBHOOK_SECRET

        try:
            # Дімас, зверни увагу — завжди перевіряй підпис webhook'ів
            # без цього хто завгодно може надіслати фейковий "оплачено" на цей url
            if webhook_secret and not webhook_secret.startswith("whsec_x"):
                event = stripe.Webhook.construct_event(
                    payload, sig_header, webhook_secret,
                )
            else:
                # фоллбек для локальної розробки коли секрет ще не налаштований
                event = stripe.Event.construct_from(
                    json.loads(payload), stripe.api_key,
                )
        except (stripe.error.SignatureVerificationError, ValueError):
            return HttpResponse(status=400)

        if event["type"] == "checkout.session.completed":
            session = event["data"]["object"]
            order_id = session.get("client_reference_id")
            if order_id:
                Order.objects.filter(pk=order_id).update(paid=True)

        return HttpResponse(status=200)
