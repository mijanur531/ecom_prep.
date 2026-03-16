from django import forms
from django.core.validators import MinValueValidator, MaxValueValidator
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Field, Row, Column, Div, HTML, Submit
from crispy_forms.bootstrap import FormActions
from .models import Review


class ReviewForm(forms.ModelForm):
    rating = forms.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        widget=forms.HiddenInput(),
        label='Rating',
    )

    class Meta:
        model = Review
        fields = ['rating', 'title', 'body']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Summarise your experience'}),
            'body':  forms.Textarea(attrs={
                'placeholder': 'Tell others what you think about this product…',
                'rows': 4,
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_enctype = 'multipart/form-data'

        self.helper.layout = Layout(
            # Interactive star selector (rendered via JS / CSS)
            HTML("""
                <div class="mb-3">
                  <label class="form-label fw-semibold">Your Rating <span class="text-danger">*</span></label>
                  <div class="star-select d-flex gap-1 mb-1" id="starSelect">
                    {% for val in "54321" %}
                    <span class="star-btn fs-3"
                          data-value="{{ val }}"
                          style="cursor:pointer; color:#d1d5db; transition:color .15s;">&#9733;</span>
                    {% endfor %}
                  </div>
                  <small class="text-muted" id="ratingLabel">Click a star to rate</small>
                </div>
            """),
            Field('rating'),   # hidden input updated by JS
            Field('title',  css_class='form-control mb-3'),
            Field('body',   css_class='form-control mb-3'),
            Div(
                HTML("""
                    <label class="form-label fw-semibold">
                      Add Photos <small class="text-muted">(optional, max 5)</small>
                    </label>
                """),
                Field(
                    HTML('<input type="file" name="images" class="form-control" accept="image/*" multiple>'),
                ),
                css_class='mb-3',
            ),
            FormActions(
                Submit('submit', 'Submit Review', css_class='btn btn-primary px-4'),
            ),
        )
