from django.urls import path

from . import views

app_name = "books"

urlpatterns = [
    path("", views.BookListView.as_view(), name="book_list"),
    path("category/<slug:category_slug>/", views.BookListView.as_view(), name="book_list_by_category"),
    path("book/<int:pk>-<str:slug>/", views.BookDetailView.as_view(), name="book_detail"),
    path("book/create/", views.BookCreateView.as_view(), name="book_create"),
    path("book/<int:pk>/edit/", views.BookUpdateView.as_view(), name="book_update"),
    path("book/<int:pk>/delete/", views.BookDeleteView.as_view(), name="book_delete"),
]
