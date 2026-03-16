from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from products.models import Product
from orders.models import Order
from .models import Review, ReviewHelpful


@login_required
@require_POST
def add_review(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)

    # Check if user already reviewed
    if Review.objects.filter(product=product, user=request.user).exists():
        messages.warning(request, 'You have already reviewed this product.')
        return redirect('products:product_detail', slug=product.slug)

    rating = request.POST.get('rating')
    title = request.POST.get('title', '').strip()
    body = request.POST.get('body', '').strip()

    if not rating or not title or not body:
        messages.error(request, 'Please fill in all review fields.')
        return redirect('products:product_detail', slug=product.slug)

    try:
        rating = int(rating)
        if not 1 <= rating <= 5:
            raise ValueError
    except (ValueError, TypeError):
        messages.error(request, 'Invalid rating value.')
        return redirect('products:product_detail', slug=product.slug)

    # Check if verified purchase
    is_verified = Order.objects.filter(
        user=request.user,
        items__product=product,
        payment_status='paid',
    ).exists()

    review = Review.objects.create(
        product=product,
        user=request.user,
        rating=rating,
        title=title,
        body=body,
        is_verified_purchase=is_verified,
    )

    # Handle uploaded images
    images = request.FILES.getlist('images')
    from .models import ReviewImage
    for img in images[:5]:  # Max 5 images
        ReviewImage.objects.create(review=review, image=img)

    messages.success(request, 'Your review has been submitted!')
    return redirect('products:product_detail', slug=product.slug)


@login_required
@require_POST
def edit_review(request, review_id):
    review = get_object_or_404(Review, pk=review_id, user=request.user)

    rating = request.POST.get('rating')
    title = request.POST.get('title', '').strip()
    body = request.POST.get('body', '').strip()

    if rating:
        review.rating = int(rating)
    if title:
        review.title = title
    if body:
        review.body = body

    review.save()
    messages.success(request, 'Review updated successfully!')
    return redirect('products:product_detail', slug=review.product.slug)


@login_required
@require_POST
def delete_review(request, review_id):
    review = get_object_or_404(Review, pk=review_id, user=request.user)
    product_slug = review.product.slug
    review.delete()
    messages.success(request, 'Review deleted.')
    return redirect('products:product_detail', slug=product_slug)


@login_required
@require_POST
def mark_helpful(request, review_id):
    review = get_object_or_404(Review, pk=review_id)

    if review.user == request.user:
        return JsonResponse({'error': 'You cannot mark your own review.'}, status=400)

    vote, created = ReviewHelpful.objects.get_or_create(
        review=review, user=request.user
    )

    if not created:
        vote.delete()
        review.helpful_count = max(0, review.helpful_count - 1)
        action = 'removed'
    else:
        review.helpful_count += 1
        action = 'added'

    review.save()
    return JsonResponse({
        'success': True,
        'action': action,
        'helpful_count': review.helpful_count,
    })
