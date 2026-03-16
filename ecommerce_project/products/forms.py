from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Field, Row, Column, Div, HTML, Submit
from crispy_forms.bootstrap import InlineCheckboxes, PrependedText, AppendedText


class ProductSearchForm(forms.Form):
    q = forms.CharField(
        required=False,
        label='',
        widget=forms.TextInput(attrs={'placeholder': 'Search products, brands, categories…'}),
    )
    category = forms.CharField(required=False, widget=forms.HiddenInput())
    brand    = forms.CharField(required=False, widget=forms.HiddenInput())
    min_price = forms.DecimalField(
        required=False, min_value=0, label='Min ₹',
        widget=forms.NumberInput(attrs={'placeholder': '0'}),
    )
    max_price = forms.DecimalField(
        required=False, min_value=0, label='Max ₹',
        widget=forms.NumberInput(attrs={'placeholder': '99999'}),
    )
    in_stock = forms.BooleanField(required=False, label='In Stock only')
    sort = forms.ChoiceField(
        required=False,
        label='Sort by',
        choices=[
            ('newest',     'Newest First'),
            ('price_asc',  'Price: Low → High'),
            ('price_desc', 'Price: High → Low'),
            ('name_asc',   'Name: A → Z'),
        ],
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.helper = FormHelper()
        self.helper.form_method = 'get'
        self.helper.form_id     = 'filterForm'
        self.helper.form_class  = 'filter-form'
        self.helper.form_show_labels = True

        self.helper.layout = Layout(
            # Price range side-by-side
            HTML('<h6 class="fw-semibold small text-uppercase text-muted mb-2">Price Range</h6>'),
            Row(
                Column(
                    PrependedText('min_price', '₹', css_class='form-control form-control-sm'),
                    css_class='col-6 mb-3',
                ),
                Column(
                    PrependedText('max_price', '₹', css_class='form-control form-control-sm'),
                    css_class='col-6 mb-3',
                ),
            ),
            # In stock checkbox
            HTML('<h6 class="fw-semibold small text-uppercase text-muted mb-2">Availability</h6>'),
            Field('in_stock', css_class='form-check-input mb-3'),
            # Sort
            HTML('<h6 class="fw-semibold small text-uppercase text-muted mb-2">Sort By</h6>'),
            Field('sort', css_class='form-select form-select-sm mb-3'),
            # Hidden fields
            Field('category'),
            Field('brand'),
            # Action buttons
            Div(
                Submit('', 'Apply Filters', css_class='btn btn-primary btn-sm w-100 mb-2'),
                HTML('<a href="{% url \'products:product_list\' %}" class="btn btn-outline-secondary btn-sm w-100">Clear All</a>'),
            ),
        )


class ProductSearchBarForm(forms.Form):
    """Compact search bar used in the navbar."""
    q = forms.CharField(
        required=False,
        label='',
        widget=forms.TextInput(attrs={
            'placeholder': 'Search products, brands, categories…',
            'class': 'form-control',
        }),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'get'
        self.helper.form_action = '/products/search/'
        self.helper.form_class  = 'd-flex'
        self.helper.form_show_labels = False

        self.helper.layout = Layout(
            AppendedText(
                'q',
                '<button class="btn btn-primary" type="submit"><i class="bi bi-search"></i></button>',
            ),
        )
