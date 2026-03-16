import stripe
import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.conf import settings
from orders.models import Order, OrderStatusHistory
from .models import Payment, Refund

stripe.api_key = settings.STRIPE_SECRET_KEY


@login_required
def payment_page(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)

    if order.payment_status == 'paid':
        messages.info(request, 'This order is already paid.')
        return redirect('orders:order_detail', order_number=order_number)

    context = {
        'order': order,
        'stripe_public_key': settings.STRIPE_PUBLIC_KEY,
        'amount_paise': int(order.total * 100),  # Stripe uses smallest unit
    }
    return render(request, 'payments/payment_page.html', context)


@login_required
@require_POST
def create_payment_intent(request):
    data = json.loads(request.body)
    order_number = data.get('order_number')
    payment_method = data.get('payment_method', 'stripe')

    order = get_object_or_404(Order, order_number=order_number, user=request.user)

    if payment_method == 'cod':
        payment = Payment.objects.create(
            order=order,
            payment_method='cod',
            status='pending',
            amount=order.total,
        )
        order.status = 'confirmed'
        order.save()
        OrderStatusHistory.objects.create(
            order=order, status='confirmed',
            note='Payment method: Cash on Delivery',
            created_by=request.user,
        )
        return JsonResponse({'success': True, 'redirect': f'/orders/{order_number}/'})

    # Stripe flow
    try:
        intent = stripe.PaymentIntent.create(
            amount=int(order.total * 100),
            currency='inr',
            metadata={'order_number': order.order_number, 'user_id': request.user.id},
        )
        Payment.objects.update_or_create(
            order=order,
            defaults={
                'payment_method': 'stripe',
                'amount': order.total,
                'stripe_payment_intent_id': intent['id'],
                'status': 'pending',
            }
        )
        return JsonResponse({'client_secret': intent['client_secret']})
    except stripe.error.StripeError as e:
        return JsonResponse({'error': str(e)}, status=400)


@login_required
@require_POST
def payment_success(request):
    data = json.loads(request.body)
    order_number = data.get('order_number')
    payment_intent_id = data.get('payment_intent_id')

    order = get_object_or_404(Order, order_number=order_number, user=request.user)

    try:
        payment = Payment.objects.get(order=order)
        payment.stripe_payment_intent_id = payment_intent_id
        payment.mark_completed()

        OrderStatusHistory.objects.create(
            order=order, status='confirmed',
            note=f'Stripe payment confirmed. Intent: {payment_intent_id}',
            created_by=request.user,
        )
        return JsonResponse({
            'success': True,
            'redirect': f'/orders/{order_number}/',
        })
    except Payment.DoesNotExist:
        return JsonResponse({'error': 'Payment not found.'}, status=404)


@csrf_exempt
def stripe_webhook(request):
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE', '')

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
        )
    except (ValueError, stripe.error.SignatureVerificationError):
        return HttpResponse(status=400)

    if event['type'] == 'payment_intent.succeeded':
        intent = event['data']['object']
        order_number = intent['metadata'].get('order_number')
        try:
            order = Order.objects.get(order_number=order_number)
            payment, _ = Payment.objects.get_or_create(
                order=order,
                defaults={'payment_method': 'stripe', 'amount': order.total}
            )
            payment.stripe_payment_intent_id = intent['id']
            payment.mark_completed()
        except Order.DoesNotExist:
            pass

    elif event['type'] == 'payment_intent.payment_failed':
        intent = event['data']['object']
        order_number = intent['metadata'].get('order_number')
        try:
            order = Order.objects.get(order_number=order_number)
            payment = Payment.objects.get(order=order)
            payment.mark_failed()
        except (Order.DoesNotExist, Payment.DoesNotExist):
            pass

    return HttpResponse(status=200)


@login_required
@require_POST
def request_refund(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)

    if not hasattr(order, 'payment') or order.payment.status != 'completed':
        messages.error(request, 'No completed payment found for this order.')
        return redirect('orders:order_detail', order_number=order_number)

    reason = request.POST.get('reason', '')
    Refund.objects.create(
        payment=order.payment,
        amount=order.total,
        reason=reason,
        status='requested',
    )
    messages.success(request, 'Refund request submitted. We\'ll process it within 5–7 business days.')
    return redirect('orders:order_detail', order_number=order_number)
