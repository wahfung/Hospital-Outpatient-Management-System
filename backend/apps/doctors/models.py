"""Doctor workstation models."""
from django.db import models
from django.utils import timezone
from apps.patients.models import Visit
from apps.common.models import ICD10Code, ExamItem, TreatmentItem
from apps.pharmacy.models import Drug


class MedicalRecord(models.Model):
    """电子病历"""
    visit = models.OneToOneField(
        Visit, on_delete=models.CASCADE,
        verbose_name='就诊记录', related_name='medical_record'
    )
    chief_complaint = models.TextField('主诉', blank=True)
    present_illness = models.TextField('现病史', blank=True)
    physical_exam = models.TextField('体格检查', blank=True)
    diagnosis = models.TextField('诊断', blank=True)
    icd_codes = models.ManyToManyField(
        ICD10Code, blank=True, verbose_name='ICD诊断编码',
        related_name='medical_records'
    )
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'medical_record'
        verbose_name = '电子病历'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f'病历 - {self.visit.visit_no}'


class Prescription(models.Model):
    """处方"""
    STATUS_CHOICES = [
        ('draft', '草稿'),
        ('submitted', '已提交'),
        ('paid', '已缴费'),
        ('dispensed', '已发药'),
        ('cancelled', '已取消'),
    ]

    prescription_no = models.CharField('处方号', max_length=20, unique=True, db_index=True)
    visit = models.ForeignKey(
        Visit, on_delete=models.CASCADE,
        verbose_name='就诊记录', related_name='prescriptions'
    )
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='draft')
    total_amount = models.DecimalField('总金额', max_digits=10, decimal_places=2, default=0)
    notes = models.TextField('备注', blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'prescription'
        verbose_name = '处方'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return self.prescription_no

    @classmethod
    def generate_prescription_no(cls):
        """生成处方号"""
        today = timezone.now().strftime('%Y%m%d')
        prefix = f'RX{today}'
        last = cls.objects.filter(
            prescription_no__startswith=prefix
        ).order_by('-prescription_no').first()

        if last:
            last_seq = int(last.prescription_no[-4:])
            new_seq = last_seq + 1
        else:
            new_seq = 1

        return f'{prefix}{new_seq:04d}'

    def calculate_total(self):
        """计算总金额"""
        total = sum(item.subtotal for item in self.items.all())
        self.total_amount = total
        self.save(update_fields=['total_amount'])
        return total


class PrescriptionItem(models.Model):
    """处方明细"""
    prescription = models.ForeignKey(
        Prescription, on_delete=models.CASCADE,
        verbose_name='处方', related_name='items'
    )
    drug = models.ForeignKey(
        Drug, on_delete=models.PROTECT,
        verbose_name='药品', related_name='prescription_items'
    )
    quantity = models.PositiveIntegerField('数量')
    unit_price = models.DecimalField('单价', max_digits=10, decimal_places=2)
    subtotal = models.DecimalField('小计', max_digits=10, decimal_places=2)
    dosage = models.CharField('用法用量', max_length=200, blank=True)
    frequency = models.CharField('频次', max_length=50, blank=True)
    days = models.PositiveIntegerField('天数', default=1)

    class Meta:
        db_table = 'prescription_item'
        verbose_name = '处方明细'
        verbose_name_plural = verbose_name

    def save(self, *args, **kwargs):
        self.subtotal = self.quantity * self.unit_price
        super().save(*args, **kwargs)


class ExamRequest(models.Model):
    """检查检验申请"""
    STATUS_CHOICES = [
        ('requested', '已申请'),
        ('paid', '已缴费'),
        ('executed', '已执行'),
        ('reported', '已出报告'),
        ('cancelled', '已取消'),
    ]

    request_no = models.CharField('申请单号', max_length=20, unique=True, db_index=True)
    visit = models.ForeignKey(
        Visit, on_delete=models.CASCADE,
        verbose_name='就诊记录', related_name='exam_requests'
    )
    exam_item = models.ForeignKey(
        ExamItem, on_delete=models.PROTECT,
        verbose_name='检查项目', related_name='requests'
    )
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='requested')
    price = models.DecimalField('价格', max_digits=10, decimal_places=2)
    clinical_diagnosis = models.TextField('临床诊断', blank=True)
    notes = models.TextField('备注', blank=True)
    result = models.TextField('检查结果', blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    executed_at = models.DateTimeField('执行时间', null=True, blank=True)
    reported_at = models.DateTimeField('报告时间', null=True, blank=True)

    class Meta:
        db_table = 'exam_request'
        verbose_name = '检查申请'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.request_no} - {self.exam_item.name}'

    @classmethod
    def generate_request_no(cls):
        """生成申请单号"""
        today = timezone.now().strftime('%Y%m%d')
        prefix = f'EX{today}'
        last = cls.objects.filter(
            request_no__startswith=prefix
        ).order_by('-request_no').first()

        if last:
            last_seq = int(last.request_no[-4:])
            new_seq = last_seq + 1
        else:
            new_seq = 1

        return f'{prefix}{new_seq:04d}'


class TreatmentRecord(models.Model):
    """治疗处置记录"""
    STATUS_CHOICES = [
        ('requested', '已申请'),
        ('paid', '已缴费'),
        ('executed', '已执行'),
        ('cancelled', '已取消'),
    ]

    record_no = models.CharField('记录号', max_length=20, unique=True, db_index=True)
    visit = models.ForeignKey(
        Visit, on_delete=models.CASCADE,
        verbose_name='就诊记录', related_name='treatments'
    )
    treatment_item = models.ForeignKey(
        TreatmentItem, on_delete=models.PROTECT,
        verbose_name='治疗项目', related_name='records'
    )
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='requested')
    price = models.DecimalField('价格', max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField('数量', default=1)
    notes = models.TextField('备注', blank=True)
    executor = models.CharField('执行人', max_length=50, blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    executed_at = models.DateTimeField('执行时间', null=True, blank=True)

    class Meta:
        db_table = 'treatment_record'
        verbose_name = '治疗记录'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.record_no} - {self.treatment_item.name}'

    @classmethod
    def generate_record_no(cls):
        """生成记录号"""
        today = timezone.now().strftime('%Y%m%d')
        prefix = f'TR{today}'
        last = cls.objects.filter(
            record_no__startswith=prefix
        ).order_by('-record_no').first()

        if last:
            last_seq = int(last.record_no[-4:])
            new_seq = last_seq + 1
        else:
            new_seq = 1

        return f'{prefix}{new_seq:04d}'
