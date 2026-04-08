from django.contrib import admin

from .models import Book, Category


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "price", "stock", "category", "created_at")
    list_filter = ("category", "created_at")
    search_fields = ("title", "author", "description")
    prepopulated_fields = {"slug": ("title",)}
    raw_id_fields = ("category",)
    list_editable = ("price", "stock")
    ordering = ("-created_at",)
