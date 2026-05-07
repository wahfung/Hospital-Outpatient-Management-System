"""Billing URLs."""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import BillViewSet, DailyReportViewSet

router = DefaultRouter()
router.register('bills', BillViewSet)
router.register('reports', DailyReportViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
