"""Patient views."""
import logging
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from django.utils import timezone
from django.db import transaction, models

from .models import Patient, Visit
from .serializers import (
    PatientSerializer, PatientCreateSerializer,
    VisitSerializer, RegistrationSerializer
)
from apps.common.models import Department

logger = logging.getLogger(__name__)


class PatientViewSet(viewsets.ModelViewSet):
    queryset = Patient.objects.all()
    serializer_class = PatientSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    search_fields = ['name', 'medical_record_no', 'phone']

    def get_serializer_class(self):
        if self.action == 'create':
            return PatientCreateSerializer
        return PatientSerializer

    @action(detail=False, methods=['get'])
    def search(self, request):
        """搜索患者"""
        keyword = request.query_params.get('keyword', '')
        if not keyword:
            return Response([])

        patients = Patient.objects.filter(
            models.Q(name__icontains=keyword) |
            models.Q(medical_record_no__icontains=keyword)
        )[:20]

        serializer = PatientSerializer(patients, many=True)
        return Response(serializer.data)


class VisitViewSet(viewsets.ModelViewSet):
    queryset = Visit.objects.select_related('patient', 'department').all()
    serializer_class = VisitSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['status', 'department', 'visit_date']
    search_fields = ['visit_no', 'patient__name', 'patient__medical_record_no']

    @action(detail=False, methods=['post'])
    def register(self, request):
        """挂号 - 支持新患者和历史患者"""
        serializer = RegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            with transaction.atomic():
                if data.get('patient_id'):
                    patient = Patient.objects.get(id=data['patient_id'])
                    logger.info(f"历史患者挂号: {patient.name}")
                else:
                    # 检查是否已存在相同姓名+手机号的患者
                    existing_patient = Patient.objects.filter(
                        name=data['name'],
                        phone=data['phone']
                    ).first()
                    if existing_patient:
                        patient = existing_patient
                        logger.info(f"复用已有患者: {patient.name}, 病历号: {patient.medical_record_no}")
                    else:
                        patient = Patient.objects.create(
                            medical_record_no=Patient.generate_medical_record_no(),
                            name=data['name'],
                            gender=data['gender'],
                            age=data['age'],
                            phone=data['phone']
                        )
                        logger.info(f"新患者登记: {patient.name}, 病历号: {patient.medical_record_no}")

                department = Department.objects.get(id=data['department_id'])
                visit = Visit.objects.create(
                    visit_no=Visit.generate_visit_no(),
                    patient=patient,
                    department=department,
                    queue_number=Visit.get_next_queue_number(department.id),
                    status='waiting'
                )
                logger.info(f"挂号成功: {visit.visit_no}, 排队号: {visit.queue_number}")

                return Response({
                    'success': True,
                    'message': '挂号成功',
                    'data': {
                        'visit': VisitSerializer(visit).data,
                        'patient': PatientSerializer(patient).data
                    }
                }, status=status.HTTP_201_CREATED)

        except Department.DoesNotExist:
            logger.error(f"科室不存在: {data['department_id']}")
            return Response({
                'success': False,
                'message': '科室不存在'
            }, status=status.HTTP_400_BAD_REQUEST)
        except Patient.DoesNotExist:
            logger.error(f"患者不存在: {data.get('patient_id')}")
            return Response({
                'success': False,
                'message': '患者不存在'
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.exception("挂号失败")
            return Response({
                'success': False,
                'message': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['get'])
    def queue(self, request):
        """获取待诊队列"""
        department_id = request.query_params.get('department')
        today = timezone.now().date()

        queryset = self.queryset.filter(
            visit_date=today,
            status__in=['waiting', 'in_progress']
        ).order_by('status', 'queue_number')

        if department_id:
            queryset = queryset.filter(department_id=department_id)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def call(self, request, pk=None):
        """叫号"""
        visit = self.get_object()
        if visit.status != 'waiting':
            return Response({
                'success': False,
                'message': '当前状态不能叫号'
            }, status=status.HTTP_400_BAD_REQUEST)

        visit.status = 'in_progress'
        visit.called_at = timezone.now()
        visit.save()
        logger.info(f"叫号: {visit.visit_no}")

        return Response({
            'success': True,
            'message': '叫号成功',
            'data': VisitSerializer(visit).data
        })

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """完成就诊"""
        visit = self.get_object()
        visit.status = 'completed'
        visit.completed_at = timezone.now()
        visit.save()
        logger.info(f"就诊完成: {visit.visit_no}")

        return Response({
            'success': True,
            'message': '就诊完成',
            'data': VisitSerializer(visit).data
        })

    @action(detail=False, methods=['get'])
    def today_stats(self, request):
        """今日统计"""
        today = timezone.now().date()
        department_id = request.query_params.get('department')

        queryset = Visit.objects.filter(visit_date=today)
        if department_id:
            queryset = queryset.filter(department_id=department_id)

        stats = {
            'total': queryset.count(),
            'waiting': queryset.filter(status='waiting').count(),
            'in_progress': queryset.filter(status='in_progress').count(),
            'completed': queryset.filter(status='completed').count(),
        }
        return Response(stats)
