from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.template.loader import render_to_string

from apps.books.models import Book

from .models import Order, OrderItem


class Cart:
    # Дімас, зверни увагу — кошик живе в сесії, а не в базі
    # немає сенсу плодити таблички для тимчаскових даних
    SESSION_KEY = "cart"

    def __init__(self, session):
        self.session = session
        self.cart = session.get(self.SESSION_KEY, {})

    def save(self):
        self.session[self.SESSION_KEY] = self.cart
        self.session.modified = True

    def add(self, book_id: int, quantity: int = 1):
        book_id = str(book_id)
        if book_id not in self.cart:
            self.cart[book_id] = {"quantity": 0}
        self.cart[book_id]["quantity"] += quantity
        self.save()

    def remove(self, book_id: int):
        book_id = str(book_id)
        if book_id in self.cart:
            del self.cart[book_id]
            self.save()

    def clear(self):
        self.cart = {}
        self.save()

    def get_total_price(self):
        book_ids = self.cart.keys()
        books = Book.objects.filter(id__in=book_ids)
        total = 0
        for book in books:
            total += book.price * self.cart[str(book.id)]["quantity"]
        return total

    # Дімас, зверни увагу — __iter__ дозволяє робити {% for item in cart %} прямо в темплейті
    # без додаткових сериалізацій і перетворень
    def __iter__(self):
        book_ids = self.cart.keys()
        books = Book.objects.filter(id__in=book_ids)
        book_map = {str(b.id): b for b in books}
        for book_id, item_data in self.cart.items():
            book = book_map.get(book_id)
            if book:
                yield {
                    "book": book,
                    "quantity": item_data["quantity"],
                    "price": book.price,
                    "total": book.price * item_data["quantity"],
                }

    def __len__(self):
        return sum(item["quantity"] for item in self.cart.values())


# Дімас, зверни увагу — atomic означає "все або нічого"
# якщо хоч один OrderItem не створиться — відкатиться і Order теж
# без цього буде замовлення без товарів і ти будеш думати куди дівались гроші
@transaction.atomic
def create_order_from_cart(user, cart, email, first_name, last_name):
    order = Order.objects.create(
        user=user if user.is_authenticated else None,
        email=email,
        first_name=first_name,
        last_name=last_name,
        total_price=cart.get_total_price(),
    )

    for item in cart:
        OrderItem.objects.create(
            order=order,
            book=item["book"],
            price=item["price"],
            quantity=item["quantity"],
        )

    cart.clear()
    return order


def send_order_confirmation_email(order):
    subject = f"Bookstore — Замовлення #{order.pk}"
    html_message = render_to_string(
        "orders/emails/order_confirmation.html",
        {"order": order},
    )
    send_mail(
        subject=subject,
        message=f"Ваше замовлення #{order.pk} створено.",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[order.email],
        html_message=html_message,
        fail_silently=False,
    )
