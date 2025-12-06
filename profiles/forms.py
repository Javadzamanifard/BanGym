from django import forms

from accounts.models import CustomUser
from .models import Profile

from django_jalali.forms import jDateInput, jDateField


class UserUpdateForm(forms.ModelForm):
    birth_date = jDateField(
        label='تاریخ تولد',
        input_formats=['%Y/%m/%d', '%Y-%m-%d'],
        widget=jDateInput(
            attrs={'placeholder': 'مثال: 1400/01/01'}
        )
    )
    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'email', 'phone', 'gender', 'birth_date']
        help_texts = {
            'email': 'ایمیل باید منحصر به فرد باشد.',
        }

class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['bio', 'avatar', ]
        widgets = {
                'bio': forms.Textarea(attrs={'rows': 3, 'placeholder': 'درباره خودتان بنویسید...'}),
                }
