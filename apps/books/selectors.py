from django.db.models import Count, Q

from .models import Book


def get_books_by_category(category_slug):
    return (
        Book.objects.select_related("category")
        .filter(category__slug=category_slug, stock__gt=0)
    )


def get_books_in_stock():
    return Book.objects.select_related("category").filter(stock__gt=0)


def get_books_with_category_annotation():
    return (
        Book.objects.select_related("category")
        .values("category__name")
        .annotate(book_count=Count("id"))
        .order_by("-book_count")
    )


def search_books(query):
    return (
        Book.objects.select_related("category")
        .filter(Q(title__icontains=query) | Q(author__icontains=query))
    )
