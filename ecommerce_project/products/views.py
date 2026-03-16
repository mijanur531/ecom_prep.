from django.shortcuts import render, get_object_or_404
from django.views.generic import ListView, DetailView, TemplateView
from django.db.models import Q

from .models import Product, Category, Brand
from .forms import ProductSearchForm
from reviews.models import Review


class HomeView(TemplateView):
    template_name = 'home.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['featured_products'] = Product.objects.filter(
            is_active=True, is_featured=True
        ).select_related('category', 'brand')[:8]
        ctx['new_arrivals'] = Product.objects.filter(
            is_active=True
        ).order_by('-created_at')[:8]
        ctx['categories'] = Category.objects.filter(
            is_active=True, parent=None
        )[:6]
        ctx['on_sale'] = Product.objects.filter(
            is_active=True, sale_price__isnull=False
        ).order_by('-created_at')[:8]
        return ctx


class ProductListView(ListView):
    model = Product
    template_name = 'products/product_list.html'
    context_object_name = 'products'
    paginate_by = 12

    def get_queryset(self):
        qs = Product.objects.filter(
            is_active=True
        ).select_related('category', 'brand')

        # Category filter (from URL kwarg or GET param)
        category_slug = self.kwargs.get('category_slug') or self.request.GET.get('category')
        if category_slug:
            category = get_object_or_404(Category, slug=category_slug, is_active=True)
            qs = qs.filter(Q(category=category) | Q(category__parent=category))

        # Full-text search
        query = self.request.GET.get('q', '').strip()
        if query:
            qs = qs.filter(
                Q(name__icontains=query) |
                Q(description__icontains=query) |
                Q(brand__name__icontains=query)
            )

        # Brand
        brand_slug = self.request.GET.get('brand', '').strip()
        if brand_slug:
            qs = qs.filter(brand__slug=brand_slug)

        # Price range
        min_price = self.request.GET.get('min_price', '').strip()
        max_price = self.request.GET.get('max_price', '').strip()
        if min_price:
            try:
                qs = qs.filter(price__gte=float(min_price))
            except ValueError:
                pass
        if max_price:
            try:
                qs = qs.filter(price__lte=float(max_price))
            except ValueError:
                pass

        # In-stock
        if self.request.GET.get('in_stock'):
            qs = qs.filter(stock__gt=0)

        # Sorting
        sort_map = {
            'price_asc':  'price',
            'price_desc': '-price',
            'name_asc':   'name',
            'newest':     '-created_at',
        }
        sort = self.request.GET.get('sort', 'newest')
        qs = qs.order_by(sort_map.get(sort, '-created_at'))

        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['categories']    = Category.objects.filter(is_active=True, parent=None)
        ctx['brands']        = Brand.objects.filter(is_active=True)
        ctx['current_sort']  = self.request.GET.get('sort', 'newest')
        ctx['search_query']  = self.request.GET.get('q', '')
        ctx['filter_form']   = ProductSearchForm(self.request.GET or None)

        category_slug = self.kwargs.get('category_slug')
        if category_slug:
            ctx['current_category'] = get_object_or_404(
                Category, slug=category_slug
            )
        return ctx


class ProductDetailView(DetailView):
    model = Product
    template_name = 'products/product_detail.html'
    context_object_name = 'product'
    slug_url_kwarg = 'slug'

    def get_queryset(self):
        return Product.objects.filter(
            is_active=True
        ).select_related('category', 'brand')

    def get_context_data(self, **kwargs):
        from reviews.forms import ReviewForm
        ctx = super().get_context_data(**kwargs)
        product = self.object

        ctx['images']   = product.images.all()
        ctx['variants'] = product.variants.select_related('attribute')
        ctx['reviews']  = product.reviews.filter(
            is_approved=True
        ).order_by('-created_at')
        ctx['related_products'] = Product.objects.filter(
            category=product.category, is_active=True
        ).exclude(pk=product.pk)[:4]

        ctx['review_form'] = ReviewForm()

        if self.request.user.is_authenticated:
            ctx['user_review'] = Review.objects.filter(
                product=product, user=self.request.user
            ).first()

        return ctx


class CategoryDetailView(ListView):
    template_name = 'products/category_detail.html'
    context_object_name = 'products'
    paginate_by = 12

    def get_queryset(self):
        self.category = get_object_or_404(
            Category, slug=self.kwargs['slug'], is_active=True
        )
        return Product.objects.filter(
            Q(category=self.category) | Q(category__parent=self.category),
            is_active=True
        ).select_related('category', 'brand')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['category']       = self.category
        ctx['subcategories']  = self.category.subcategories.filter(is_active=True)
        return ctx


class SearchView(ListView):
    template_name = 'products/search_results.html'
    context_object_name = 'products'
    paginate_by = 12

    def get_queryset(self):
        query = self.request.GET.get('q', '').strip()
        if query:
            return Product.objects.filter(
                Q(name__icontains=query) |
                Q(description__icontains=query) |
                Q(brand__name__icontains=query) |
                Q(category__name__icontains=query),
                is_active=True
            ).distinct()
        return Product.objects.none()

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['query']        = self.request.GET.get('q', '')
        ctx['result_count'] = self.get_queryset().count()
        return ctx
