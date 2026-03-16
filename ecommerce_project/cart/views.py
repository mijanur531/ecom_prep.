from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from products.models import Product, ProductVariant
from .models import Cart, CartItem


def get_or_create_cart(request):
    """Helper: return cart for authenticated user or session."""
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
    else:
        if not request.session.session_key:
            request.session.create()
        session_key = request.session.session_key
        cart, _ = Cart.objects.get_or_create(
            user=None, session_key=session_key
        )
    return cart


def cart_detail(request):
    cart = get_or_create_cart(request)
    items = cart.items.select_related('product', 'variant').all()
    return render(request, 'cart/cart_detail.html', {
        'cart': cart,
        'items': items,
    })


@require_POST
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    cart = get_or_create_cart(request)

    variant_id = request.POST.get('variant_id')
    quantity = int(request.POST.get('quantity', 1))
    variant = None

    if variant_id:
        variant = get_object_or_404(ProductVariant, pk=variant_id, product=product)

    # Check stock
    available_stock = variant.stock if variant else product.stock
    if quantity > available_stock:
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'message': 'Not enough stock.'})
        messages.error(request, f'Only {available_stock} units available.')
        return redirect('products:product_detail', slug=product.slug)

    cart_item, created = CartItem.objects.get_or_create(
        cart=cart, product=product, variant=variant,
        defaults={'quantity': 0}
    )

    new_qty = cart_item.quantity + quantity
    if new_qty > available_stock:
        new_qty = available_stock
        messages.warning(request, 'Maximum available quantity reached.')

    cart_item.quantity = new_qty
    cart_item.save()

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'message': f'"{product.name}" added to cart!',
            'cart_count': cart.total_items,
        })

    messages.success(request, f'"{product.name}" added to cart!')
    return redirect('cart:cart_detail')


@require_POST
def update_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, pk=item_id)
    cart = get_or_create_cart(request)

    # Security: ensure item belongs to this cart
    if cart_item.cart != cart:
        messages.error(request, 'Invalid request.')
        return redirect('cart:cart_detail')

    quantity = int(request.POST.get('quantity', 1))
    available_stock = (
        cart_item.variant.stock if cart_item.variant else cart_item.product.stock
    )

    if quantity < 1:
        cart_item.delete()
        messages.info(request, 'Item removed from cart.')
    elif quantity > available_stock:
        cart_item.quantity = available_stock
        cart_item.save()
        messages.warning(request, f'Quantity adjusted to available stock ({available_stock}).')
    else:
        cart_item.quantity = quantity
        cart_item.save()
        messages.success(request, 'Cart updated.')

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'line_total': float(cart_item.line_total),
            'cart_subtotal': float(cart.subtotal),
            'cart_count': cart.total_items,
        })

    return redirect('cart:cart_detail')


@require_POST
def remove_from_cart(request, item_id):
    cart = get_or_create_cart(request)
    cart_item = get_object_or_404(CartItem, pk=item_id, cart=cart)
    product_name = cart_item.product.name
    cart_item.delete()

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'message': f'"{product_name}" removed.',
            'cart_count': cart.total_items,
            'cart_subtotal': float(cart.subtotal),
        })

    messages.success(request, f'"{product_name}" removed from cart.')
    return redirect('cart:cart_detail')


def clear_cart(request):
    cart = get_or_create_cart(request)
    cart.clear()
    messages.info(request, 'Your cart has been cleared.')
    return redirect('cart:cart_detail')


def cart_count_api(request):
    cart = get_or_create_cart(request)
    return JsonResponse({'count': cart.total_items})
