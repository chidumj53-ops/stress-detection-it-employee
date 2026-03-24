from django import forms
from .models import UserRegistrationModel


class UserRegistrationForm(forms.ModelForm):

    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Enter Password',
            'pattern': '(?=.*\d)(?=.*[a-z])(?=.*[A-Z]).{8,}',
            'title': 'Must contain at least one number, one uppercase and lowercase letter, and at least 8 characters'
        })
    )

    class Meta:
        model = UserRegistrationModel
        fields = [
            'name',
            'loginid',
            'password',
            'mobile',
            'email',
            'locality',
            'address',
            'city',
            'state'
        ]

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter Name',
                'pattern': '[A-Za-z ]+'
            }),

            'loginid': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter Login ID',
                'pattern': '[A-Za-z]+'
            }),

            'mobile': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter Mobile Number',
                'pattern': '[6-9][0-9]{9}'
            }),

            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter Email'
            }),

            'locality': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter Locality'
            }),

            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter Address'
            }),

            'city': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter City',
                'pattern': '[A-Za-z ]+'
            }),

            'state': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter State',
                'pattern': '[A-Za-z ]+'
            }),
        }

    def save(self, commit=True):
        user = super().save(commit=False)
        user.status = "active"   # Automatically set status
        if commit:
            user.save()
        return user