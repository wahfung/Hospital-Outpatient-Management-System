"""Pharmacy views."""
import logging
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from django.utils import timezone
from django.db import transaction, models
from django.db.models import Q, F

from .models import DrugCategory, Drug, StockLog
from .serializers import DrugCategorySerializer, DrugSerializer, StockLogSerializer
from apps.doctors.models import Prescription

logger = logging.getLogger(__name__)


class DrugCategoryViewSet(viewsets.ModelViewSet):
    queryset = DrugCategory.objects.all()
    serializer_class = DrugCategorySerializer
    pagination_class = None


class DrugViewSet(viewsets.ModelViewSet):
    queryset = Drug.objects.select_related('category').filter(is_active=True)
    serializer_class = DrugSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['category', 'is_active']
    search_fields = ['code', 'name', 'generic_name']

    @action(detail=False, methods=['get'])
    def stock_warning(self, request):
        """获取库存预警药品"""
        drugs = Drug.objects.filter(
            Q(stock__lte=F('stock_lower_limit')) |
            Q(stock__gte=F('stock_upper_limit')),
            is_active=True
        )
        serializer = self.get_serializer(drugs, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def adjust_stock(self, request, pk=None):
        """库存调整"""
        drug = self.get_object()
        new_stock = request.data.get('stock')
        notes = request.data.get('notes', '')
        operator = request.data.get('operator', '')

        if new_stock is None:
            return Response({'success': False, 'message': '请提供新库存数量'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            new_stock = int(new_stock)
            if new_stock < 0:
                raise ValueError()
        except (ValueError, TypeError):
            return Response({'success': False, 'message': '库存数量无效'}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            before_stock = drug.stock
            quantity = new_stock - before_stock

            StockLog.objects.create(
                drug=drug,
                type='adjust',
                quantity=quantity,
                before_stock=before_stock,
                after_stock=new_stock,
                notes=notes,
                operator=operator
            )

            drug.stock = new_stock
            drug.save(update_fields=['stock', 'updated_at'])

        logger.info(f"库存调整: {drug.name} {before_stock} -> {new_stock}")
        return Response({
            'success': True,
            'message': '库存调整成功',
            'data': DrugSerializer(drug).data
        })


class StockLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = StockLog.objects.select_related('drug').all()
    serializer_class = StockLogSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['drug', 'type']


class DispenseViewSet(viewsets.ViewSet):
    """发药管理"""

    def list(self, request):
        """待发药处方列表"""
        prescriptions = Prescription.objects.filter(
            status='paid'
        ).select_related('visit', 'visit__patient').prefetch_related('items', 'items__drug')

        from apps.doctors.serializers import PrescriptionSerializer
        serializer = PrescriptionSerializer(prescriptions, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def dispense(self, request):
        """发药"""
        prescription_id = request.data.get('prescription_id')
        operator = request.data.get('operator', '')

        if not prescription_id:
            return Response({'success': False, 'message': '缺少处方ID'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            prescription = Prescription.objects.get(id=prescription_id)
        except Prescription.DoesNotExist:
            return Response({'success': False, 'message': '处方不存在'}, status=status.HTTP_404_NOT_FOUND)

        if prescription.status != 'paid':
            return Response({'success': False, 'message': '处方未缴费或已发药'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            with transaction.atomic():
                for item in prescription.items.all():
                    drug = item.drug
                    if drug.stock < item.quantity:
                        raise ValueError(f"药品 {drug.name} 库存不足")

                    before_stock = drug.stock
                    drug.stock -= item.quantity
                    drug.save(update_fields=['stock', 'updated_at'])

                    StockLog.objects.create(
                        drug=drug,
                        type='dispense',
                        quantity=-item.quantity,
                        before_stock=before_stock,
                        after_stock=drug.stock,
                        reference_no=prescription.prescription_no,
                        operator=operator
                    )

                prescription.status = 'dispensed'
                prescription.save(update_fields=['status', 'updated_at'])

            logger.info(f"发药成功: {prescription.prescription_no}")
            return Response({
                'success': True,
                'message': '发药成功'
            })

        except ValueError as e:
            return Response({'success': False, 'message': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.exception("发药失败")
            return Response({'success': False, 'message': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
