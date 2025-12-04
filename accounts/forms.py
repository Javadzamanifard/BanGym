from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.forms import ValidationError

from .models import CustomUser

from allauth.account.forms import SignupForm

from .validations import validate_phone_number, normalize_phone_number

class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'phone', 'gender', 'birth_date', 'is_phone_verified']


class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = CustomUser
        fields = fields = ['username', 'email', 'phone', 'gender', 'birth_date', 'is_phone_verified']


class CustomSignupForm(SignupForm):   
    phone = forms.CharField(
        max_length=15,
        label='Phone Number',
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': '09123456789',
            'class': 'form-control' 
        })
    )
    
    def clean_phone(self):
        phone_number = self.cleaned_data.get('phone')
        if phone_number:
            normalize = normalize_phone_number(phone_number)
            #1
            try:
                validate_phone_number(normalize)
            except ValidationError as e:
                raise forms.ValidationError(e.message)
            #2
            if CustomUser.objects.filter(phone=normalize).exists():
                raise ValidationError('This number is already exists')
            
            return normalize
        else:
            raise forms.ValidationError('Phone number is required.')
    
    def save(self, request):
        user = super().save(request)
        user.phone = self.cleaned_data.get('phone')
        user.save()
        return user