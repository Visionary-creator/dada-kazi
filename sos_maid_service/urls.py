"""
URL configuration for sos_maid_service project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from core import views

# These imports allow us to serve images (IDs/Selfies)
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),

    # This single line adds login, logout, and password reset URLs
    path('accounts/', include('django.contrib.auth.urls')),

    path('', views.home, name='home'),
    path('signup/client/', views.register_client, name='register_client'),
    path('signup/maid/', views.register_maid, name='register_maid'),
    path('signup/maid/setup/', views.maid_profile_setup, name='maid_profile_setup'),
    path('maids/', views.maid_list, name='maid_list'),
    path('book/<int:maid_id>/', views.book_maid, name='book_maid'),
    # path('maid-dashboard/', views.maid_dashboard, name='maid_dashboard'),
    path('dispatcher/', views.dispatcher_dashboard, name='dispatcher_dashboard'),
    path('maid/<int:pk>/', views.maid_profile_detail, name='maid_profile_detail'),
    path('job/<int:job_id>/complete/', views.complete_job, name='complete_job'),
    path('job/<int:job_id>/cancel/', views.cancel_job, name='cancel_job'),

]

# This magic line allows image display in development mode
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)