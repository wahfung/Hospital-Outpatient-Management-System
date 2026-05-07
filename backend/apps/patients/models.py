"""Patient models."""
from django.db import models
from django.utils import timezone
from apps.common.models import Department


class Patient(models.Model):
    """患者基本信息"""
    GENDER_CHOICES = [
        ('M', '男'),
        ('F', '女'),
    ]

    medical_record_no = models.CharField('病历号', max_length=20, unique=True, db_index=True)
    name = models.CharField('姓名', max_length=50, db_index=True)
    gender = models.CharField('性别', max_length=1, choices=GENDER_CHOICES)
    age = models.PositiveIntegerField('年龄')
    phone = models.CharField('联系电话', max_length=20)
    id_card = models.CharField('身份证号', max_length=18, blank=True)
    address = models.CharField('地址', max_length=200, blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'patient'
        verbose_name = '患者'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} ({self.medical_record_no})'

    @classmethod
    def generate_medical_record_no(cls):
        """生成病历号: 日期 + 4位序列号"""
        today = timezone.now().strftime('%Y%m%d')
        prefix = f'MR{today}'
        last_patient = cls.objects.filter(
            medical_record_no__startswith=prefix
        ).order_by('-medical_record_no').first()

        if last_patient:
            last_seq = int(last_patient.medical_record_no[-4:])
            new_seq = last_seq + 1
        else:
            new_seq = 1

        return f'{prefix}{new_seq:04d}'


class Visit(models.Model):
    """就诊记录"""
    STATUS_CHOICES = [
        ('waiting', '待诊'),
        ('in_progress', '诊中'),
        ('completed', '已诊'),
        ('cancelled', '已取消'),
    ]

    visit_no = models.CharField('就诊号', max_length=20, unique=True, db_index=True)
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE,
        verbose_name='患者', related_name='visits'
    )
    department = models.ForeignKey(
        Department, on_delete=models.SET_NULL, null=True,
        verbose_name='就诊科室', related_name='visits'
    )
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='waiting')
    queue_number = models.PositiveIntegerField('排队号', default=0)
    visit_date = models.DateField('就诊日期', default=timezone.localdate)
    registered_at = models.DateTimeField('挂号时间', auto_now_add=True)
    called_at = models.DateTimeField('叫号时间', null=True, blank=True)
    completed_at = models.DateTimeField('完成时间', null=True, blank=True)

    class Meta:
        db_table = 'visit'
        verbose_name = '就诊记录'
        verbose_name_plural = verbose_name
        ordering = ['queue_number']

    def __str__(self):
        return f'{self.visit_no} - {self.patient.name}'

    @classmethod
    def generate_visit_no(cls):
        """生成就诊号: 日期 + 4位序列号"""
        today = timezone.now().strftime('%Y%m%d')
        prefix = f'V{today}'
        last_visit = cls.objects.filter(
            visit_no__startswith=prefix
        ).order_by('-visit_no').first()

        if last_visit:
            last_seq = int(last_visit.visit_no[-4:])
            new_seq = last_seq + 1
        else:
            new_seq = 1

        return f'{prefix}{new_seq:04d}'

    @classmethod
    def get_next_queue_number(cls, department_id=None):
        """获取下一个排队号"""
        today = timezone.now().date()
        queryset = cls.objects.filter(visit_date=today)
        if department_id:
            queryset = queryset.filter(department_id=department_id)
        last = queryset.order_by('-queue_number').first()
        return (last.queue_number + 1) if last else 1
