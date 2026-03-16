from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.utils import timezone
from cart.views import get_or_create_cart
from cart.models import CartItem
from accounts.models import Address
from .models import Order, OrderItem, OrderStatusHistory, Coupon
import decimal


def calculate_shipping(subtotal):
    """Simple flat-rate shipping logic."""
    if subtotal >= 500:
        return decimal.Decimal('0.00')  # Free shipping above ₹500
    return decimal.Decimal('49.00')


def calculate_tax(subtotal, rate=0.18):
    """Calculate GST."""
    return round(subtotal * decimal.Decimal(str(rate)), 2)


@login_required
def checkout_view(request):
    cart = get_or_create_cart(request)
    items = cart.items.select_related('product', 'variant').all()

    if not items.exists():
        messages.warning(request, 'Your cart is empty.')
        return redirect('cart:cart_detail')

    addresses = Address.objects.filter(user=request.user)
    default_address = addresses.filter(is_default=True).first() or addresses.first()

    subtotal = cart.subtotal
    shipping = calculate_shipping(subtotal)
    tax = calculate_tax(subtotal)
    total = subtotal + shipping + tax

    # Check for coupon in session
    coupon_code = request.session.get('coupon_code')
    discount = decimal.Decimal('0.00')
    coupon = None
    if coupon_code:
        try:
            coupon = Coupon.objects.get(code=coupon_code)
            if coupon.is_valid() and subtotal >= coupon.minimum_order_amount:
                discount = coupon.calculate_discount(subtotal)
                total -= discount
        except Coupon.DoesNotExist:
            del request.session['coupon_code']

    context = {
        'cart': cart,
        'items': items,
        'addresses': addresses,
        'default_address': default_address,
        'subtotal': subtotal,
        'shipping': shipping,
        'tax': tax,
        'discount': discount,
        'total': max(total, decimal.Decimal('0.00')),
        'coupon': coupon,
    }
    return render(request, 'orders/checkout.html', context)


@login_required
@require_POST
def apply_coupon(request):
    code = request.POST.get('coupon_code', '').strip().upper()
    cart = get_or_create_cart(request)

    try:
        coupon = Coupon.objects.get(code=code, is_active=True)
        if not coupon.is_valid():
            return JsonResponse({'success': False, 'message': 'Coupon is expired or inactive.'})
        if cart.subtotal < coupon.minimum_order_amount:
            return JsonResponse({
                'success': False,
                'message': f'Minimum order amount of ₹{coupon.minimum_order_amount} required.'
            })
        request.session['coupon_code'] = code
        discount = coupon.calculate_discount(cart.subtotal)
        return JsonResponse({
            'success': True,
            'message': f'Coupon applied! You save ₹{discount:.2f}.',
            'discount': float(discount),
        })
    except Coupon.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Invalid coupon code.'})


@login_required
def remove_coupon(request):
    if 'coupon_code' in request.session:
        del request.session['coupon_code']
    messages.info(request, 'Coupon removed.')
    return redirect('orders:checkout')


@login_required
@require_POST
def place_order(request):
    cart = get_or_create_cart(request)
    items = cart.items.select_related('product', 'variant').all()

    if not items.exists():
        messages.error(request, 'Your cart is empty.')
        return redirect('cart:cart_detail')

    address_id = request.POST.get('address_id')
    address = get_object_or_404(Address, pk=address_id, user=request.user)

    subtotal = cart.subtotal
    shipping = calculate_shipping(subtotal)
    tax = calculate_tax(subtotal)
    discount = decimal.Decimal('0.00')

    coupon_code = request.session.get('coupon_code')
    coupon = None
    if coupon_code:
        try:
            coupon = Coupon.objects.get(code=coupon_code)
            if coupon.is_valid():
                discount = coupon.calculate_discount(subtotal)
                coupon.used_count += 1
                coupon.save()
        except Coupon.DoesNotExist:
            pass

    total = max(subtotal + shipping + tax - discount, decimal.Decimal('0.00'))

    # Create the order
    order = Order.objects.create(
        user=request.user,
        full_name=address.full_name,
        phone=address.phone,
        street_address=address.street_address,
        apartment=address.apartment,
        city=address.city,
        state=address.state,
        postal_code=address.postal_code,
        country=address.country,
        subtotal=subtotal,
        shipping_cost=shipping,
        tax=tax,
        discount=discount,
        total=total,
        coupon_code=coupon_code or '',
        notes=request.POST.get('notes', ''),
    )

    # Create order items and reduce stock
    for cart_item in items:
        OrderItem.objects.create(
            order=order,
            product=cart_item.product,
            variant=cart_item.variant,
            product_name=cart_item.product.name,
            variant_detail=str(cart_item.variant) if cart_item.variant else '',
            sku=cart_item.product.sku,
            unit_price=cart_item.unit_price,
            quantity=cart_item.quantity,
        )
        # Reduce stock
        if cart_item.variant:
            cart_item.variant.stock = max(0, cart_item.variant.stock - cart_item.quantity)
            cart_item.variant.save()
        else:
            cart_item.product.stock = max(0, cart_item.product.stock - cart_item.quantity)
            cart_item.product.save()

    # Record initial status
    OrderStatusHistory.objects.create(order=order, status='pending', created_by=request.user)

    # Clear cart and coupon
    cart.clear()
    if 'coupon_code' in request.session:
        del request.session['coupon_code']

    messages.success(request, f'Order {order.order_number} placed successfully!')
    return redirect('orders:order_detail', order_number=order.order_number)


@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user).prefetch_related('items')
    return render(request, 'orders/order_list.html', {'orders': orders})


@login_required
def order_detail(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    history = order.history.all()
    return render(request, 'orders/order_detail.html', {
        'order': order,
        'history': history,
    })


@login_required
@require_POST
def cancel_order(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    if not order.can_cancel():
        messages.error(request, 'This order cannot be cancelled.')
        return redirect('orders:order_detail', order_number=order_number)

    order.status = 'cancelled'
    order.save()

    # Restore stock
    for item in order.items.all():
        if item.product:
            if item.variant:
                item.variant.stock += item.quantity
                item.variant.save()
            else:
                item.product.stock += item.quantity
                item.product.save()

    OrderStatusHistory.objects.create(
        order=order, status='cancelled',
        note='Cancelled by customer.',
        created_by=request.user
    )
    messages.success(request, f'Order {order.order_number} has been cancelled.')
    return redirect('orders:order_detail', order_number=order_number)
