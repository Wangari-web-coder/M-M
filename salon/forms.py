from django import forms
from django.contrib.auth import authenticate, get_user_model

from .models import Appointment, ContactMessage, ServiceAvailability, UserProfile


class RegisterForm(forms.Form):
    first_name = forms.CharField(max_length=150, label="First name")
    surname = forms.CharField(max_length=150, label="Surname")
    email = forms.EmailField(label="Email")
    phone_number = forms.CharField(max_length=40, label="Phone number")
    password = forms.CharField(widget=forms.PasswordInput, label="Password")
    confirm_password = forms.CharField(widget=forms.PasswordInput, label="Confirm password")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        User = get_user_model()
        if User.objects.filter(email__iexact=email).exists() or User.objects.filter(username__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")
        if password and confirm_password and password != confirm_password:
            self.add_error("confirm_password", "Passwords do not match.")
        return cleaned_data

    def save(self):
        User = get_user_model()
        user = User.objects.create_user(
            username=self.cleaned_data["email"],
            email=self.cleaned_data["email"],
            password=self.cleaned_data["password"],
            first_name=self.cleaned_data["first_name"].strip(),
            last_name=self.cleaned_data["surname"].strip(),
        )
        UserProfile.objects.create(user=user, phone_number=self.cleaned_data["phone_number"].strip())
        return user


class LoginForm(forms.Form):
    email = forms.EmailField(label="Email")
    password = forms.CharField(widget=forms.PasswordInput, label="Password")

    def __init__(self, *args, request=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.request = request
        self.user = None

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get("email")
        password = cleaned_data.get("password")

        if email and password:
            self.user = authenticate(self.request, username=email.strip().lower(), password=password)
            if self.user is None:
                raise forms.ValidationError("Enter a valid email and password.")
        return cleaned_data


class ContactMessageForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ["full_name", "email", "message"]
        labels = {
            "full_name": "Full name",
            "email": "Email address",
            "message": "Message",
        }
        widgets = {
            "full_name": forms.TextInput(attrs={"placeholder": "Your full name"}),
            "email": forms.EmailInput(attrs={"placeholder": "you@example.com"}),
            "message": forms.Textarea(attrs={"placeholder": "Write your message here"}),
        }


class ServiceAvailabilityForm(forms.ModelForm):
    class Meta:
        model = ServiceAvailability
        fields = ["service", "staff_member", "day_of_week", "appointment_time", "is_active"]
        labels = {
            "service": "Service",
            "staff_member": "Staff member",
            "day_of_week": "Available day",
            "appointment_time": "Time customer should come",
            "is_active": "Active",
        }
        widgets = {
            "appointment_time": forms.TimeInput(attrs={"type": "time"}),
            "staff_member": forms.TextInput(attrs={"placeholder": "Staff member name"}),
        }
