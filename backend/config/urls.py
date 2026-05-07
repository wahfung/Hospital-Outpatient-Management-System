"""URL configuration for hospital outpatient system."""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/patients/', include('apps.patients.urls')),
    path('api/doctors/', include('apps.doctors.urls')),
    path('api/pharmacy/', include('apps.pharmacy.urls')),
    path('api/billing/', include('apps.billing.urls')),
    path('api/common/', include('apps.common.urls')),
]
