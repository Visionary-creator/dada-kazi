from django.contrib import admin
from .models import CustomUser, MaidProfile, JobRequest

admin.site.register(CustomUser)
admin.site.register(MaidProfile)
admin.site.register(JobRequest)