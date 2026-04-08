from django.db import models
from django.urls import reverse


class Category(models.Model):
    name = models.CharField("Назва", max_length=200, unique=True)
    slug = models.SlugField("Slug", max_length=200, unique=True)

    class Meta:
        verbose_name = "Категорія"
        verbose_name_plural = "Категорії"
        ordering = ["name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("books:book_list_by_category", args=[self.slug])


class Book(models.Model):
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name="books",
        verbose_name="Категорія",
    )
    title = models.CharField("Назва", max_length=250)
    slug = models.SlugField("Slug", max_length=250, unique=True)
    author = models.CharField("Автор", max_length=250)
    price = models.DecimalField("Ціна", max_digits=10, decimal_places=2)
    description = models.TextField("Опис", blank=True)
    stock = models.PositiveIntegerField("На складі", default=0)
    image = models.ImageField("Обкладинка", upload_to="books/", blank=True)
    created_at = models.DateTimeField("Створено", auto_now_add=True)
    updated_at = models.DateTimeField("Оновлено", auto_now=True)

    class Meta:
        verbose_name = "Книга"
        verbose_name_plural = "Книги"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["slug"]),
            models.Index(fields=["-created_at"]),
        ]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("books:book_detail", args=[self.id, self.slug])
