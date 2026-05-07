"""Pharmacy URLs."""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DrugCategoryViewSet, DrugViewSet, StockLogViewSet, DispenseViewSet

router = DefaultRouter()
router.register('categories', DrugCategoryViewSet)
router.register('drugs', DrugViewSet)
router.register('stock-logs', StockLogViewSet)
router.register('dispense', DispenseViewSet, basename='dispense')

urlpatterns = [
    path('', include(router.urls)),
]
