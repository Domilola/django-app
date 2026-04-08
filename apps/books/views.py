from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from .forms import BookForm
from .models import Book, Category


class BookListView(ListView):
    model = Book
    context_object_name = "books"
    paginate_by = 9
    template_name = "books/book_list.html"

    def get_queryset(self):
        # Дімас, зверни увагу — select_related робить JOIN замість N+1 запитів
        # без цього кожен book.category в темплейті = окремий запит до бази
        qs = Book.objects.select_related("category").filter(stock__gt=0)
        category_slug = self.kwargs.get("category_slug")
        if category_slug:
            qs = qs.filter(category__slug=category_slug)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["categories"] = Category.objects.all()
        context["current_category"] = self.kwargs.get("category_slug")
        return context


class BookDetailView(DetailView):
    model = Book
    context_object_name = "book"
    template_name = "books/book_detail.html"

    def get_queryset(self):
        return Book.objects.select_related("category")


# Дімас, зверни увагу — UserPassesTestMixin + test_func це простий спосіб
# обмежити доступ, не пишучи свій permission class з нуля
class BookCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Book
    form_class = BookForm
    template_name = "books/book_form.html"

    def test_func(self):
        return self.request.user.is_staff

    def get_success_url(self):
        return self.object.get_absolute_url()


class BookUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Book
    form_class = BookForm
    template_name = "books/book_form.html"

    def test_func(self):
        return self.request.user.is_staff

    def get_success_url(self):
        return self.object.get_absolute_url()


class BookDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Book
    context_object_name = "book"
    template_name = "books/book_confirm_delete.html"
    success_url = reverse_lazy("books:book_list")

    def test_func(self):
        return self.request.user.is_staff
