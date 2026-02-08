# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone 
from .forms import JobBookingForm, ClientSignUpForm, MaidSignUpForm, MaidProfileForm, JobCompletionForm
from .models import MaidProfile, JobRequest
from django.db.models import Q

# 1. HOME PAGE
def home(request):
    # Scenario 1: The user is a CLIENT (Show Dashboard)
    if request.user.is_authenticated and not request.user.is_maid:
        active_requests = JobRequest.objects.filter(
            client=request.user, 
            status__in=['PENDING', 'ACCEPTED']
        ).order_by('-created_at')
        
        return render(request, 'core/home.html', {
            'active_requests': active_requests
        })
    
    # Scenario 2: The user is a MAID (Show Dashboard Link)
    elif request.user.is_authenticated and request.user.is_maid:
        return render(request, 'core/home.html')

    # Scenario 3: The user is a GUEST (Show Landing Page)
    else:
        return render(request, 'core/home.html')

# 2. CLIENT REGISTRATION
def register_client(request):
    if request.method == 'POST':
        form = ClientSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user) # Log them in immediately
            return redirect('home') # Send them to home page
    else:
        form = ClientSignUpForm()
    return render(request, 'core/registration/signup_client.html', {'form': form})

# 3. MAID REGISTRATION (Step 1)
def register_maid(request):
    if request.method == 'POST':
        form = MaidSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('maid_profile_setup') # Send to Step 2
    else:
        form = MaidSignUpForm()
    return render(request, 'core/registration/signup_maid.html', {'form': form})

# 4. MAID PROFILE SETUP (Step 2)
@login_required
def maid_profile_setup(request):
    # Ensure only maids can access this
    if not request.user.is_maid:
        return redirect('home')

    if request.method == 'POST':
        # request.FILES is needed to handle image uploads
        form = MaidProfileForm(request.POST, request.FILES) 
        if form.is_valid():
            profile = form.save(commit=False)
            profile.user = request.user # Link profile to current user
            profile.save()
            return redirect('home')
    else:
        form = MaidProfileForm()
    return render(request, 'core/registration/setup_profile.html', {'form': form})

# 5. SEARCH & LIST VIEW
def maid_list(request):
    # Start with ALL Verified and Available maids
    # This ensures safety and speed (the core promises)
    maids = MaidProfile.objects.filter(is_verified=True, is_available_now=True)
    
    # FILTER 1: Location Search
    query = request.GET.get('q')
    if query:
        # Search if the district contains the text (case-insensitive)
        maids = maids.filter(preferred_districts__icontains=query)

    # FILTER 2: Skills
    if request.GET.get('cleaning'):
        maids = maids.filter(skills_cleaning=True)
    if request.GET.get('cooking'):
        maids = maids.filter(skills_cooking=True)
    if request.GET.get('laundry'):
        maids = maids.filter(skills_laundry=True)
    if request.GET.get('childcare'):
        maids = maids.filter(skills_childcare=True)

    context = {
        'maids': maids,
    }
    return render(request, 'core/maid_list.html', context)

# 6. BOOKING VIEW
@login_required
def book_maid(request, maid_id):
    # Get the maid or show 404 error if not found
    maid = get_object_or_404(MaidProfile, pk=maid_id)
    
    if request.method == 'POST':
        form = JobBookingForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.client = request.user      # The person logged in
            job.maid = maid                # The maid selected
            job.status = 'PENDING'         # Initial status
            job.save()
            return redirect('home')
    else:
        form = JobBookingForm()

    return render(request, 'core/book_maid.html', {'form': form, 'maid': maid})


