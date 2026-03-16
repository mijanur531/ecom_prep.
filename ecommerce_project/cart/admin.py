from django.contrib import admin
from .models import Cart, CartItem


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    readonly_fields = ['unit_price', 'line_total', 'added_at']

    def unit_price(self, obj):
        return f'₹{obj.unit_price}'

    def line_total(self, obj):
        return f'₹{obj.line_total}'


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'user', 'total_items', 'subtotal', 'updated_at']
    search_fields = ['user__username', 'session_key']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [CartItemInline]

    def total_items(self, obj):
        return obj.total_items

    def subtotal(self, obj):
        return f'₹{obj.subtotal}'
