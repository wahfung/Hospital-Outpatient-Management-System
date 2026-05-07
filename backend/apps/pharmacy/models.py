"""Pharmacy models."""
from django.db import models
from django.utils import timezone


class DrugCategory(models.Model):
    """药品分类"""
    name = models.CharField('分类名称', max_length=50, unique=True)
    code = models.CharField('分类编码', max_length=20, unique=True)

    class Meta:
        db_table = 'drug_category'
        verbose_name = '药品分类'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.name


class Drug(models.Model):
    """药品"""
    code = models.CharField('药品编码', max_length=20, unique=True, db_index=True)
    name = models.CharField('药品名称', max_length=100, db_index=True)
    generic_name = models.CharField('通用名', max_length=100, blank=True)
    specification = models.CharField('规格', max_length=100)
    unit = models.CharField('单位', max_length=20)
    price = models.DecimalField('单价', max_digits=10, decimal_places=2)
    category = models.ForeignKey(
        DrugCategory, on_delete=models.SET_NULL, null=True,
        verbose_name='分类', related_name='drugs'
    )
    manufacturer = models.CharField('生产厂家', max_length=200, blank=True)
    stock = models.PositiveIntegerField('库存', default=0)
    stock_lower_limit = models.PositiveIntegerField('库存下限', default=10)
    stock_upper_limit = models.PositiveIntegerField('库存上限', default=1000)
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'drug'
        verbose_name = '药品'
        verbose_name_plural = verbose_name
        ordering = ['code']

    def __str__(self):
        return f'{self.name} ({self.specification})'

    @property
    def stock_status(self):
        """库存状态"""
        if self.stock <= self.stock_lower_limit:
            return 'low'
        elif self.stock >= self.stock_upper_limit:
            return 'high'
        return 'normal'


class StockLog(models.Model):
    """库存变动记录"""
    TYPE_CHOICES = [
        ('in', '入库'),
        ('out', '出库'),
        ('adjust', '盘点调整'),
        ('dispense', '发药出库'),
    ]

    drug = models.ForeignKey(
        Drug, on_delete=models.CASCADE,
        verbose_name='药品', related_name='stock_logs'
    )
    type = models.CharField('变动类型', max_length=20, choices=TYPE_CHOICES)
    quantity = models.IntegerField('变动数量')
    before_stock = models.PositiveIntegerField('变动前库存')
    after_stock = models.PositiveIntegerField('变动后库存')
    reference_no = models.CharField('关联单号', max_length=50, blank=True)
    notes = models.TextField('备注', blank=True)
    operator = models.CharField('操作人', max_length=50, blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'stock_log'
        verbose_name = '库存记录'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.drug.name} {self.get_type_display()} {self.quantity}'
