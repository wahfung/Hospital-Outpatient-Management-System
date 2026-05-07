"""Billing models."""
from django.db import models
from django.utils import timezone
from apps.patients.models import Visit


class Bill(models.Model):
    """账单"""
    STATUS_CHOICES = [
        ('pending', '待支付'),
        ('paid', '已支付'),
        ('refunded', '已退款'),
    ]
    PAYMENT_METHOD_CHOICES = [
        ('cash', '现金'),
        ('wechat', '微信'),
        ('alipay', '支付宝'),
        ('card', '银行卡'),
        ('insurance', '医保'),
    ]

    bill_no = models.CharField('账单号', max_length=20, unique=True, db_index=True)
    visit = models.ForeignKey(
        Visit, on_delete=models.CASCADE,
        verbose_name='就诊记录', related_name='bills'
    )
    total_amount = models.DecimalField('总金额', max_digits=10, decimal_places=2, default=0)
    paid_amount = models.DecimalField('实付金额', max_digits=10, decimal_places=2, default=0)
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='pending')
    payment_method = models.CharField(
        '支付方式', max_length=20, choices=PAYMENT_METHOD_CHOICES, blank=True
    )
    paid_at = models.DateTimeField('支付时间', null=True, blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'bill'
        verbose_name = '账单'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return self.bill_no

    @classmethod
    def generate_bill_no(cls):
        today = timezone.now().strftime('%Y%m%d')
        prefix = f'BL{today}'
        last = cls.objects.filter(bill_no__startswith=prefix).order_by('-bill_no').first()
        new_seq = (int(last.bill_no[-4:]) + 1) if last else 1
        return f'{prefix}{new_seq:04d}'


class BillItem(models.Model):
    """账单明细"""
    ITEM_TYPE_CHOICES = [
        ('drug', '药品'),
        ('exam', '检查'),
        ('treatment', '治疗'),
        ('other', '其他'),
    ]

    bill = models.ForeignKey(Bill, on_delete=models.CASCADE, verbose_name='账单', related_name='items')
    item_type = models.CharField('项目类型', max_length=20, choices=ITEM_TYPE_CHOICES)
    item_name = models.CharField('项目名称', max_length=200)
    quantity = models.PositiveIntegerField('数量', default=1)
    unit_price = models.DecimalField('单价', max_digits=10, decimal_places=2)
    subtotal = models.DecimalField('小计', max_digits=10, decimal_places=2)
    reference_id = models.PositiveIntegerField('关联ID', null=True, blank=True)
    reference_no = models.CharField('关联单号', max_length=50, blank=True)

    class Meta:
        db_table = 'bill_item'
        verbose_name = '账单明细'
        verbose_name_plural = verbose_name

    def save(self, *args, **kwargs):
        self.subtotal = self.quantity * self.unit_price
        super().save(*args, **kwargs)


class DailyReport(models.Model):
    """日结报表"""
    report_date = models.DateField('报表日期', unique=True)
    total_visits = models.PositiveIntegerField('总就诊人次', default=0)
    total_amount = models.DecimalField('总金额', max_digits=12, decimal_places=2, default=0)
    cash_amount = models.DecimalField('现金收入', max_digits=12, decimal_places=2, default=0)
    wechat_amount = models.DecimalField('微信收入', max_digits=12, decimal_places=2, default=0)
    alipay_amount = models.DecimalField('支付宝收入', max_digits=12, decimal_places=2, default=0)
    card_amount = models.DecimalField('银行卡收入', max_digits=12, decimal_places=2, default=0)
    insurance_amount = models.DecimalField('医保收入', max_digits=12, decimal_places=2, default=0)
    drug_amount = models.DecimalField('药品收入', max_digits=12, decimal_places=2, default=0)
    exam_amount = models.DecimalField('检查收入', max_digits=12, decimal_places=2, default=0)
    treatment_amount = models.DecimalField('治疗收入', max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'daily_report'
        verbose_name = '日结报表'
        verbose_name_plural = verbose_name
        ordering = ['-report_date']
