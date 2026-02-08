from django.db import models
from django.contrib.auth.models import AbstractUser
from django.db.models import Avg 

# 1. THE USER (Login Info)
class CustomUser(AbstractUser):
    is_client = models.BooleanField(default=False)
    is_maid = models.BooleanField(default=False)
    phone_number = models.CharField(max_length=15, unique=True, null=True, blank=True)

    def __str__(self):
        return self.username

# 2. THE MAID PROFILE (The Critical Data)
class MaidProfile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='maid_profile')
    
    # Verification Documents (Only visible to Admin)
    national_id_number = models.CharField(max_length=20, unique=True)
    national_id_photo = models.ImageField(upload_to='maid_ids/') 
    selfie_with_id = models.ImageField(upload_to='maid_selfies/')
    
    # Admin Controls this Switch
    is_verified = models.BooleanField(default=False) 
    
    # Maid Controls these
    is_available_now = models.BooleanField(default=False)
    preferred_districts = models.TextField(help_text="Comma-separated list (e.g. Masaki, Kinondoni)")
    
    # Skills
    skills_cleaning = models.BooleanField(default=True)
    skills_cooking = models.BooleanField(default=False)
    skills_laundry = models.BooleanField(default=False)
    skills_childcare = models.BooleanField(default=False)

    def get_average_rating(self):
        # Look at all jobs received by this maid that are COMPLETED and have a rating
        reviews = self.jobs_received.filter(status='COMPLETED', rating__isnull=False)
        
        if reviews.exists():
            return round(reviews.aggregate(Avg('rating'))['rating__avg'], 1)
        return 0

    def __str__(self):
        return f"{self.user.username} (Verified: {self.is_verified})"

# 3. THE JOB REQUEST
class JobRequest(models.Model):
    # ... (Keep your existing fields) ...
    STATUS_CHOICES = (
        ('PENDING', 'Pending Acceptance'),
        ('ACCEPTED', 'Maid Accepted'),
        ('COMPLETED', 'Job Done'),
        ('CANCELLED', 'Cancelled'),
    )

    client = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='jobs_requested')
    maid = models.ForeignKey(MaidProfile, on_delete=models.CASCADE, related_name='jobs_received')
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')

    scheduled_for = models.DateTimeField()
    location_address = models.CharField(max_length=200, null=True, blank=True, help_text="Address")
    estimated_hours = models.IntegerField(default=2)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    completed_at = models.DateTimeField(null=True, blank=True)
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)], null=True, blank=True)
    review_text = models.TextField(blank=True, help_text="Client feedback")

    # --- ADD THIS LOGIC ---
    def save(self, *args, **kwargs):
        # Rate: 10,000 TZS per hour (You can change this)
        HOURLY_RATE = 10000 
        
        # Calculate price if it's not already set
        if not self.price:
            self.price = self.estimated_hours * HOURLY_RATE
            
        super().save(*args, **kwargs)
    # ----------------------

    def __str__(self):
        return f"Job: {self.client.username} -> {self.maid.user.username} ({self.status})"
    