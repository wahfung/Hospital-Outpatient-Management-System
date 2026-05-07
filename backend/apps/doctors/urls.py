"""Doctor workstation URLs."""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    MedicalRecordViewSet, PrescriptionViewSet,
    ExamRequestViewSet, TreatmentRecordViewSet
)

router = DefaultRouter()
router.register('medical-records', MedicalRecordViewSet)
router.register('prescriptions', PrescriptionViewSet)
router.register('exam-requests', ExamRequestViewSet)
router.register('treatment-records', TreatmentRecordViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
