from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser, MaidProfile, JobRequest

# 1. CLIENT SIGNUP FORM
class ClientSignUpForm(UserCreationForm):
    phone_number = forms.CharField(required=True)
    
    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ('username', 'email', 'phone_number')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_client = True  # Auto-tag as Client
        if commit:
            user.save()
        return user

# 2. MAID SIGNUP FORM (Step 1: Account)
class MaidSignUpForm(UserCreationForm):
    phone_number = forms.CharField(required=True)

    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ('username', 'email', 'phone_number')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_maid = True # Auto-tag as Maid
        if commit:
            user.save()
        return user

# 3. MAID PROFILE FORM (Step 2: Verification Details)
class MaidProfileForm(forms.ModelForm):
    class Meta:
        model = MaidProfile
        fields = [
            'national_id_number', 
            'national_id_photo', 
            'selfie_with_id', 
            'preferred_districts',
            'skills_cleaning',
            'skills_cooking',
            'skills_laundry',
            'skills_childcare',
            'is_available_now' # Crucial for your app
        ]
        widgets = {
            'preferred_districts': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Masaki, Kinondoni, Upanga...'}),
        }

# 4. JOB BOOKING FORM
class JobBookingForm(forms.ModelForm):
    class Meta:
        model = JobRequest
        fields = ['scheduled_for', 'location_address', 'estimated_hours'] # <--- Added these?
        widgets = {
            'scheduled_for': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'location_address': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
            'estimated_hours': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
        }

# 5. Job Completion Form
class JobCompletionForm(forms.ModelForm):
    class Meta:
        model = JobRequest
        fields = ['rating', 'review_text']
        widgets = {
            'rating': forms.Select(attrs={'class': 'form-select'}),
            'review_text': forms.Textarea(attrs={'rows': 3, 'class': 'form-control', 'placeholder': 'How was the service?'}),
        }