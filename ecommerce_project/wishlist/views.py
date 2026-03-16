from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from products.models import Product
from .models import Wishlist, WishlistItem


def get_or_create_wishlist(user):
    wishlist, _ = Wishlist.objects.get_or_create(user=user)
    return wishlist


@login_required
def wishlist_detail(request):
    wishlist = get_or_create_wishlist(request.user)
    items = wishlist.items.select_related('product').all()
    return render(request, 'wishlist/wishlist_detail.html', {
        'wishlist': wishlist,
        'items': items,
    })


@login_required
@require_POST
def toggle_wishlist(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    wishlist = get_or_create_wishlist(request.user)

    item, created = WishlistItem.objects.get_or_create(
        wishlist=wishlist, product=product
    )

    if not created:
        item.delete()
        action = 'removed'
        message = f'"{product.name}" removed from wishlist.'
    else:
        action = 'added'
        message = f'"{product.name}" added to wishlist!'

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'action': action,
            'message': message,
            'wishlist_count': wishlist.item_count,
        })

    messages.success(request, message)
    return redirect(request.META.get('HTTP_REFERER', 'wishlist:wishlist_detail'))


@login_required
def remove_from_wishlist(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    wishlist = get_or_create_wishlist(request.user)
    WishlistItem.objects.filter(wishlist=wishlist, product=product).delete()
    messages.success(request, f'"{product.name}" removed from wishlist.')
    return redirect('wishlist:wishlist_detail')


@login_required
@require_POST
def move_to_cart(request, product_id):
    """Move a wishlist item directly to cart."""
    from cart.views import get_or_create_cart
    from cart.models import CartItem

    product = get_object_or_404(Product, pk=product_id, is_active=True)
    wishlist = get_or_create_wishlist(request.user)
    cart = get_or_create_cart(request)

    # Add to cart
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart, product=product, variant=None,
        defaults={'quantity': 1}
    )
    if not created:
        cart_item.quantity += 1
        cart_item.save()

    # Remove from wishlist
    WishlistItem.objects.filter(wishlist=wishlist, product=product).delete()

    messages.success(request, f'"{product.name}" moved to cart!')
    return redirect('wishlist:wishlist_detail')