# 7. MAID DASHBOARD & JOB MANAGEMENT
@login_required
def maid_dashboard(request):
    # Security Check: Only maids allowed
    if not request.user.is_maid:
        return redirect('home')

    # Get the profile
    maid_profile = request.user.maid_profile

    # Handle Accept/Decline Actions
    if request.method == 'POST':
        job_id = request.POST.get('job_id')
        action = request.POST.get('action')
        
        # Find the job (ensure it belongs to this maid!)
        job = get_object_or_404(JobRequest, pk=job_id, maid=maid_profile)
        
        if action == 'accept':
            job.status = 'ACCEPTED'
            job.save()
            # In a real app, we would send an SMS to the client here
        elif action == 'decline':
            job.status = 'CANCELLED'
            job.save()

        return redirect('maid_dashboard')

    # Get Lists of Jobs
    pending_jobs = JobRequest.objects.filter(maid=maid_profile, status='PENDING').order_by('scheduled_for')
    upcoming_jobs = JobRequest.objects.filter(maid=maid_profile, status='ACCEPTED').order_by('scheduled_for')

    context = {
        'pending_jobs': pending_jobs,
        'upcoming_jobs': upcoming_jobs,
    }
    return render(request, 'core/maid_dashboard.html', context)

# 8. DISPATCHER DASHBOARD (The "Control Room")
@login_required
def dispatcher_dashboard(request):
    # SECURITY: Only allow Staff (Admin/Dispatcher) to see this
    if not request.user.is_staff:
        return redirect('home')

    # Handle the Buttons (Confirm / Cancel)
    if request.method == 'POST':
        job_id = request.POST.get('job_id')
        action = request.POST.get('action')
        job = get_object_or_404(JobRequest, pk=job_id)

        if action == 'confirm':
            job.status = 'ACCEPTED'
            job.save()
            # TODO: Integrate SMS API here (Twilio/AfricaStalking)
            # send_sms(job.maid.user.phone_number, "Kazi imethibitishwa!")
            
        elif action == 'cancel':
            job.status = 'CANCELLED'
            job.save()
            
        return redirect('dispatcher_dashboard')

    # DATA: Get pending and active jobs
    pending_jobs = JobRequest.objects.filter(status='PENDING').order_by('scheduled_for')
    active_jobs = JobRequest.objects.filter(status='ACCEPTED').order_by('scheduled_for')

    # NEW: Fetch the last 5 completed jobs to show history
    completed_jobs = JobRequest.objects.filter(status='COMPLETED').order_by('-completed_at')[:5]

    context = {
        'pending_jobs': pending_jobs,
        'active_jobs': active_jobs,
        'completed_jobs': completed_jobs, # Pass this to template
    }
    return render(request, 'core/dispatcher_dashboard.html', context)

# 10. MAID PROFILE & REVIEWS VIEW
def maid_profile_detail(request, pk):
    maid = get_object_or_404(MaidProfile, pk=pk)
    
    # Get all reviews for this maid (Completed jobs with text)
    reviews = JobRequest.objects.filter(
        maid=maid, 
        status='COMPLETED', 
        review_text__isnull=False
    ).exclude(review_text__exact='').order_by('-completed_at')

    context = {
        'maid': maid,
        'reviews': reviews,
        'rating': maid.get_average_rating() # We use the helper method we made earlier
    }
    return render(request, 'core/maid_detail.html', context)


@login_required
def complete_job(request, job_id):
    # Security: Ensure only the CLIENT who made the request can complete it
    job = get_object_or_404(JobRequest, pk=job_id, client=request.user)
    
    if request.method == 'POST':
        form = JobCompletionForm(request.POST, instance=job)
        if form.is_valid():
            final_job = form.save(commit=False)
            
            # Update the status and add the timestamp
            final_job.status = 'COMPLETED'
            final_job.completed_at = timezone.now()
            final_job.save()
            
            return redirect('home')
    else:
        form = JobCompletionForm(instance=job)
        
    return render(request, 'core/complete_job.html', {'form': form, 'job': job})

# 11. CANCEL JOB VIEW
@login_required
def cancel_job(request, job_id):
    # Security: Ensure only the CLIENT who made the request can cancel it
    job = get_object_or_404(JobRequest, pk=job_id, client=request.user)
    
    if request.method == 'POST':
        # Logic: Only allow cancellation if status is PENDING
        if job.status == 'PENDING':
            job.status = 'CANCELLED'
            job.save()
            # Optional: Add a flash message here saying "Job Cancelled"
            return redirect('home')
        else:
            # If they try to cancel an active job, just return home (or show error)
            return redirect('home')
            
    # If they somehow get here via GET, just redirect
    return redirect('home')