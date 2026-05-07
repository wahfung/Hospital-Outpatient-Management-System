"""Common models for dictionary data."""
from django.db import models


class Department(models.Model):
    """科室"""
    name = models.CharField('科室名称', max_length=50, unique=True)
    code = models.CharField('科室编码', max_length=20, unique=True)
    description = models.TextField('描述', blank=True)
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'department'
        verbose_name = '科室'
        verbose_name_plural = verbose_name
        ordering = ['code']

    def __str__(self):
        return self.name


class ICD10Code(models.Model):
    """ICD-10诊断编码"""
    code = models.CharField('ICD编码', max_length=20, unique=True, db_index=True)
    name = models.CharField('诊断名称', max_length=200, db_index=True)
    category = models.CharField('类别', max_length=100, blank=True)
    department = models.ForeignKey(
        Department, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name='常用科室', related_name='icd_codes'
    )
    is_common = models.BooleanField('是否常用', default=False)

    class Meta:
        db_table = 'icd10_code'
        verbose_name = 'ICD-10编码'
        verbose_name_plural = verbose_name
        ordering = ['code']

    def __str__(self):
        return f'{self.code} - {self.name}'


class ExamItem(models.Model):
    """检查检验项目"""
    CATEGORY_CHOICES = [
        ('laboratory', '检验'),
        ('imaging', '影像'),
        ('ultrasound', '超声'),
        ('ecg', '心电'),
        ('other', '其他'),
    ]

    code = models.CharField('项目编码', max_length=20, unique=True)
    name = models.CharField('项目名称', max_length=100)
    category = models.CharField('类别', max_length=20, choices=CATEGORY_CHOICES)
    price = models.DecimalField('价格', max_digits=10, decimal_places=2)
    unit = models.CharField('单位', max_length=20, default='次')
    description = models.TextField('说明', blank=True)
    is_active = models.BooleanField('是否启用', default=True)

    class Meta:
        db_table = 'exam_item'
        verbose_name = '检查项目'
        verbose_name_plural = verbose_name
        ordering = ['category', 'code']

    def __str__(self):
        return f'{self.name} ({self.price}元)'


class TreatmentItem(models.Model):
    """治疗项目"""
    code = models.CharField('项目编码', max_length=20, unique=True)
    name = models.CharField('项目名称', max_length=100)
    price = models.DecimalField('价格', max_digits=10, decimal_places=2)
    unit = models.CharField('单位', max_length=20, default='次')
    description = models.TextField('说明', blank=True)
    is_active = models.BooleanField('是否启用', default=True)

    class Meta:
        db_table = 'treatment_item'
        verbose_name = '治疗项目'
        verbose_name_plural = verbose_name
        ordering = ['code']

    def __str__(self):
        return f'{self.name} ({self.price}元)'


class DiagnosisTemplate(models.Model):
    """诊断模板"""
    department = models.ForeignKey(
        Department, on_delete=models.CASCADE,
        verbose_name='科室', related_name='diagnosis_templates'
    )
    name = models.CharField('模板名称', max_length=100)
    chief_complaint = models.TextField('主诉模板', blank=True)
    present_illness = models.TextField('现病史模板', blank=True)
    physical_exam = models.TextField('体格检查模板', blank=True)
    diagnosis = models.TextField('诊断模板', blank=True)
    icd_codes = models.ManyToManyField(ICD10Code, blank=True, verbose_name='关联诊断')
    is_active = models.BooleanField('是否启用', default=True)

    class Meta:
        db_table = 'diagnosis_template'
        verbose_name = '诊断模板'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f'{self.department.name} - {self.name}'
