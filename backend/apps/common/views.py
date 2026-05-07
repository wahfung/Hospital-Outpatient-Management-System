"""Common views."""
import logging
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter

from .models import Department, ICD10Code, ExamItem, TreatmentItem, DiagnosisTemplate
from .serializers import (
    DepartmentSerializer, ICD10CodeSerializer,
    ExamItemSerializer, TreatmentItemSerializer, DiagnosisTemplateSerializer
)

logger = logging.getLogger(__name__)


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.filter(is_active=True)
    serializer_class = DepartmentSerializer
    filter_backends = [SearchFilter]
    search_fields = ['name', 'code']
    pagination_class = None


class ICD10CodeViewSet(viewsets.ModelViewSet):
    queryset = ICD10Code.objects.all()
    serializer_class = ICD10CodeSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['department', 'is_common', 'category']
    search_fields = ['code', 'name']

    @action(detail=False, methods=['get'])
    def common(self, request):
        """获取常用诊断"""
        department_id = request.query_params.get('department')
        queryset = self.queryset.filter(is_common=True)
        if department_id:
            queryset = queryset.filter(department_id=department_id)
        serializer = self.get_serializer(queryset[:50], many=True)
        return Response(serializer.data)


class ExamItemViewSet(viewsets.ModelViewSet):
    queryset = ExamItem.objects.filter(is_active=True)
    serializer_class = ExamItemSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['category']
    search_fields = ['code', 'name']
    pagination_class = None


class TreatmentItemViewSet(viewsets.ModelViewSet):
    queryset = TreatmentItem.objects.filter(is_active=True)
    serializer_class = TreatmentItemSerializer
    filter_backends = [SearchFilter]
    search_fields = ['code', 'name']
    pagination_class = None


class DiagnosisTemplateViewSet(viewsets.ModelViewSet):
    queryset = DiagnosisTemplate.objects.filter(is_active=True)
    serializer_class = DiagnosisTemplateSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['department']
    search_fields = ['name']
    pagination_class = None
