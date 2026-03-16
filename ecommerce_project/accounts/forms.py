from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm

from crispy_forms.helper import FormHelper
from crispy_forms.layout import (
    Layout, Field, Row, Column, Div, HTML,
    Submit, Fieldset
)
from crispy_forms.bootstrap import (
    PrependedText, FormActions, StrictButton
)

from .models import Profile, Address


# ──────────────────────────────────────────────
# Registration
# ──────────────────────────────────────────────
class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'placeholder': 'you@example.com'})
    )
    first_name = forms.CharField(
        max_length=50, required=True,
        widget=forms.TextInput(attrs={'placeholder': 'John'})
    )
    last_name = forms.CharField(
        max_length=50, required=True,
        widget=forms.TextInput(attrs={'placeholder': 'Doe'})
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs['placeholder'] = 'Choose a username'
        self.fields['password1'].widget.attrs['placeholder'] = 'Min. 8 characters'
        self.fields['password2'].widget.attrs['placeholder'] = 'Repeat password'

        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_class = 'needs-validation'
        self.helper.attrs = {'novalidate': ''}

        self.helper.layout = Layout(
            Row(
                Column('first_name', css_class='col-sm-6 mb-3'),
                Column('last_name',  css_class='col-sm-6 mb-3'),
            ),
            Field('username',  css_class='form-control mb-3'),
            Field('email',     css_class='form-control mb-3'),
            HTML("""
                <hr class="my-3">
                <p class="text-muted small mb-3">
                  <i class="bi bi-shield-lock me-1"></i>
                  Password must be at least 8 characters and not entirely numeric.
                </p>
            """),
            Field('password1', css_class='form-control mb-3'),
            Field('password2', css_class='form-control mb-3'),
            FormActions(
                Submit(
                    'submit', 'Create Account',
                    css_class='btn btn-primary w-100 btn-lg mt-2',
                )
            ),
        )

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email


# ──────────────────────────────────────────────
# Login
# ──────────────────────────────────────────────
class UserLoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs['placeholder'] = 'Username'
        self.fields['password'].widget.attrs['placeholder'] = 'Password'

        self.helper = FormHelper()
        self.helper.form_method = 'post'

        self.helper.layout = Layout(
            PrependedText(
                'username',
                '<i class="bi bi-person"></i>',
                css_class='mb-3',
            ),
            PrependedText(
                'password',
                '<i class="bi bi-lock"></i>',
                css_class='mb-3',
            ),
            Div(
                HTML("""
                    <div class="form-check">
                      <input type="checkbox" class="form-check-input" id="rememberMe">
                      <label class="form-check-label small" for="rememberMe">Remember me</label>
                    </div>
                    <a href="#" class="small text-primary text-decoration-none">Forgot password?</a>
                """),
                css_class='d-flex justify-content-between align-items-center mb-4',
            ),
            FormActions(
                Submit('submit', 'Sign In', css_class='btn btn-primary w-100 btn-lg fw-semibold'),
            ),
        )


# ──────────────────────────────────────────────
# User Info Update  (form_tag=False — embedded)
# ──────────────────────────────────────────────
class UserUpdateForm(forms.ModelForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_tag = False
        self.helper.disable_csrf = True

        self.helper.layout = Layout(
            HTML('<h6 class="fw-semibold text-muted text-uppercase mb-3" style="letter-spacing:.5px;">Account Details</h6>'),
            Row(
                Column('first_name', css_class='col-sm-6 mb-3'),
                Column('last_name',  css_class='col-sm-6 mb-3'),
            ),
            Field('email', css_class='form-control mb-3'),
        )


# ──────────────────────────────────────────────
# Profile Update  (form_tag=False — embedded)
# ──────────────────────────────────────────────
class ProfileUpdateForm(forms.ModelForm):
    date_of_birth = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'}),
        label='Date of Birth',
    )

    class Meta:
        model = Profile
        fields = ['avatar', 'phone', 'gender', 'date_of_birth', 'bio']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_tag = False
        self.helper.disable_csrf = True

        self.helper.layout = Layout(
            HTML('<hr class="my-3"><h6 class="fw-semibold text-muted text-uppercase mb-3" style="letter-spacing:.5px;">Profile Details</h6>'),
            Row(
                Column('phone',         css_class='col-sm-6 mb-3'),
                Column('gender',        css_class='col-sm-6 mb-3'),
            ),
            Row(
                Column('date_of_birth', css_class='col-sm-6 mb-3'),
                Column(
                    Field('avatar', css_class='form-control'),
                    css_class='col-sm-6 mb-3',
                ),
            ),
            Field('bio', rows='3', css_class='form-control mb-3'),
        )


# ──────────────────────────────────────────────
# Address
# ──────────────────────────────────────────────
class AddressForm(forms.ModelForm):
    class Meta:
        model = Address
        fields = [
            'address_type', 'full_name', 'phone',
            'street_address', 'apartment',
            'city', 'state', 'postal_code', 'country',
            'is_default',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['apartment'].widget.attrs['placeholder'] = 'Apt, suite, floor (optional)'

        self.helper = FormHelper()
        self.helper.form_method = 'post'

        self.helper.layout = Layout(
            Row(
                Column('address_type', css_class='col-sm-6 mb-3'),
                Column('full_name',    css_class='col-sm-6 mb-3'),
            ),
            Row(
                Column('phone',       css_class='col-sm-6 mb-3'),
                Column('postal_code', css_class='col-sm-6 mb-3'),
            ),
            Field('street_address', css_class='form-control mb-3'),
            Field('apartment',      css_class='form-control mb-3'),
            Row(
                Column('city',    css_class='col-sm-4 mb-3'),
                Column('state',   css_class='col-sm-4 mb-3'),
                Column('country', css_class='col-sm-4 mb-3'),
            ),
            Div(
                Field('is_default'),
                css_class='mb-3',
            ),
            FormActions(
                Submit('submit', 'Save Address', css_class='btn btn-primary px-4'),
                HTML('<a href="{% url \'accounts:address_list\' %}" class="btn btn-outline-secondary ms-2">Cancel</a>'),
            ),
        )


# ──────────────────────────────────────────────
# Password Change
# ──────────────────────────────────────────────
class PasswordChangeForm(forms.Form):
    old_password = forms.CharField(
        label='Current Password',
        widget=forms.PasswordInput(attrs={'placeholder': 'Your current password'}),
    )
    new_password1 = forms.CharField(
        label='New Password',
        min_length=8,
        widget=forms.PasswordInput(attrs={'placeholder': 'Min. 8 characters'}),
    )
    new_password2 = forms.CharField(
        label='Confirm New Password',
        widget=forms.PasswordInput(attrs={'placeholder': 'Repeat new password'}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'

        self.helper.layout = Layout(
            PrependedText('old_password',  '<i class="bi bi-lock"></i>',      css_class='mb-3'),
            HTML('<hr class="my-3">'),
            PrependedText('new_password1', '<i class="bi bi-key"></i>',       css_class='mb-3'),
            PrependedText('new_password2', '<i class="bi bi-key-fill"></i>',  css_class='mb-3'),
            FormActions(
                Submit('submit', 'Update Password', css_class='btn btn-primary px-4'),
                HTML('<a href="{% url \'accounts:profile\' %}" class="btn btn-outline-secondary ms-2">Cancel</a>'),
            ),
        )

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('new_password1')
        p2 = cleaned.get('new_password2')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError('New passwords do not match.')
        return cleaned
