"""Billing views."""
import logging
from decimal import Decimal
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from django.utils import timezone
from django.db import transaction
from django.db.models import Sum

from .models import Bill, BillItem, DailyReport
from .serializers import BillSerializer, DailyReportSerializer
from apps.patients.models import Visit
from apps.doctors.models import Prescription, ExamRequest, TreatmentRecord

logger = logging.getLogger(__name__)


class BillViewSet(viewsets.ModelViewSet):
    queryset = Bill.objects.select_related('visit', 'visit__patient').prefetch_related('items').all()
    serializer_class = BillSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['status', 'payment_method']
    search_fields = ['bill_no', 'visit__visit_no', 'visit__patient__name']

    @action(detail=False, methods=['get'])
    def by_barcode(self, request):
        """通过条码获取待缴费项目"""
        barcode = request.query_params.get('barcode', '').strip()
        if not barcode:
            return Response({'success': False, 'message': '请提供条码'}, status=status.HTTP_400_BAD_REQUEST)

        visit = None
        if barcode.startswith('RX'):
            try:
                prescription = Prescription.objects.get(prescription_no=barcode)
                visit = prescription.visit
            except Prescription.DoesNotExist:
                pass
        elif barcode.startswith('V'):
            try:
                visit = Visit.objects.get(visit_no=barcode)
            except Visit.DoesNotExist:
                pass

        if not visit:
            return Response({'success': False, 'message': '未找到相关记录'}, status=status.HTTP_404_NOT_FOUND)

        bill, created = Bill.objects.get_or_create(
            visit=visit, status='pending',
            defaults={'bill_no': Bill.generate_bill_no()}
        )

        items_data = []

        prescriptions = Prescription.objects.filter(visit=visit, status='submitted').prefetch_related('items', 'items__drug')
        for rx in prescriptions:
            for item in rx.items.all():
                items_data.append({
                    'item_type': 'drug',
                    'item_name': f'{item.drug.name} ({item.drug.specification})',
                    'quantity': item.quantity,
                    'unit_price': item.unit_price,
                    'reference_id': rx.id,
                    'reference_no': rx.prescription_no
                })

        exam_requests = ExamRequest.objects.filter(visit=visit, status='requested').select_related('exam_item')
        for exam in exam_requests:
            items_data.append({
                'item_type': 'exam',
                'item_name': exam.exam_item.name,
                'quantity': 1,
                'unit_price': exam.price,
                'reference_id': exam.id,
                'reference_no': exam.request_no
            })

        treatments = TreatmentRecord.objects.filter(visit=visit, status='requested').select_related('treatment_item')
        for tr in treatments:
            items_data.append({
                'item_type': 'treatment',
                'item_name': tr.treatment_item.name,
                'quantity': tr.quantity,
                'unit_price': tr.price,
                'reference_id': tr.id,
                'reference_no': tr.record_no
            })

        if created or items_data:
            BillItem.objects.filter(bill=bill).delete()
            total = Decimal('0')
            for item_data in items_data:
                subtotal = item_data['quantity'] * item_data['unit_price']
                BillItem.objects.create(bill=bill, item_type=item_data['item_type'], item_name=item_data['item_name'], quantity=item_data['quantity'], unit_price=item_data['unit_price'], subtotal=subtotal, reference_id=item_data['reference_id'], reference_no=item_data['reference_no'])
                total += subtotal
            bill.total_amount = total
            bill.save(update_fields=['total_amount', 'updated_at'])

        bill.refresh_from_db()
        return Response({'success': True, 'data': BillSerializer(bill).data})

    @action(detail=True, methods=['post'])
    def pay(self, request, pk=None):
        """支付"""
        bill = self.get_object()
        if bill.status != 'pending':
            return Response({'success': False, 'message': '账单状态不正确'}, status=status.HTTP_400_BAD_REQUEST)

        payment_method = request.data.get('payment_method', 'cash')
        paid_amount = request.data.get('paid_amount', bill.total_amount)

        try:
            with transaction.atomic():
                bill.status = 'paid'
                bill.payment_method = payment_method
                bill.paid_amount = paid_amount
                bill.paid_at = timezone.now()
                bill.save()

                reference_nos = bill.items.values_list('reference_no', flat=True)
                Prescription.objects.filter(prescription_no__in=reference_nos).update(status='paid')
                ExamRequest.objects.filter(request_no__in=reference_nos).update(status='paid')
                TreatmentRecord.objects.filter(record_no__in=reference_nos).update(status='paid')

            logger.info(f"收费成功: {bill.bill_no}")
            return Response({'success': True, 'message': '收费成功', 'data': BillSerializer(bill).data})
        except Exception as e:
            logger.exception("收费失败")
            return Response({'success': False, 'message': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=True, methods=['get'])
    def receipt(self, request, pk=None):
        """获取收据数据"""
        bill = self.get_object()
        data = BillSerializer(bill).data
        data['barcode'] = bill.bill_no
        return Response(data)


class DailyReportViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = DailyReport.objects.all()
    serializer_class = DailyReportSerializer

    @action(detail=False, methods=['get'])
    def today(self, request):
        """今日统计"""
        today = timezone.now().date()
        bills = Bill.objects.filter(paid_at__date=today, status='paid')
        total_amount = bills.aggregate(Sum('paid_amount'))['paid_amount__sum'] or Decimal('0')

        payment_stats = bills.values('payment_method').annotate(amount=Sum('paid_amount'))
        payment_dict = {item['payment_method']: item['amount'] for item in payment_stats}

        item_stats = BillItem.objects.filter(bill__in=bills).values('item_type').annotate(amount=Sum('subtotal'))
        item_dict = {item['item_type']: item['amount'] for item in item_stats}

        visits_count = Visit.objects.filter(visit_date=today).count()

        return Response({
            'report_date': today,
            'total_visits': visits_count,
            'total_amount': total_amount,
            'cash_amount': payment_dict.get('cash', Decimal('0')),
            'wechat_amount': payment_dict.get('wechat', Decimal('0')),
            'alipay_amount': payment_dict.get('alipay', Decimal('0')),
            'card_amount': payment_dict.get('card', Decimal('0')),
            'insurance_amount': payment_dict.get('insurance', Decimal('0')),
            'drug_amount': item_dict.get('drug', Decimal('0')),
            'exam_amount': item_dict.get('exam', Decimal('0')),
            'treatment_amount': item_dict.get('treatment', Decimal('0')),
        })

    @action(detail=False, methods=['post'])
    def generate(self, request):
        """生成日结报表"""
        date_str = request.data.get('date')
        if date_str:
            from datetime import datetime
            report_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        else:
            report_date = timezone.now().date()

        bills = Bill.objects.filter(paid_at__date=report_date, status='paid')
        total_amount = bills.aggregate(Sum('paid_amount'))['paid_amount__sum'] or Decimal('0')

        payment_stats = bills.values('payment_method').annotate(amount=Sum('paid_amount'))
        payment_dict = {item['payment_method']: item['amount'] for item in payment_stats}

        item_stats = BillItem.objects.filter(bill__in=bills).values('item_type').annotate(amount=Sum('subtotal'))
        item_dict = {item['item_type']: item['amount'] for item in item_stats}

        visits_count = Visit.objects.filter(visit_date=report_date).count()

        report, _ = DailyReport.objects.update_or_create(
            report_date=report_date,
            defaults={
                'total_visits': visits_count,
                'total_amount': total_amount,
                'cash_amount': payment_dict.get('cash', Decimal('0')),
                'wechat_amount': payment_dict.get('wechat', Decimal('0')),
                'alipay_amount': payment_dict.get('alipay', Decimal('0')),
                'card_amount': payment_dict.get('card', Decimal('0')),
                'insurance_amount': payment_dict.get('insurance', Decimal('0')),
                'drug_amount': item_dict.get('drug', Decimal('0')),
                'exam_amount': item_dict.get('exam', Decimal('0')),
                'treatment_amount': item_dict.get('treatment', Decimal('0')),
            }
        )

        return Response({'success': True, 'message': '报表生成成功', 'data': DailyReportSerializer(report).data})
