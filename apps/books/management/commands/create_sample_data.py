from django.core.management.base import BaseCommand
from apps.books.models import Book, Category


class Command(BaseCommand):
    help = "Create sample books and categories"

    def handle(self, *args, **options):
        categories_data = [
            ("Художня література", "fiction"),
            ("Програмування", "programming"),
            ("Наука", "science"),
            ("Історія", "history"),
        ]
        categories = {}
        for name, slug in categories_data:
            # Дімас, зверни увагу — get_or_create замість create
            # команди можна запускати скільки завгодно разів і нічого не продублюється
            cat, _ = Category.objects.get_or_create(slug=slug, defaults={"name": name})
            categories[slug] = cat

        books_data = [
            ("Кобзар", "kobzar", "Тарас Шевченко", "fiction", 150.00, "Збірка поезій великого українського поета.", 20),
            ("Тигролови", "tygrolovy", "Іван Багряний", "fiction", 180.00, "Роман про боротьбу людини за свободу.", 15),
            ("Clean Code", "clean-code", "Robert C. Martin", "programming", 450.00, "Посібник з написання чистого коду.", 10),
            ("Django for Beginners", "django-for-beginners", "William S. Vincent", "programming", 520.00, "Практичний посібник з Django 5.", 8),
            ("Python Crash Course", "python-crash-course", "Eric Matthes", "programming", 480.00, "Швидкий старт з Python.", 12),
            ("Коротка історія часу", "korotka-istoriya-chasu", "Стівен Гокінг", "science", 320.00, "Від великого вибуху до чорних дір.", 18),
            ("Сапієнси", "sapiensy", "Юваль Ной Харарі", "history", 380.00, "Коротка історія людства.", 14),
            ("1984", "1984", "Джордж Орвелл", "fiction", 200.00, "Антиутопія про тоталітарне суспільство.", 25),
            ("Елегантний всесвіт", "elegantnyi-vsesvit", "Браян Грін", "science", 340.00, "Суперструни, приховані виміри.", 9),
            ("Кобзар. Повне зібрання", "kobzar-povne-zibrannya", "Тарас Шевченко", "fiction", 250.00, "Повне зібрання творів.", 7),
        ]

        for title, slug, author, cat_slug, price, desc, stock in books_data:
            Book.objects.get_or_create(
                slug=slug,
                defaults={
                    "title": title,
                    "author": author,
                    "category": categories[cat_slug],
                    "price": price,
                    "description": desc,
                    "stock": stock,
                },
            )

        self.stdout.write(self.style.SUCCESS("Sample data created successfully"))
