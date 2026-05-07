"""Doctor workstation serializers."""
from rest_framework import serializers
from .models import MedicalRecord, Prescription, PrescriptionItem, ExamRequest, TreatmentRecord
from apps.common.serializers import ICD10CodeSerializer, ExamItemSerializer, TreatmentItemSerializer
from apps.pharmacy.serializers import DrugSerializer


class MedicalRecordSerializer(serializers.ModelSerializer):
    visit_no = serializers.CharField(source='visit.visit_no', read_only=True)
    patient_name = serializers.CharField(source='visit.patient.name', read_only=True)
    icd_codes_detail = ICD10CodeSerializer(source='icd_codes', many=True, read_only=True)

    class Meta:
        model = MedicalRecord
        fields = [
            'id', 'visit', 'visit_no', 'patient_name',
            'chief_complaint', 'present_illness', 'physical_exam',
            'diagnosis', 'icd_codes', 'icd_codes_detail',
            'created_at', 'updated_at'
        ]


class PrescriptionItemSerializer(serializers.ModelSerializer):
    drug_name = serializers.CharField(source='drug.name', read_only=True)
    drug_spec = serializers.CharField(source='drug.specification', read_only=True)
    drug_unit = serializers.CharField(source='drug.unit', read_only=True)
    stock = serializers.IntegerField(source='drug.stock', read_only=True)

    class Meta:
        model = PrescriptionItem
        fields = [
            'id', 'drug', 'drug_name', 'drug_spec', 'drug_unit', 'stock',
            'quantity', 'unit_price', 'subtotal', 'dosage', 'frequency', 'days'
        ]
        read_only_fields = ['subtotal']


class PrescriptionSerializer(serializers.ModelSerializer):
    items = PrescriptionItemSerializer(many=True, read_only=True)
    visit_no = serializers.CharField(source='visit.visit_no', read_only=True)
    patient_name = serializers.CharField(source='visit.patient.name', read_only=True)
    patient_gender = serializers.CharField(source='visit.patient.get_gender_display', read_only=True)
    patient_age = serializers.IntegerField(source='visit.patient.age', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Prescription
        fields = [
            'id', 'prescription_no', 'visit', 'visit_no',
            'patient_name', 'patient_gender', 'patient_age',
            'status', 'status_display', 'total_amount', 'notes',
            'items', 'created_at', 'updated_at'
        ]
        read_only_fields = ['prescription_no', 'total_amount']


class PrescriptionCreateSerializer(serializers.Serializer):
    """创建处方"""
    visit_id = serializers.IntegerField()
    notes = serializers.CharField(required=False, allow_blank=True, default='')
    items = serializers.ListField(
        child=serializers.DictField(),
        min_length=1
    )

    def validate_items(self, items):
        for item in items:
            if not all(k in item for k in ['drug_id', 'quantity']):
                raise serializers.ValidationError("每个药品需要包含 drug_id 和 quantity")
            if item['quantity'] <= 0:
                raise serializers.ValidationError("数量必须大于0")
        return items


class ExamRequestSerializer(serializers.ModelSerializer):
    visit_no = serializers.CharField(source='visit.visit_no', read_only=True)
    patient_name = serializers.CharField(source='visit.patient.name', read_only=True)
    exam_item_name = serializers.CharField(source='exam_item.name', read_only=True)
    exam_item_category = serializers.CharField(source='exam_item.get_category_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = ExamRequest
        fields = [
            'id', 'request_no', 'visit', 'visit_no', 'patient_name',
            'exam_item', 'exam_item_name', 'exam_item_category',
            'status', 'status_display', 'price',
            'clinical_diagnosis', 'notes', 'result',
            'created_at', 'executed_at', 'reported_at'
        ]
        read_only_fields = ['request_no', 'price']


class TreatmentRecordSerializer(serializers.ModelSerializer):
    visit_no = serializers.CharField(source='visit.visit_no', read_only=True)
    patient_name = serializers.CharField(source='visit.patient.name', read_only=True)
    treatment_item_name = serializers.CharField(source='treatment_item.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = TreatmentRecord
        fields = [
            'id', 'record_no', 'visit', 'visit_no', 'patient_name',
            'treatment_item', 'treatment_item_name',
            'status', 'status_display', 'price', 'quantity',
            'notes', 'executor', 'created_at', 'executed_at'
        ]
        read_only_fields = ['record_no', 'price']
