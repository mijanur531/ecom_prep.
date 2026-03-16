from django.contrib import admin
from .models import Review, ReviewImage, ReviewHelpful


class ReviewImageInline(admin.TabularInline):
    model = ReviewImage
    extra = 0


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = [
        'product', 'user', 'rating', 'title',
        'is_approved', 'is_verified_purchase',
        'helpful_count', 'created_at'
    ]
    list_filter = ['rating', 'is_approved', 'is_verified_purchase']
    search_fields = ['product__name', 'user__username', 'title', 'body']
    list_editable = ['is_approved']
    readonly_fields = ['helpful_count', 'created_at', 'updated_at']
    inlines = [ReviewImageInline]
    ordering = ['-created_at']

    actions = ['approve_reviews', 'unapprove_reviews']

    @admin.action(description='Approve selected reviews')
    def approve_reviews(self, request, queryset):
        updated = queryset.update(is_approved=True)
        self.message_user(request, f'{updated} review(s) approved.')

    @admin.action(description='Unapprove selected reviews')
    def unapprove_reviews(self, request, queryset):
        updated = queryset.update(is_approved=False)
        self.message_user(request, f'{updated} review(s) unapproved.')
