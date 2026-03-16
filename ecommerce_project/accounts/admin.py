from django.contrib import admin
from .models import Profile, Address


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone', 'gender', 'created_at']
    search_fields = ['user__username', 'user__email', 'phone']
    list_filter = ['gender']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ['user', 'full_name', 'city', 'state', 'country', 'is_default']
    search_fields = ['user__username', 'full_name', 'city', 'state']
    list_filter = ['country', 'address_type', 'is_default']
