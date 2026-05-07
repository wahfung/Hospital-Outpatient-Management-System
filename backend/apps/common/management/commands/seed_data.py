"""Seed initial data for the hospital system."""
import logging
from django.core.management.base import BaseCommand
from django.db import transaction
from apps.common.models import Department, ICD10Code, ExamItem, TreatmentItem, DiagnosisTemplate
from apps.pharmacy.models import DrugCategory, Drug
from apps.patients.models import Patient, Visit

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = '初始化演示数据'

    def handle(self, *args, **options):
        self.stdout.write('开始初始化数据...')

        with transaction.atomic():
            self.create_departments()
            self.create_icd_codes()
            self.create_exam_items()
            self.create_treatment_items()
            self.create_drug_categories()
            self.create_drugs()
            self.create_diagnosis_templates()
            self.create_demo_patients()

        self.stdout.write(self.style.SUCCESS('数据初始化完成！'))

    def create_departments(self):
        departments = [
            {'code': 'NEI', 'name': '内科', 'description': '呼吸、消化、心血管等内科疾病诊疗'},
            {'code': 'WAI', 'name': '外科', 'description': '普外科、骨科等外科疾病诊疗'},
            {'code': 'FU', 'name': '妇科', 'description': '妇科疾病诊疗'},
            {'code': 'ER', 'name': '儿科', 'description': '儿童疾病诊疗'},
            {'code': 'YAN', 'name': '眼科', 'description': '眼部疾病诊疗'},
            {'code': 'KOU', 'name': '口腔科', 'description': '口腔疾病诊疗'},
            {'code': 'PI', 'name': '皮肤科', 'description': '皮肤疾病诊疗'},
            {'code': 'ZHONG', 'name': '中医科', 'description': '中医诊疗'},
        ]
        for dept in departments:
            Department.objects.get_or_create(code=dept['code'], defaults=dept)
        self.stdout.write(f'  创建科室: {len(departments)}')

    def create_icd_codes(self):
        nei = Department.objects.filter(code='NEI').first()
        wai = Department.objects.filter(code='WAI').first()
        er = Department.objects.filter(code='ER').first()

        icd_codes = [
            {'code': 'J06.9', 'name': '急性上呼吸道感染', 'category': '呼吸系统', 'department': nei, 'is_common': True},
            {'code': 'J18.9', 'name': '肺炎', 'category': '呼吸系统', 'department': nei, 'is_common': True},
            {'code': 'J45', 'name': '支气管哮喘', 'category': '呼吸系统', 'department': nei, 'is_common': True},
            {'code': 'K29.7', 'name': '胃炎', 'category': '消化系统', 'department': nei, 'is_common': True},
            {'code': 'K59.0', 'name': '便秘', 'category': '消化系统', 'department': nei, 'is_common': True},
            {'code': 'I10', 'name': '原发性高血压', 'category': '循环系统', 'department': nei, 'is_common': True},
            {'code': 'E11', 'name': '2型糖尿病', 'category': '内分泌', 'department': nei, 'is_common': True},
            {'code': 'M54.5', 'name': '腰痛', 'category': '肌肉骨骼', 'department': wai, 'is_common': True},
            {'code': 'S93.4', 'name': '踝关节扭伤', 'category': '损伤', 'department': wai, 'is_common': True},
            {'code': 'J00', 'name': '急性鼻咽炎(普通感冒)', 'category': '呼吸系统', 'department': er, 'is_common': True},
            {'code': 'A09', 'name': '感染性腹泻', 'category': '消化系统', 'department': er, 'is_common': True},
            {'code': 'R50.9', 'name': '发热', 'category': '症状体征', 'department': nei, 'is_common': True},
            {'code': 'R05', 'name': '咳嗽', 'category': '症状体征', 'department': nei, 'is_common': True},
            {'code': 'R51', 'name': '头痛', 'category': '症状体征', 'department': nei, 'is_common': True},
            {'code': 'N39.0', 'name': '尿路感染', 'category': '泌尿系统', 'department': nei, 'is_common': True},
        ]
        for icd in icd_codes:
            ICD10Code.objects.get_or_create(code=icd['code'], defaults=icd)
        self.stdout.write(f'  创建ICD编码: {len(icd_codes)}')

    def create_exam_items(self):
        exam_items = [
            {'code': 'XCG', 'name': '血常规', 'category': 'laboratory', 'price': 25.00, 'unit': '次'},
            {'code': 'NCG', 'name': '尿常规', 'category': 'laboratory', 'price': 15.00, 'unit': '次'},
            {'code': 'GAN', 'name': '肝功能', 'category': 'laboratory', 'price': 80.00, 'unit': '次'},
            {'code': 'SHEN', 'name': '肾功能', 'category': 'laboratory', 'price': 60.00, 'unit': '次'},
            {'code': 'XUE', 'name': '血糖', 'category': 'laboratory', 'price': 10.00, 'unit': '次'},
            {'code': 'XZ', 'name': '血脂', 'category': 'laboratory', 'price': 50.00, 'unit': '次'},
            {'code': 'CRP', 'name': 'C反应蛋白', 'category': 'laboratory', 'price': 35.00, 'unit': '次'},
            {'code': 'XP', 'name': '胸部X线', 'category': 'imaging', 'price': 80.00, 'unit': '次'},
            {'code': 'CT', 'name': '胸部CT', 'category': 'imaging', 'price': 350.00, 'unit': '次'},
            {'code': 'FB', 'name': '腹部B超', 'category': 'ultrasound', 'price': 120.00, 'unit': '次'},
            {'code': 'XZB', 'name': '心脏B超', 'category': 'ultrasound', 'price': 180.00, 'unit': '次'},
            {'code': 'ECG', 'name': '心电图', 'category': 'ecg', 'price': 30.00, 'unit': '次'},
        ]
        for item in exam_items:
            ExamItem.objects.get_or_create(code=item['code'], defaults=item)
        self.stdout.write(f'  创建检查项目: {len(exam_items)}')

    def create_treatment_items(self):
        treatment_items = [
            {'code': 'SY', 'name': '静脉输液', 'price': 15.00, 'unit': '次'},
            {'code': 'JR', 'name': '肌肉注射', 'price': 5.00, 'unit': '次'},
            {'code': 'WH', 'name': '雾化吸入', 'price': 20.00, 'unit': '次'},
            {'code': 'HY', 'name': '换药', 'price': 25.00, 'unit': '次'},
            {'code': 'QC', 'name': '清创缝合', 'price': 80.00, 'unit': '次'},
            {'code': 'ZJ', 'name': '针灸治疗', 'price': 50.00, 'unit': '次'},
            {'code': 'TN', 'name': '推拿治疗', 'price': 60.00, 'unit': '次'},
            {'code': 'LX', 'name': '理疗', 'price': 40.00, 'unit': '次'},
        ]
        for item in treatment_items:
            TreatmentItem.objects.get_or_create(code=item['code'], defaults=item)
        self.stdout.write(f'  创建治疗项目: {len(treatment_items)}')

    def create_drug_categories(self):
        categories = [
            {'code': 'KSS', 'name': '抗生素'},
            {'code': 'JRY', 'name': '解热镇痛'},
            {'code': 'HXX', 'name': '呼吸系统'},
            {'code': 'XHX', 'name': '消化系统'},
            {'code': 'XXG', 'name': '心血管'},
            {'code': 'WS', 'name': '维生素'},
            {'code': 'ZCY', 'name': '中成药'},
            {'code': 'WYP', 'name': '外用药'},
        ]
        for cat in categories:
            DrugCategory.objects.get_or_create(code=cat['code'], defaults=cat)
        self.stdout.write(f'  创建药品分类: {len(categories)}')

    def create_drugs(self):
        kss = DrugCategory.objects.filter(code='KSS').first()
        jry = DrugCategory.objects.filter(code='JRY').first()
        hxx = DrugCategory.objects.filter(code='HXX').first()
        xhx = DrugCategory.objects.filter(code='XHX').first()
        xxg = DrugCategory.objects.filter(code='XXG').first()
        zcy = DrugCategory.objects.filter(code='ZCY').first()

        drugs = [
            {'code': 'D001', 'name': '阿莫西林胶囊', 'generic_name': '阿莫西林', 'specification': '0.5g*24粒', 'unit': '盒', 'price': 15.00, 'category': kss, 'manufacturer': '华北制药', 'stock': 200},
            {'code': 'D002', 'name': '头孢克肟分散片', 'generic_name': '头孢克肟', 'specification': '0.1g*6片', 'unit': '盒', 'price': 28.00, 'category': kss, 'manufacturer': '石药集团', 'stock': 150},
            {'code': 'D003', 'name': '阿奇霉素片', 'generic_name': '阿奇霉素', 'specification': '0.25g*6片', 'unit': '盒', 'price': 22.00, 'category': kss, 'manufacturer': '辉瑞制药', 'stock': 180},
            {'code': 'D004', 'name': '布洛芬缓释胶囊', 'generic_name': '布洛芬', 'specification': '0.3g*20粒', 'unit': '盒', 'price': 18.00, 'category': jry, 'manufacturer': '中美史克', 'stock': 250},
            {'code': 'D005', 'name': '对乙酰氨基酚片', 'generic_name': '对乙酰氨基酚', 'specification': '0.5g*12片', 'unit': '盒', 'price': 8.00, 'category': jry, 'manufacturer': '仁和药业', 'stock': 300},
            {'code': 'D006', 'name': '复方氨酚烷胺片', 'generic_name': '感冒灵', 'specification': '12片', 'unit': '盒', 'price': 12.00, 'category': jry, 'manufacturer': '白云山制药', 'stock': 200},
            {'code': 'D007', 'name': '氨溴索口服液', 'generic_name': '氨溴索', 'specification': '100ml', 'unit': '瓶', 'price': 25.00, 'category': hxx, 'manufacturer': '勃林格殷格翰', 'stock': 120},
            {'code': 'D008', 'name': '沙丁胺醇气雾剂', 'generic_name': '沙丁胺醇', 'specification': '100μg*200揿', 'unit': '支', 'price': 35.00, 'category': hxx, 'manufacturer': '葛兰素史克', 'stock': 80},
            {'code': 'D009', 'name': '奥美拉唑肠溶胶囊', 'generic_name': '奥美拉唑', 'specification': '20mg*14粒', 'unit': '盒', 'price': 32.00, 'category': xhx, 'manufacturer': '阿斯利康', 'stock': 150},
            {'code': 'D010', 'name': '蒙脱石散', 'generic_name': '蒙脱石', 'specification': '3g*10袋', 'unit': '盒', 'price': 28.00, 'category': xhx, 'manufacturer': '博福-益普生', 'stock': 100},
            {'code': 'D011', 'name': '双歧杆菌三联活菌胶囊', 'generic_name': '培菲康', 'specification': '0.21g*36粒', 'unit': '盒', 'price': 45.00, 'category': xhx, 'manufacturer': '上海信谊', 'stock': 90},
            {'code': 'D012', 'name': '硝苯地平缓释片', 'generic_name': '硝苯地平', 'specification': '30mg*7片', 'unit': '盒', 'price': 25.00, 'category': xxg, 'manufacturer': '拜耳医药', 'stock': 120},
            {'code': 'D013', 'name': '阿托伐他汀钙片', 'generic_name': '阿托伐他汀', 'specification': '20mg*7片', 'unit': '盒', 'price': 48.00, 'category': xxg, 'manufacturer': '辉瑞制药', 'stock': 100},
            {'code': 'D014', 'name': '连花清瘟胶囊', 'generic_name': '连花清瘟', 'specification': '0.35g*24粒', 'unit': '盒', 'price': 28.00, 'category': zcy, 'manufacturer': '以岭药业', 'stock': 200},
            {'code': 'D015', 'name': '藿香正气水', 'generic_name': '藿香正气', 'specification': '10ml*10支', 'unit': '盒', 'price': 15.00, 'category': zcy, 'manufacturer': '太极集团', 'stock': 150},
        ]
        for drug in drugs:
            Drug.objects.get_or_create(code=drug['code'], defaults=drug)
        self.stdout.write(f'  创建药品: {len(drugs)}')

    def create_diagnosis_templates(self):
        nei = Department.objects.filter(code='NEI').first()
        if not nei:
            return

        templates = [
            {
                'department': nei,
                'name': '上呼吸道感染',
                'chief_complaint': '发热、咳嗽、咽痛{天数}天',
                'present_illness': '患者{天数}天前无明显诱因出现发热，体温最高{体温}℃，伴咳嗽、咽痛，无畏寒、寒战，无胸闷、气促，无腹痛、腹泻。',
                'physical_exam': 'T:{体温}℃ P:{脉搏}次/分 R:{呼吸}次/分 BP:{血压}mmHg\n神志清楚，咽部充血，扁桃体无肿大，双肺呼吸音清。',
                'diagnosis': '急性上呼吸道感染'
            },
            {
                'department': nei,
                'name': '急性胃肠炎',
                'chief_complaint': '腹痛、腹泻{天数}天',
                'present_illness': '患者{天数}天前进食不洁食物后出现腹痛、腹泻，大便呈水样便，每日{次数}次，伴恶心、呕吐。',
                'physical_exam': 'T:{体温}℃ P:{脉搏}次/分\n腹软，脐周轻压痛，无反跳痛，肠鸣音活跃。',
                'diagnosis': '急性胃肠炎'
            },
        ]

        for tpl in templates:
            obj, created = DiagnosisTemplate.objects.get_or_create(
                department=tpl['department'],
                name=tpl['name'],
                defaults=tpl
            )
            if created:
                icd = ICD10Code.objects.filter(name__icontains=tpl['name'][:4]).first()
                if icd:
                    obj.icd_codes.add(icd)

        self.stdout.write(f'  创建诊断模板: {len(templates)}')

    def create_demo_patients(self):
        demo_patients = [
            {'medical_record_no': 'MR202501010001', 'name': '张三', 'gender': 'M', 'age': 35, 'phone': '13800138001'},
            {'medical_record_no': 'MR202501010002', 'name': '李四', 'gender': 'F', 'age': 28, 'phone': '13800138002'},
            {'medical_record_no': 'MR202501010003', 'name': '王五', 'gender': 'M', 'age': 45, 'phone': '13800138003'},
            {'medical_record_no': 'MR202501010004', 'name': '赵六', 'gender': 'F', 'age': 52, 'phone': '13800138004'},
            {'medical_record_no': 'MR202501010005', 'name': '孙七', 'gender': 'M', 'age': 8, 'phone': '13800138005'},
        ]
        for pt in demo_patients:
            Patient.objects.get_or_create(medical_record_no=pt['medical_record_no'], defaults=pt)
        self.stdout.write(f'  创建演示患者: {len(demo_patients)}')
