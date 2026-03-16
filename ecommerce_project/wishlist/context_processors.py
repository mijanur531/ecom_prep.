from .models import Wishlist


def wishlist_count(request):
    """Make wishlist count available in all templates."""
    count = 0
    if request.user.is_authenticated:
        try:
            wishlist = Wishlist.objects.filter(user=request.user).first()
            if wishlist:
                count = wishlist.item_count
        except Exception:
            pass
    return {'wishlist_count': count}
