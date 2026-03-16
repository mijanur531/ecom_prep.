from django.contrib import admin
from .models import Wishlist, WishlistItem


class WishlistItemInline(admin.TabularInline):
    model = WishlistItem
    extra = 0
    readonly_fields = ['added_at']


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ['user', 'item_count', 'created_at']
    search_fields = ['user__username']
    readonly_fields = ['created_at']
    inlines = [WishlistItemInline]

    def item_count(self, obj):
        return obj.item_count
