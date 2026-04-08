from django.contrib import admin

from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    raw_id_fields = ("book",)
    extra = 0
    readonly_fields = ("price", "quantity", "get_cost")

    def get_cost(self, obj):
        return obj.get_cost()
    get_cost.short_description = "Вартість"


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "first_name", "last_name", "email", "total_price", "paid", "created_at")
    list_filter = ("paid", "created_at")
    search_fields = ("first_name", "last_name", "email")
    readonly_fields = ("stripe_checkout_session_id", "total_price")
    inlines = [OrderItemInline]
    list_per_page = 25
