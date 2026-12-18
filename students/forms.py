from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import Student


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update(
            {'class': 'form-control', 'autocomplete': 'username'}
        )
        self.fields['password'].widget.attrs.update(
            {'class': 'form-control', 'autocomplete': 'current-password'}
        )


class AdminUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ('username', 'email')


class StudentForm(forms.ModelForm):
    phone_number = forms.CharField(
        max_length=10,
        strip=False,
        widget=forms.TextInput(
            attrs={
                'class': 'form-control',
                'inputmode': 'numeric',
                'autocomplete': 'tel-national',
            }
        ),
        validators=Student._meta.get_field('phone_number').validators,
    )

    class Meta:
        model = Student
        fields = (
            'student_name',
            'roll_number',
            'email',
            'department',
            'year',
            'course',
            'phone_number',
        )
        widgets = {
            'student_name': forms.TextInput(
                attrs={'class': 'form-control', 'autocomplete': 'name'}
            ),
            'roll_number': forms.TextInput(
                attrs={'class': 'form-control', 'autocomplete': 'off'}
            ),
            'email': forms.EmailInput(
                attrs={'class': 'form-control', 'autocomplete': 'email'}
            ),
            'department': forms.TextInput(
                attrs={'class': 'form-control', 'autocomplete': 'organization'}
            ),
            'year': forms.NumberInput(attrs={'class': 'form-control'}),
            'course': forms.TextInput(attrs={'class': 'form-control'}),
            'phone_number': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'inputmode': 'numeric',
                    'autocomplete': 'tel-national',
                    'maxlength': '10',
                }
            ),
        }
        help_texts = {
            'phone_number': (
                'Enter exactly 10 digits starting with 6, 7, 8, or 9.'
            ),
        }
