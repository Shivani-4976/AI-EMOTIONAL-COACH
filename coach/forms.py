from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from phonenumber_field.formfields import PhoneNumberField
from .models import UserProfile

class EnhancedUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    phone_number = PhoneNumberField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    verification_method = forms.ChoiceField(
        choices=[('email', 'Email'), ('phone', 'Phone')],
        widget=forms.RadioSelect,
        initial='email',
        required=True
    )

    class Meta:
        model = User
        fields = ("first_name", "last_name", "username", "email", "phone_number", "password1", "password2")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Add CSS classes
        for field_name, field in self.fields.items():
            if field_name not in ['verification_method']:
                field.widget.attrs['class'] = 'form-control'
            
            # Add placeholders
            placeholders = {
                'first_name': 'Enter your first name',
                'last_name': 'Enter your last name',
                'username': 'Choose a username',
                'email': 'Enter your email address',
                'phone_number': '+1234567890',
                'password1': 'Create a password',
                'password2': 'Confirm your password',
            }
            
            if field_name in placeholders:
                field.widget.attrs['placeholder'] = placeholders[field_name]

        # Add additional attributes
        self.fields['username'].widget.attrs.update({'autocomplete': 'username'})
        self.fields['email'].widget.attrs.update({'autocomplete': 'email'})
        self.fields['password1'].widget.attrs.update({'autocomplete': 'new-password'})
        self.fields['password2'].widget.attrs.update({'autocomplete': 'new-password'})

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("A user with this email already exists.")
        return email

    def clean_phone_number(self):
        phone_number = self.cleaned_data.get('phone_number')
        if UserProfile.objects.filter(phone_number=phone_number).exists():
            raise forms.ValidationError("A user with this phone number already exists.")
        return phone_number

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        
        if commit:
            user.is_active = False  # User will be activated after OTP verification
            user.save()
            
            # Create user profile
            UserProfile.objects.create(
                user=user,
                phone_number=self.cleaned_data["phone_number"]
            )
            
        return user

class CustomAuthenticationForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Username or Email',
            'autocomplete': 'username'
        })
        self.fields['password'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Password',
            'autocomplete': 'current-password'
        })

class OTPLoginForm(forms.Form):
    contact_info = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Email or Phone Number',
            'autocomplete': 'username'
        })
    )
    
    def clean_contact_info(self):
        contact_info = self.cleaned_data.get('contact_info')
        
        # Try to find user by email or phone
        user = None
        if '@' in contact_info:
            # Email format
            try:
                user = User.objects.get(email=contact_info)
            except User.DoesNotExist:
                raise forms.ValidationError("No account found with this email address.")
        else:
            # Assume phone number
            try:
                profile = UserProfile.objects.get(phone_number=contact_info)
                user = profile.user
            except UserProfile.DoesNotExist:
                raise forms.ValidationError("No account found with this phone number.")
        
        if not user.is_active:
            raise forms.ValidationError("This account is inactive.")
            
        return contact_info

class OTPVerificationForm(forms.Form):
    otp_code = forms.CharField(
        max_length=6,
        min_length=6,
        widget=forms.TextInput(attrs={
            'class': 'form-control otp-input',
            'placeholder': '000000',
            'autocomplete': 'off',
            'inputmode': 'numeric',
            'pattern': '[0-9]*',
            'maxlength': '6'
        }),
        help_text="Enter the 6-digit code sent to you"
    )

    def clean_otp_code(self):
        otp_code = self.cleaned_data.get('otp_code')
        if not otp_code.isdigit():
            raise forms.ValidationError("OTP must contain only numbers.")
        if len(otp_code) != 6:
            raise forms.ValidationError("OTP must be exactly 6 digits.")
        return otp_code

class ContactInfoForm(forms.Form):
    CONTACT_CHOICES = [
        ('email', 'Email'),
        ('phone', 'Phone'),
    ]
    
    contact_type = forms.ChoiceField(
        choices=CONTACT_CHOICES,
        widget=forms.RadioSelect,
        initial='email'
    )
    email = forms.EmailField(
        required=False,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email address'
        })
    )
    phone_number = PhoneNumberField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '+1234567890'
        })
    )

    def clean(self):
        cleaned_data = super().clean()
        contact_type = cleaned_data.get('contact_type')
        email = cleaned_data.get('email')
        phone_number = cleaned_data.get('phone_number')

        if contact_type == 'email' and not email:
            raise forms.ValidationError("Email is required when email is selected.")
        elif contact_type == 'phone' and not phone_number:
            raise forms.ValidationError("Phone number is required when phone is selected.")

        return cleaned_data
