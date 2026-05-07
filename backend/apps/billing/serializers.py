"""Billing serializers."""
from rest_framework import serializers
from .models import Bill, BillItem, DailyReport


class BillItemSerializer(serializers.ModelSerializer):
    item_type_display = serializers.CharField(source='get_item_type_display', read_only=True)

    class Meta:
        model = BillItem
        fields = ['id', 'item_type', 'item_type_display', 'item_name', 'quantity', 'unit_price', 'subtotal', 'reference_id', 'reference_no']


class BillSerializer(serializers.ModelSerializer):
    items = BillItemSerializer(many=True, read_only=True)
    visit_no = serializers.CharField(source='visit.visit_no', read_only=True)
    patient_name = serializers.CharField(source='visit.patient.name', read_only=True)
    patient_gender = serializers.CharField(source='visit.patient.get_gender_display', read_only=True)
    patient_age = serializers.IntegerField(source='visit.patient.age', read_only=True)
    medical_record_no = serializers.CharField(source='visit.patient.medical_record_no', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    payment_method_display = serializers.CharField(source='get_payment_method_display', read_only=True)

    class Meta:
        model = Bill
        fields = ['id', 'bill_no', 'visit', 'visit_no', 'patient_name', 'patient_gender', 'patient_age', 'medical_record_no', 'total_amount', 'paid_amount', 'status', 'status_display', 'payment_method', 'payment_method_display', 'items', 'paid_at', 'created_at']
        read_only_fields = ['bill_no', 'total_amount']


class DailyReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = DailyReport
        fields = '__all__'
