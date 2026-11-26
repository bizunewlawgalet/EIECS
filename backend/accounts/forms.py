from django import forms
from django.contrib.auth import authenticate
from .models import User, JobSeekerProfile, AgencyProfile
from catalog.models import Country, JobCategory

class UserLoginForm(forms.Form):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Username or Email',
            'autocomplete': 'username',
            'required': True
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password',
            'autocomplete': 'current-password',
            'required': True
        })
    )


class JobSeekerRegistrationForm(forms.ModelForm):
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. bekele_2026', 'required': True})
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'e.g. bekele@example.com', 'required': True})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Create strong password', 'required': True})
    )
    password_confirm = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirm password', 'required': True})
    )
    phone_number = forms.CharField(
        max_length=25,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+251 91 100 0000', 'required': True})
    )

    # JobSeekerProfile fields
    full_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full Legal Name (as on Passport)', 'required': True})
    )
    age = forms.IntegerField(
        min_value=18, max_value=65, initial=24,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'required': True})
    )
    gender = forms.ChoiceField(
        choices=JobSeekerProfile.GENDER_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select', 'required': True})
    )
    education_level = forms.ChoiceField(
        choices=JobSeekerProfile.EDUCATION_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select', 'required': True})
    )
    passport_status = forms.ChoiceField(
        choices=JobSeekerProfile.PASSPORT_STATUS_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select', 'required': True})
    )
    passport_number = forms.CharField(
        max_length=30, required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'EP1234567 (if issued)'})
    )
    skills = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Certificates, vocational skills, language abilities'})
    )
    preferred_country = forms.ModelChoiceField(
        queryset=Country.objects.filter(is_active=True),
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'phone_number']

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("This username is already taken.")
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password')
        p2 = cleaned_data.get('password_confirm')
        if p1 and p2 and p1 != p2:
            self.add_error('password_confirm', "Passwords do not match.")
        return cleaned_data


class AgencyRegistrationForm(forms.ModelForm):
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'agency_login_username', 'required': True})
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'info@agency.et', 'required': True})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Create password', 'required': True})
    )
    password_confirm = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirm password', 'required': True})
    )

    # AgencyProfile fields
    agency_name = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Official Registered Agency Name', 'required': True})
    )
    license_number = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'MoLS License # (e.g. MOLS/PEA/2026/088)', 'required': True})
    )
    office_address = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Office Address (e.g. Bole Sub-City, Addis Ababa)', 'required': True})
    )
    contact_phone = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+251 11 600 0000', 'required': True})
    )

    class Meta:
        model = User
        fields = ['username', 'email']

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("This username is already taken.")
        return username

    def clean_license_number(self):
        license_num = self.cleaned_data.get('license_number')
        if AgencyProfile.objects.filter(license_number__iexact=license_num).exists():
            raise forms.ValidationError("An agency with this license number is already registered.")
        return license_num

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password')
        p2 = cleaned_data.get('password_confirm')
        if p1 and p2 and p1 != p2:
            self.add_error('password_confirm', "Passwords do not match.")
        return cleaned_data
