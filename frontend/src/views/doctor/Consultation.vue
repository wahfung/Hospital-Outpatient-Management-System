<template>
  <div class="page-container">
    <div class="page-header">
      <div class="patient-header">
        <el-button :icon="ArrowLeft" @click="goBack">返回</el-button>
        <div class="patient-brief" v-if="visit">
          <span class="patient-name">{{ visit.patient_name }}</span>
          <el-tag>{{ visit.patient_gender }}</el-tag>
          <span>{{ visit.patient_age }}岁</span>
          <span class="record-no">病历号: {{ visit.medical_record_no }}</span>
        </div>
      </div>
      <el-button type="success" @click="completeVisit" :loading="completing">完成就诊</el-button>
    </div>

    <el-tabs v-model="activeTab" class="consultation-tabs">
      <el-tab-pane label="病历" name="record">
        <div class="card-box">
          <el-form :model="medicalRecord" label-width="100px">
            <el-row :gutter="20">
              <el-col :span="12">
                <el-form-item label="诊断模板">
                  <el-select v-model="selectedTemplate" placeholder="选择常用模板" style="width: 100%" @change="applyTemplate" clearable>
                    <el-option v-for="tpl in templates" :key="tpl.id" :label="tpl.name" :value="tpl.id" />
                  </el-select>
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="ICD-10诊断">
                  <el-select v-model="medicalRecord.icd_codes" multiple placeholder="搜索或选择诊断" style="width: 100%" filterable remote :remote-method="searchICD">
                    <el-option v-for="icd in icdOptions" :key="icd.id" :label="`${icd.code} - ${icd.name}`" :value="icd.id" />
                  </el-select>
                </el-form-item>
              </el-col>
            </el-row>

            <el-form-item label="主诉">
              <el-input v-model="medicalRecord.chief_complaint" type="textarea" :rows="2" placeholder="请输入主诉" />
            </el-form-item>

            <el-form-item label="现病史">
              <el-input v-model="medicalRecord.present_illness" type="textarea" :rows="3" placeholder="请输入现病史" />
            </el-form-item>

            <el-form-item label="体格检查">
              <el-input v-model="medicalRecord.physical_exam" type="textarea" :rows="3" placeholder="请输入体格检查结果" />
            </el-form-item>

            <el-form-item label="初步诊断">
              <el-input v-model="medicalRecord.diagnosis" type="textarea" :rows="2" placeholder="请输入诊断" />
            </el-form-item>

            <el-form-item>
              <el-button type="primary" @click="saveRecord" :loading="savingRecord">保存病历</el-button>
            </el-form-item>
          </el-form>
        </div>
      </el-tab-pane>

      <el-tab-pane label="处方" name="prescription">
        <div class="card-box">
          <div class="section-title">
            开具处方
            <el-button type="primary" size="small" @click="showDrugSelector = true">
              <el-icon><Plus /></el-icon>
              添加药品
            </el-button>
          </div>

          <el-table :data="prescriptionItems" stripe>
            <el-table-column prop="drug_name" label="药品名称" />
            <el-table-column prop="drug_spec" label="规格" width="120" />
            <el-table-column prop="stock" label="库存" width="80">
              <template #default="{ row }">
                <el-tag :type="row.stock < 10 ? 'danger' : 'success'" size="small">{{ row.stock }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="quantity" label="数量" width="160">
              <template #default="{ row, $index }">
                <el-input-number v-model="row.quantity" :min="1" :max="row.stock" size="small" style="width: 130px" @change="updateSubtotal($index)" />
              </template>
            </el-table-column>
            <el-table-column prop="unit_price" label="单价" width="80">
              <template #default="{ row }">¥{{ row.unit_price }}</template>
            </el-table-column>
            <el-table-column prop="subtotal" label="小计" width="80">
              <template #default="{ row }">¥{{ row.subtotal?.toFixed(2) }}</template>
            </el-table-column>
            <el-table-column label="用法" width="200">
              <template #default="{ row }">
                <el-input v-model="row.dosage" placeholder="用法用量" size="small" />
              </template>
            </el-table-column>
            <el-table-column label="操作" width="60">
              <template #default="{ $index }">
                <el-button type="danger" link size="small" @click="removeItem($index)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>

          <div class="prescription-footer" v-if="prescriptionItems.length > 0">
            <div class="total">合计：<span class="amount">¥{{ prescriptionTotal.toFixed(2) }}</span></div>
            <div class="actions">
              <el-button type="primary" @click="submitPrescription" :loading="submittingRx">提交处方</el-button>
              <el-button @click="showPrintPreview = true" v-if="currentPrescription">打印处方</el-button>
            </div>
          </div>

          <el-divider v-if="prescriptions.length > 0" />
          <div v-if="prescriptions.length > 0">
            <div class="section-title">已开处方</div>
            <el-table :data="prescriptions" stripe>
              <el-table-column prop="prescription_no" label="处方号" width="160" />
              <el-table-column label="药品" min-width="200">
                <template #default="{ row }">
                  {{ row.items.map((i: any) => i.drug_name).join(', ') }}
                </template>
              </el-table-column>
              <el-table-column prop="total_amount" label="金额" width="100">
                <template #default="{ row }">¥{{ row.total_amount }}</template>
              </el-table-column>
              <el-table-column prop="status_display" label="状态" width="80" />
              <el-table-column label="操作" width="80">
                <template #default="{ row }">
                  <el-button type="primary" link size="small" @click="printPrescription(row)">打印</el-button>
                </template>
              </el-table-column>
            </el-table>
          </div>
        </div>
      </el-tab-pane>

      <el-tab-pane label="检查" name="exam">
        <div class="card-box">
          <div class="section-title">
            检查申请
            <el-button type="primary" size="small" @click="showExamSelector = true">
              <el-icon><Plus /></el-icon>
              添加检查
            </el-button>
          </div>

          <el-table :data="examRequests" stripe>
            <el-table-column prop="request_no" label="申请单号" width="160" />
            <el-table-column prop="exam_item_name" label="检查项目" />
            <el-table-column prop="exam_item_category" label="类别" width="80" />
            <el-table-column prop="price" label="价格" width="80">
              <template #default="{ row }">¥{{ row.price }}</template>
            </el-table-column>
            <el-table-column prop="status_display" label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="getExamStatusType(row.status)" size="small">{{ row.status_display }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="result" label="结果" min-width="150">
              <template #default="{ row }">
                {{ row.result || '-' }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="120">
              <template #default="{ row }">
                <el-button v-if="row.status === 'requested' || row.status === 'paid'" type="primary" link size="small" @click="executeExam(row)">
                  执行
                </el-button>
                <el-button v-if="row.status === 'executed'" type="success" link size="small" @click="showReportDialog(row)">
                  出报告
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-tab-pane>

      <el-tab-pane label="治疗" name="treatment">
        <div class="card-box">
          <div class="section-title">
            治疗处置
            <el-button type="primary" size="small" @click="showTreatmentSelector = true">
              <el-icon><Plus /></el-icon>
              添加治疗
            </el-button>
          </div>

          <el-table :data="treatments" stripe>
            <el-table-column prop="record_no" label="记录号" width="160" />
            <el-table-column prop="treatment_item_name" label="治疗项目" />
            <el-table-column prop="quantity" label="数量" width="60" />
            <el-table-column prop="price" label="价格" width="80">
              <template #default="{ row }">¥{{ row.price }}</template>
            </el-table-column>
            <el-table-column prop="status_display" label="状态" width="80">
              <template #default="{ row }">
                <el-tag :type="row.status === 'executed' ? 'success' : 'warning'" size="small">{{ row.status_display }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="executor" label="执行人" width="100" />
          </el-table>
        </div>
      </el-tab-pane>
    </el-tabs>

    <!-- 药品选择器 -->
    <el-dialog v-model="showDrugSelector" title="选择药品" width="700px">
      <el-input v-model="drugSearch" placeholder="搜索药品" style="margin-bottom: 16px" @input="searchDrugs">
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>
      <el-table :data="drugList" max-height="400px" @row-click="addDrug">
        <el-table-column prop="name" label="药品名称" />
        <el-table-column prop="specification" label="规格" width="120" />
        <el-table-column prop="price" label="单价" width="80">
          <template #default="{ row }">¥{{ row.price }}</template>
        </el-table-column>
        <el-table-column prop="stock" label="库存" width="80">
          <template #default="{ row }">
            <el-tag :type="row.stock < 10 ? 'danger' : 'success'" size="small">{{ row.stock }}</el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>

    <!-- 检查选择器 -->
    <el-dialog v-model="showExamSelector" title="选择检查项目" width="600px">
      <el-table :data="examItems" max-height="400px" @row-click="addExam">
        <el-table-column prop="name" label="项目名称" />
        <el-table-column prop="category_display" label="类别" width="80" />
        <el-table-column prop="price" label="价格" width="80">
          <template #default="{ row }">¥{{ row.price }}</template>
        </el-table-column>
      </el-table>
    </el-dialog>

    <!-- 治疗选择器 -->
    <el-dialog v-model="showTreatmentSelector" title="选择治疗项目" width="500px">
      <el-table :data="treatmentItems" max-height="400px" @row-click="addTreatment">
        <el-table-column prop="name" label="项目名称" />
        <el-table-column prop="price" label="价格" width="80">
          <template #default="{ row }">¥{{ row.price }}</template>
        </el-table-column>
      </el-table>
    </el-dialog>

    <!-- 出报告对话框 -->
    <el-dialog v-model="showReportDialogVisible" title="填写检查报告" width="500px">
      <el-form v-if="currentExamRequest" label-width="100px">
        <el-form-item label="检查项目">
          <span>{{ currentExamRequest.exam_item_name }}</span>
        </el-form-item>
        <el-form-item label="检查结果">
          <el-input v-model="examResult" type="textarea" :rows="4" placeholder="请输入检查结果" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showReportDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitReport" :loading="submittingReport">确认出报告</el-button>
      </template>
    </el-dialog>

    <!-- 处方打印预览 -->
    <el-dialog v-model="showPrintPreview" title="处方打印预览" width="800px">
      <div id="prescription-print" class="print-area" v-if="printData">
        <div class="print-header">
          <div class="header-left">
            <div class="print-title">门诊处方笺</div>
            <div class="print-subtitle">处方号: {{ printData.prescription_no }}</div>
          </div>
          <div class="barcode-container">
            <svg id="prescription-barcode"></svg>
          </div>
        </div>
        <div class="print-info">
          <div class="info-row"><span class="info-label">患者姓名:</span><span>{{ printData.patient_name }}</span></div>
          <div class="info-row"><span class="info-label">性别/年龄:</span><span>{{ printData.patient_gender }} / {{ printData.patient_age }}岁</span></div>
          <div class="info-row"><span class="info-label">开具时间:</span><span>{{ printData.created_at }}</span></div>
        </div>
        <table class="print-table">
          <thead>
            <tr><th>药品名称</th><th>规格</th><th>数量</th><th>用法</th></tr>
          </thead>
          <tbody>
            <tr v-for="item in printData.items" :key="item.id">
              <td>{{ item.drug_name }}</td>
              <td>{{ item.drug_spec }}</td>
              <td>{{ item.quantity }}{{ item.drug_unit }}</td>
              <td>{{ item.dosage }}</td>
            </tr>
          </tbody>
        </table>
        <div class="print-total">合计金额: ¥{{ printData.total_amount }}</div>
      </div>
      <template #footer>
        <el-button @click="showPrintPreview = false">关闭</el-button>
        <el-button type="primary" @click="doPrint">打印</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import { visitApi, doctorApi, commonApi, pharmacyApi } from '@/api'
import { generateBarcode, printElement } from '@/utils/print'

const route = useRoute()
const router = useRouter()
const visitId = computed(() => Number(route.params.visitId))

const visit = ref<any>(null)
const activeTab = ref('record')
const completing = ref(false)

// 病历
const medicalRecord = ref({
  chief_complaint: '',
  present_illness: '',
  physical_exam: '',
  diagnosis: '',
  icd_codes: [] as number[]
})
const templates = ref<any[]>([])
const selectedTemplate = ref<number | null>(null)
const icdOptions = ref<any[]>([])
const savingRecord = ref(false)

// 处方
const prescriptionItems = ref<any[]>([])
const prescriptions = ref<any[]>([])
const currentPrescription = ref<any>(null)
const showDrugSelector = ref(false)
const drugSearch = ref('')
const drugList = ref<any[]>([])
const submittingRx = ref(false)
const showPrintPreview = ref(false)
const printData = ref<any>(null)

// 检查
const examRequests = ref<any[]>([])
const showExamSelector = ref(false)
const examItems = ref<any[]>([])
const showReportDialogVisible = ref(false)
const currentExamRequest = ref<any>(null)
const examResult = ref('')
const submittingReport = ref(false)

// 治疗
const treatments = ref<any[]>([])
const showTreatmentSelector = ref(false)
const treatmentItems = ref<any[]>([])

const prescriptionTotal = computed(() => {
  return prescriptionItems.value.reduce((sum, item) => sum + (item.subtotal || 0), 0)
})

const goBack = () => router.push('/doctor')

const loadVisit = async () => {
  const res = await visitApi.getById(visitId.value) as any
  visit.value = res
}

const loadMedicalRecord = async () => {
  const res = await doctorApi.getMedicalRecord(visitId.value) as any
  if (res) {
    medicalRecord.value = {
      chief_complaint: res.chief_complaint || '',
      present_illness: res.present_illness || '',
      physical_exam: res.physical_exam || '',
      diagnosis: res.diagnosis || '',
      icd_codes: res.icd_codes || []
    }
    if (res.icd_codes_detail) {
      icdOptions.value = res.icd_codes_detail
    }
  }
}

const loadTemplates = async () => {
  const res = await commonApi.diagnosisTemplates() as any[]
  templates.value = res || []
}

const applyTemplate = () => {
  const tpl = templates.value.find(t => t.id === selectedTemplate.value)
  if (tpl) {
    medicalRecord.value.chief_complaint = tpl.chief_complaint
    medicalRecord.value.present_illness = tpl.present_illness
    medicalRecord.value.physical_exam = tpl.physical_exam
    medicalRecord.value.diagnosis = tpl.diagnosis
    if (tpl.icd_codes) {
      medicalRecord.value.icd_codes = tpl.icd_codes
      icdOptions.value = tpl.icd_codes_detail || []
    }
  }
}

const searchICD = async (query: string) => {
  if (!query) {
    const res = await commonApi.icd10Common() as any[]
    icdOptions.value = res || []
  } else {
    const res = await commonApi.icd10({ search: query }) as any
    icdOptions.value = res.results || res || []
  }
}

const saveRecord = async () => {
  savingRecord.value = true
  try {
    await doctorApi.saveMedicalRecord({
      visit_id: visitId.value,
      ...medicalRecord.value
    })
    ElMessage.success('病历保存成功')
  } finally {
    savingRecord.value = false
  }
}

const loadPrescriptions = async () => {
  const res = await doctorApi.getPrescriptions(visitId.value) as any[]
  prescriptions.value = res || []
}

const searchDrugs = async () => {
  const res = await pharmacyApi.drugs({ search: drugSearch.value }) as any
  drugList.value = res.results || res || []
}

const addDrug = (drug: any) => {
  if (prescriptionItems.value.find(i => i.drug === drug.id)) {
    ElMessage.warning('该药品已添加')
    return
  }
  prescriptionItems.value.push({
    drug: drug.id,
    drug_name: drug.name,
    drug_spec: drug.specification,
    drug_unit: drug.unit,
    stock: drug.stock,
    quantity: 1,
    unit_price: parseFloat(drug.price),
    subtotal: parseFloat(drug.price),
    dosage: '',
    frequency: '',
    days: 1
  })
  showDrugSelector.value = false
}

const updateSubtotal = (index: number) => {
  const item = prescriptionItems.value[index]
  item.subtotal = item.quantity * item.unit_price
}

const removeItem = (index: number) => {
  prescriptionItems.value.splice(index, 1)
}

const submitPrescription = async () => {
  if (prescriptionItems.value.length === 0) {
    ElMessage.warning('请添加药品')
    return
  }
  submittingRx.value = true
  try {
    const res = await doctorApi.createPrescription({
      visit_id: visitId.value,
      items: prescriptionItems.value.map(item => ({
        drug_id: item.drug,
        quantity: item.quantity,
        dosage: item.dosage,
        frequency: item.frequency,
        days: item.days
      }))
    }) as any
    if (res.success) {
      ElMessage.success('处方提交成功')
      currentPrescription.value = res.data
      prescriptionItems.value = []
      loadPrescriptions()
    }
  } finally {
    submittingRx.value = false
  }
}

const printPrescription = async (rx: any) => {
  const res = await doctorApi.getPrescriptionPrint(rx.id) as any
  printData.value = res
  showPrintPreview.value = true
  await nextTick()
  generateBarcode('prescription-barcode', res.barcode)
}

const doPrint = () => {
  printElement('prescription-print')
}

const loadExamRequests = async () => {
  const res = await doctorApi.getExamRequests(visitId.value) as any[]
  examRequests.value = res || []
}

const loadExamItems = async () => {
  const res = await commonApi.examItems() as any[]
  examItems.value = res || []
}

const addExam = async (item: any) => {
  const res = await doctorApi.createExamRequest({
    visit_id: visitId.value,
    exam_item_id: item.id,
    clinical_diagnosis: medicalRecord.value.diagnosis
  }) as any
  if (res.success) {
    ElMessage.success('检查申请成功')
    loadExamRequests()
  }
  showExamSelector.value = false
}

const getExamStatusType = (status: string) => {
  const map: Record<string, string> = {
    requested: 'warning',
    paid: 'info',
    executed: 'primary',
    reported: 'success'
  }
  return map[status] || 'info'
}

const executeExam = async (row: any) => {
  const res = await doctorApi.executeExam(row.id) as any
  if (res.success) {
    ElMessage.success('检查执行成功')
    loadExamRequests()
  }
}

const showReportDialog = (row: any) => {
  currentExamRequest.value = row
  examResult.value = ''
  showReportDialogVisible.value = true
}

const submitReport = async () => {
  if (!examResult.value.trim()) {
    ElMessage.warning('请输入检查结果')
    return
  }
  submittingReport.value = true
  try {
    const res = await doctorApi.reportExam(currentExamRequest.value.id, examResult.value) as any
    if (res.success) {
      ElMessage.success('报告已出')
      showReportDialogVisible.value = false
      loadExamRequests()
    }
  } finally {
    submittingReport.value = false
  }
}

const loadTreatments = async () => {
  const res = await doctorApi.getTreatments(visitId.value) as any[]
  treatments.value = res || []
}

const loadTreatmentItems = async () => {
  const res = await commonApi.treatmentItems() as any[]
  treatmentItems.value = res || []
}

const addTreatment = async (item: any) => {
  const res = await doctorApi.createTreatment({
    visit_id: visitId.value,
    treatment_item_id: item.id
  }) as any
  if (res.success) {
    ElMessage.success('治疗项目添加成功')
    loadTreatments()
  }
  showTreatmentSelector.value = false
}

const completeVisit = async () => {
  completing.value = true
  try {
    const res = await visitApi.complete(visitId.value) as any
    if (res.success) {
      ElMessage.success('就诊完成')
      router.push('/doctor')
    }
  } finally {
    completing.value = false
  }
}

onMounted(() => {
  loadVisit()
  loadMedicalRecord()
  loadTemplates()
  loadPrescriptions()
  loadExamRequests()
  loadExamItems()
  loadTreatments()
  loadTreatmentItems()
  searchICD('')
  searchDrugs()
})

watch(showPrintPreview, async (val) => {
  if (val && printData.value) {
    await nextTick()
    generateBarcode('prescription-barcode', printData.value.barcode)
  }
})
</script>

<style scoped>
.patient-header {
  display: flex;
  align-items: center;
  gap: 20px;
}

.patient-brief {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 15px;
}

.patient-name {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}

.record-no {
  color: #909399;
  font-size: 13px;
}

.consultation-tabs {
  margin-top: 10px;
}

.prescription-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #ebeef5;
}

.total {
  font-size: 16px;
}

.amount {
  font-size: 24px;
  font-weight: 700;
  color: #f56c6c;
}

.actions {
  display: flex;
  gap: 12px;
}

.print-area {
  padding: 30px;
  font-family: 'SimSun', serif;
}

.print-info {
  margin: 20px 0;
}

.info-row {
  display: flex;
  margin-bottom: 8px;
  font-size: 14px;
}

.info-label {
  width: 80px;
  color: #666;
}

.print-table {
  width: 100%;
  border-collapse: collapse;
  margin: 20px 0;
}

.print-table th,
.print-table td {
  border: 1px solid #333;
  padding: 10px;
  text-align: left;
}

.print-table th {
  background: #f5f5f5;
}

.print-total {
  text-align: right;
  font-size: 16px;
  font-weight: bold;
  margin: 20px 0;
}

.print-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}

.header-left {
  flex: 1;
}

.barcode-container {
  flex-shrink: 0;
  margin-left: 20px;
}
</style>
