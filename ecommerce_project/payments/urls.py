from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('<str:order_number>/', views.payment_page, name='payment_page'),
    path('api/create-intent/', views.create_payment_intent, name='create_payment_intent'),
    path('api/success/', views.payment_success, name='payment_success'),
    path('api/webhook/', views.stripe_webhook, name='stripe_webhook'),
    path('<str:order_number>/refund/', views.request_refund, name='request_refund'),
]
