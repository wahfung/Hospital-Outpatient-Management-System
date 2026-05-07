"""Common URLs."""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    DepartmentViewSet, ICD10CodeViewSet, ExamItemViewSet,
    TreatmentItemViewSet, DiagnosisTemplateViewSet
)

router = DefaultRouter()
router.register('departments', DepartmentViewSet)
router.register('icd10', ICD10CodeViewSet)
router.register('exam-items', ExamItemViewSet)
router.register('treatment-items', TreatmentItemViewSet)
router.register('diagnosis-templates', DiagnosisTemplateViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
