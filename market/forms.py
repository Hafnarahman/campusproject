from django import forms
from django.contrib.auth.forms import UserCreationForm,AuthenticationForm
from django.core.validators import RegexValidator
from  market.models import User,Product

class UserRegisterForm(UserCreationForm):
    college_id = forms.CharField(
        max_length=20,
        validators=[
            RegexValidator(
                regex=r'^ASC\d{4}\d{2}$',
                message="College ID must be like: ASC202501, ASC202134"
            )
        ]
    )
    dept = forms.CharField(max_length=100)

    class Meta:
        model = User
        fields = ['college_id', 'username', 'dept', 'email', 'password1', 'password2']
    

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Remove all help text
        for field in self.fields.values():
            field.help_text = ""

        # Make form neat with placeholders
        self.fields['college_id'].widget.attrs['placeholder'] = "College ID"
        self.fields['username'].widget.attrs['placeholder'] = "Username"
        self.fields['dept'].widget.attrs['placeholder'] = "Department"
        self.fields['email'].widget.attrs['placeholder'] = "Email"
        self.fields['password1'].widget.attrs['placeholder'] = "Password"
        self.fields['password2'].widget.attrs['placeholder'] = "Confirm Password"
    

class UserLoginForm(AuthenticationForm):
    ROLE_CHOICES = (
        ('buyer', 'Buyer'),
        ('seller', 'Seller'),
    )

    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'placeholder': 'Username',
            'class': 'form-control' ,
            'autocomplete': 'off' # Bootstrap class
        })
    )

    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Password',
            'class': 'form-control' ,
            'autocomplete': 'new-password' 
        })
    )

    role = forms.ChoiceField(
        choices=ROLE_CHOICES,
        widget=forms.Select(attrs={
        'class': 'form-select',
        'autocomplete':'off'
        }),  
        required=True
    )


class ProductUpdateForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'price', 'description', 'image']
        widgets = {
            'image': forms.FileInput(),  # <-- removes the "Clear" checkbox
        }