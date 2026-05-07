"""Doctor workstation views."""
import logging
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from django.utils import timezone
from django.db import transaction

from .models import MedicalRecord, Prescription, PrescriptionItem, ExamRequest, TreatmentRecord
from .serializers import (
    MedicalRecordSerializer, PrescriptionSerializer, PrescriptionCreateSerializer,
    PrescriptionItemSerializer, ExamRequestSerializer, TreatmentRecordSerializer
)
from apps.patients.models import Visit
from apps.pharmacy.models import Drug
from apps.common.models import ExamItem, TreatmentItem

logger = logging.getLogger(__name__)


class MedicalRecordViewSet(viewsets.ModelViewSet):
    queryset = MedicalRecord.objects.select_related('visit', 'visit__patient').all()
    serializer_class = MedicalRecordSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['visit']

    @action(detail=False, methods=['get'])
    def by_visit(self, request):
        """根据就诊ID获取病历"""
        visit_id = request.query_params.get('visit_id')
        if not visit_id:
            return Response({'error': '缺少visit_id参数'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            record = MedicalRecord.objects.get(visit_id=visit_id)
            serializer = self.get_serializer(record)
            return Response(serializer.data)
        except MedicalRecord.DoesNotExist:
            return Response(None)

    @action(detail=False, methods=['post'])
    def save_record(self, request):
        """保存或更新病历"""
        visit_id = request.data.get('visit_id')
        if not visit_id:
            return Response({'error': '缺少visit_id'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            visit = Visit.objects.get(id=visit_id)
        except Visit.DoesNotExist:
            return Response({'error': '就诊记录不存在'}, status=status.HTTP_404_NOT_FOUND)

        record, created = MedicalRecord.objects.get_or_create(visit=visit)

        record.chief_complaint = request.data.get('chief_complaint', record.chief_complaint)
        record.present_illness = request.data.get('present_illness', record.present_illness)
        record.physical_exam = request.data.get('physical_exam', record.physical_exam)
        record.diagnosis = request.data.get('diagnosis', record.diagnosis)
        record.save()

        icd_codes = request.data.get('icd_codes', [])
        if icd_codes:
            record.icd_codes.set(icd_codes)

        logger.info(f"病历保存成功: visit_id={visit_id}")
        serializer = self.get_serializer(record)
        return Response({
            'success': True,
            'message': '保存成功',
            'data': serializer.data
        })


class PrescriptionViewSet(viewsets.ModelViewSet):
    queryset = Prescription.objects.select_related('visit', 'visit__patient').prefetch_related('items', 'items__drug').all()
    serializer_class = PrescriptionSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['visit', 'status']
    search_fields = ['prescription_no', 'visit__patient__name']

    @action(detail=False, methods=['post'])
    def create_prescription(self, request):
        """创建处方"""
        serializer = PrescriptionCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            with transaction.atomic():
                visit = Visit.objects.get(id=data['visit_id'])

                prescription = Prescription.objects.create(
                    prescription_no=Prescription.generate_prescription_no(),
                    visit=visit,
                    notes=data.get('notes', ''),
                    status='submitted'
                )

                for item_data in data['items']:
                    drug = Drug.objects.get(id=item_data['drug_id'])

                    if drug.stock < item_data['quantity']:
                        raise ValueError(f"药品 {drug.name} 库存不足")

                    PrescriptionItem.objects.create(
                        prescription=prescription,
                        drug=drug,
                        quantity=item_data['quantity'],
                        unit_price=drug.price,
                        dosage=item_data.get('dosage', ''),
                        frequency=item_data.get('frequency', ''),
                        days=item_data.get('days', 1)
                    )

                prescription.calculate_total()
                logger.info(f"处方创建成功: {prescription.prescription_no}")

                return Response({
                    'success': True,
                    'message': '处方创建成功',
                    'data': PrescriptionSerializer(prescription).data
                }, status=status.HTTP_201_CREATED)

        except Visit.DoesNotExist:
            return Response({'success': False, 'message': '就诊记录不存在'}, status=status.HTTP_400_BAD_REQUEST)
        except Drug.DoesNotExist:
            return Response({'success': False, 'message': '药品不存在'}, status=status.HTTP_400_BAD_REQUEST)
        except ValueError as e:
            return Response({'success': False, 'message': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.exception("处方创建失败")
            return Response({'success': False, 'message': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['get'])
    def by_visit(self, request):
        """根据就诊ID获取处方列表"""
        visit_id = request.query_params.get('visit_id')
        if not visit_id:
            return Response([])

        prescriptions = self.queryset.filter(visit_id=visit_id)
        serializer = self.get_serializer(prescriptions, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def print_data(self, request, pk=None):
        """获取处方打印数据"""
        prescription = self.get_object()
        data = PrescriptionSerializer(prescription).data
        data['barcode'] = prescription.prescription_no
        return Response(data)


class ExamRequestViewSet(viewsets.ModelViewSet):
    queryset = ExamRequest.objects.select_related('visit', 'visit__patient', 'exam_item').all()
    serializer_class = ExamRequestSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['visit', 'status', 'exam_item__category']
    search_fields = ['request_no', 'visit__patient__name']

    @action(detail=False, methods=['post'])
    def create_request(self, request):
        """创建检查申请"""
        visit_id = request.data.get('visit_id')
        exam_item_id = request.data.get('exam_item_id')
        clinical_diagnosis = request.data.get('clinical_diagnosis', '')
        notes = request.data.get('notes', '')

        try:
            visit = Visit.objects.get(id=visit_id)
            exam_item = ExamItem.objects.get(id=exam_item_id)

            exam_request = ExamRequest.objects.create(
                request_no=ExamRequest.generate_request_no(),
                visit=visit,
                exam_item=exam_item,
                price=exam_item.price,
                clinical_diagnosis=clinical_diagnosis,
                notes=notes
            )
            logger.info(f"检查申请创建成功: {exam_request.request_no}")

            return Response({
                'success': True,
                'message': '申请成功',
                'data': ExamRequestSerializer(exam_request).data
            }, status=status.HTTP_201_CREATED)

        except Visit.DoesNotExist:
            return Response({'success': False, 'message': '就诊记录不存在'}, status=status.HTTP_400_BAD_REQUEST)
        except ExamItem.DoesNotExist:
            return Response({'success': False, 'message': '检查项目不存在'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'])
    def by_visit(self, request):
        """根据就诊ID获取检查申请"""
        visit_id = request.query_params.get('visit_id')
        if not visit_id:
            return Response([])

        requests = self.queryset.filter(visit_id=visit_id)
        serializer = self.get_serializer(requests, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def execute(self, request, pk=None):
        """执行检查"""
        exam_request = self.get_object()
        if exam_request.status not in ['requested', 'paid']:
            return Response({'success': False, 'message': '当前状态不能执行'}, status=status.HTTP_400_BAD_REQUEST)

        exam_request.status = 'executed'
        exam_request.executed_at = timezone.now()
        exam_request.save()

        return Response({
            'success': True,
            'message': '执行成功',
            'data': ExamRequestSerializer(exam_request).data
        })

    @action(detail=True, methods=['post'])
    def report(self, request, pk=None):
        """出报告"""
        exam_request = self.get_object()
        if exam_request.status != 'executed':
            return Response({'success': False, 'message': '当前状态不能出报告'}, status=status.HTTP_400_BAD_REQUEST)

        exam_request.result = request.data.get('result', '')
        exam_request.status = 'reported'
        exam_request.reported_at = timezone.now()
        exam_request.save()

        return Response({
            'success': True,
            'message': '报告已出',
            'data': ExamRequestSerializer(exam_request).data
        })


class TreatmentRecordViewSet(viewsets.ModelViewSet):
    queryset = TreatmentRecord.objects.select_related('visit', 'visit__patient', 'treatment_item').all()
    serializer_class = TreatmentRecordSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['visit', 'status']
    search_fields = ['record_no', 'visit__patient__name']

    @action(detail=False, methods=['post'])
    def create_record(self, request):
        """创建治疗记录"""
        visit_id = request.data.get('visit_id')
        treatment_item_id = request.data.get('treatment_item_id')
        quantity = request.data.get('quantity', 1)
        notes = request.data.get('notes', '')

        try:
            visit = Visit.objects.get(id=visit_id)
            treatment_item = TreatmentItem.objects.get(id=treatment_item_id)

            record = TreatmentRecord.objects.create(
                record_no=TreatmentRecord.generate_record_no(),
                visit=visit,
                treatment_item=treatment_item,
                price=treatment_item.price,
                quantity=quantity,
                notes=notes
            )
            logger.info(f"治疗记录创建成功: {record.record_no}")

            return Response({
                'success': True,
                'message': '记录创建成功',
                'data': TreatmentRecordSerializer(record).data
            }, status=status.HTTP_201_CREATED)

        except Visit.DoesNotExist:
            return Response({'success': False, 'message': '就诊记录不存在'}, status=status.HTTP_400_BAD_REQUEST)
        except TreatmentItem.DoesNotExist:
            return Response({'success': False, 'message': '治疗项目不存在'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'])
    def by_visit(self, request):
        """根据就诊ID获取治疗记录"""
        visit_id = request.query_params.get('visit_id')
        if not visit_id:
            return Response([])

        records = self.queryset.filter(visit_id=visit_id)
        serializer = self.get_serializer(records, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def execute(self, request, pk=None):
        """执行治疗"""
        record = self.get_object()
        if record.status not in ['requested', 'paid']:
            return Response({'success': False, 'message': '当前状态不能执行'}, status=status.HTTP_400_BAD_REQUEST)

        record.status = 'executed'
        record.executor = request.data.get('executor', '')
        record.executed_at = timezone.now()
        record.save()

        return Response({
            'success': True,
            'message': '执行成功',
            'data': TreatmentRecordSerializer(record).data
        })
