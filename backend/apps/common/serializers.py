"""Common serializers."""
from rest_framework import serializers
from .models import Department, ICD10Code, ExamItem, TreatmentItem, DiagnosisTemplate


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ['id', 'name', 'code', 'description', 'is_active']


class ICD10CodeSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source='department.name', read_only=True)

    class Meta:
        model = ICD10Code
        fields = ['id', 'code', 'name', 'category', 'department', 'department_name', 'is_common']


class ExamItemSerializer(serializers.ModelSerializer):
    category_display = serializers.CharField(source='get_category_display', read_only=True)

    class Meta:
        model = ExamItem
        fields = ['id', 'code', 'name', 'category', 'category_display', 'price', 'unit', 'description']


class TreatmentItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = TreatmentItem
        fields = ['id', 'code', 'name', 'price', 'unit', 'description']


class DiagnosisTemplateSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source='department.name', read_only=True)
    icd_codes_detail = ICD10CodeSerializer(source='icd_codes', many=True, read_only=True)

    class Meta:
        model = DiagnosisTemplate
        fields = [
            'id', 'department', 'department_name', 'name',
            'chief_complaint', 'present_illness', 'physical_exam',
            'diagnosis', 'icd_codes', 'icd_codes_detail'
        ]
