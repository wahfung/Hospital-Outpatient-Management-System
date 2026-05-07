"""Patient serializers."""
from rest_framework import serializers
from .models import Patient, Visit
from apps.common.serializers import DepartmentSerializer


class PatientSerializer(serializers.ModelSerializer):
    gender_display = serializers.CharField(source='get_gender_display', read_only=True)

    class Meta:
        model = Patient
        fields = [
            'id', 'medical_record_no', 'name', 'gender', 'gender_display',
            'age', 'phone', 'id_card', 'address', 'created_at'
        ]
        read_only_fields = ['medical_record_no', 'created_at']


class PatientCreateSerializer(serializers.ModelSerializer):
    """新患者登记"""
    class Meta:
        model = Patient
        fields = ['name', 'gender', 'age', 'phone']

    def create(self, validated_data):
        validated_data['medical_record_no'] = Patient.generate_medical_record_no()
        return super().create(validated_data)


class VisitSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.name', read_only=True)
    patient_gender = serializers.CharField(source='patient.get_gender_display', read_only=True)
    patient_age = serializers.IntegerField(source='patient.age', read_only=True)
    patient_phone = serializers.CharField(source='patient.phone', read_only=True)
    medical_record_no = serializers.CharField(source='patient.medical_record_no', read_only=True)
    department_name = serializers.CharField(source='department.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Visit
        fields = [
            'id', 'visit_no', 'patient', 'patient_name', 'patient_gender',
            'patient_age', 'patient_phone', 'medical_record_no',
            'department', 'department_name', 'status', 'status_display',
            'queue_number', 'visit_date', 'registered_at', 'called_at', 'completed_at'
        ]
        read_only_fields = ['visit_no', 'queue_number', 'registered_at']


class RegistrationSerializer(serializers.Serializer):
    """挂号请求"""
    patient_id = serializers.IntegerField(required=False)
    name = serializers.CharField(max_length=50, required=False)
    gender = serializers.ChoiceField(choices=['M', 'F'], required=False)
    age = serializers.IntegerField(min_value=0, max_value=150, required=False)
    phone = serializers.CharField(max_length=20, required=False)
    department_id = serializers.IntegerField()

    def validate(self, attrs):
        if not attrs.get('patient_id'):
            required_fields = ['name', 'gender', 'age', 'phone']
            missing = [f for f in required_fields if not attrs.get(f)]
            if missing:
                raise serializers.ValidationError(
                    f"新患者登记需要提供: {', '.join(missing)}"
                )
            # 手机号格式校验
            phone = attrs.get('phone', '')
            import re
            if not re.match(r'^1\d{10}$', phone):
                raise serializers.ValidationError("请输入正确的11位手机号")
        return attrs
