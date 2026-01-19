from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password

from App.models import TimeSlot, UserProfile


def check_user(user_name):
    try:
        user_name=user_name.lower()
        user=User.objects.get(username=user_name)
    except:
        raise forms.ValidationError('User Not Found')

def check_password(password):
    if len(password) >= 8:
        pass
    else:
        raise forms.ValidationError('Password is too short')
    pass

def validate_email_domain(email):
    """Validate email: must be *.lhr@rootsivy.edu.pk (e.g. student.lhr@rootsivy.edu.pk or .lhr@rootsivy.edu.pk)"""
    import re
    # .lhr@rootsivy.edu.pk must always be present for students and teachers
    email_pattern = r'^[a-zA-Z0-9._%+-]*\.lhr@rootsivy\.edu\.pk$'
    if not re.match(email_pattern, email):
        raise forms.ValidationError('Please enter a valid Roots Ivy email (must contain .lhr@rootsivy.edu.pk).')
    return email

def register_email(_email):
    # First validate the email domain
    validate_email_domain(_email)
    # Then check if email already exists
    try:
        _user=User.objects.get(email=_email)
    except:
        return
    raise forms.ValidationError('User with same email address already exist!')

class RegisterForm(forms.ModelForm):
    email = forms.EmailField(validators=[register_email],widget=forms.EmailInput(attrs={'class':"form-control", 'placeholder': 'student.lhr@rootsivy.edu.pk or .lhr@rootsivy.edu.pk'}))
    password = forms.CharField(validators=[validate_password],widget=forms.PasswordInput(attrs={'class':"form-control"}))
    username = forms.CharField(widget=forms.TextInput(attrs={'class':"form-control"}))
    profile_image = forms.ImageField(required=False, widget=forms.FileInput(attrs={'class': "form-control"}))  # Added profile image field
    department = forms.CharField(widget=forms.TextInput(attrs={'class':"form-control"}))
    class Meta:
        model=User
        fields =('username', 'email' , 'password','profile_image','department')

class LoginForm(forms.Form):
    username = forms.CharField(widget=forms.TextInput(attrs={'class':"form-control form-control-lg"}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class':"form-control form-control-lg"}))


class ProfileUpdateForm(forms.ModelForm):
    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    department = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    profile_image = forms.ImageField(required=False, widget=forms.FileInput(attrs={'class': 'form-control'}))
    
    class Meta:
        model = UserProfile
        fields = ['profile_image', 'department']

class TimeSlotForm(forms.ModelForm):
    time = forms.TimeField(
        input_formats=['%I:%M %p'],  # This allows times like 9:00 AM or 3:30 PM
        widget=forms.TimeInput(format='%I:%M %p', attrs={'placeholder': '9:00 AM'})
    )

    class Meta:
        model = TimeSlot
        fields = '__all__'



