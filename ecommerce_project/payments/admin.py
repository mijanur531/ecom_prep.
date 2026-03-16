from django.contrib import admin
from .models import Payment, Refund


class RefundInline(admin.TabularInline):
    model = Refund
    extra = 0
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = [
        'order', 'payment_method', 'status',
        'amount', 'currency', 'created_at'
    ]
    list_filter = ['payment_method', 'status', 'currency']
    search_fields = [
        'order__order_number', 'stripe_payment_intent_id',
        'stripe_charge_id', 'transaction_id'
    ]
    readonly_fields = [
        'order', 'stripe_payment_intent_id', 'stripe_charge_id',
        'transaction_id', 'gateway_response', 'created_at', 'updated_at'
    ]
    inlines = [RefundInline]
    ordering = ['-created_at']


@admin.register(Refund)
class RefundAdmin(admin.ModelAdmin):
    list_display = ['payment', 'amount', 'status', 'created_at']
    list_filter = ['status']
    search_fields = ['payment__order__order_number', 'stripe_refund_id']
    list_editable = ['status']
    readonly_fields = ['created_at', 'updated_at']
