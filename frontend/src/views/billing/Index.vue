<template>
  <div class="page-container">
    <div class="page-header">
      <h1 class="page-title">收费管理</h1>
    </div>

    <el-row :gutter="20">
      <el-col :span="16">
        <div class="card-box">
          <div class="section-title">扫码收费</div>
          <div class="scan-area">
            <el-input
              v-model="barcodeInput"
              placeholder="扫描处方条码或就诊号"
              size="large"
              class="scan-input"
              @keyup.enter="scanBarcode"
              ref="scanInputRef"
            >
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
              <template #append>
                <el-button type="primary" @click="scanBarcode" :loading="scanning">查询</el-button>
              </template>
            </el-input>
          </div>

          <div v-if="currentBill" class="bill-detail">
            <div class="bill-header">
              <div class="patient-info">
                <div class="info-item">
                  <span class="label">患者姓名</span>
                  <span class="value">{{ currentBill.patient_name }}</span>
                </div>
                <div class="info-item">
                  <span class="label">性别/年龄</span>
                  <span class="value">{{ currentBill.patient_gender }} / {{ currentBill.patient_age }}岁</span>
                </div>
                <div class="info-item">
                  <span class="label">病历号</span>
                  <span class="value">{{ currentBill.medical_record_no }}</span>
                </div>
                <div class="info-item">
                  <span class="label">就诊号</span>
                  <span class="value">{{ currentBill.visit_no }}</span>
                </div>
              </div>
            </div>

            <el-table :data="currentBill.items" stripe show-summary :summary-method="getSummary">
              <el-table-column prop="item_type_display" label="类型" width="80" />
              <el-table-column prop="item_name" label="项目名称" />
              <el-table-column prop="quantity" label="数量" width="80" />
              <el-table-column prop="unit_price" label="单价" width="100">
                <template #default="{ row }">¥{{ row.unit_price }}</template>
              </el-table-column>
              <el-table-column prop="subtotal" label="小计" width="100">
                <template #default="{ row }">¥{{ row.subtotal }}</template>
              </el-table-column>
            </el-table>

            <div class="pay-section">
              <div class="total-amount">
                应收金额：<span class="amount">¥{{ currentBill.total_amount }}</span>
              </div>
              <div class="payment-methods">
                <span class="method-label">支付方式：</span>
                <el-radio-group v-model="paymentMethod" size="large">
                  <el-radio-button value="cash">现金</el-radio-button>
                  <el-radio-button value="wechat">微信</el-radio-button>
                  <el-radio-button value="alipay">支付宝</el-radio-button>
                  <el-radio-button value="card">银行卡</el-radio-button>
                  <el-radio-button value="insurance">医保</el-radio-button>
                </el-radio-group>
              </div>
              <el-button type="primary" size="large" class="pay-btn" @click="confirmPay" :loading="paying">
                确认收费
              </el-button>
            </div>
          </div>

          <el-empty v-else description="请扫描条码或输入单号查询" :image-size="120" />
        </div>
      </el-col>

      <el-col :span="8">
        <div class="card-box">
          <div class="section-title">今日统计</div>
          <el-row :gutter="12">
            <el-col :span="12">
              <div class="stat-card">
                <div class="stat-value">{{ todayStats.total_visits }}</div>
                <div class="stat-label">就诊人次</div>
              </div>
            </el-col>
            <el-col :span="12">
              <div class="stat-card success">
                <div class="stat-value">¥{{ formatMoney(todayStats.total_amount) }}</div>
                <div class="stat-label">收费总额</div>
              </div>
            </el-col>
          </el-row>

          <div class="stats-detail">
            <div class="stats-section">
              <div class="stats-title">支付方式</div>
              <div class="stats-row">
                <span>现金</span>
                <span>¥{{ formatMoney(todayStats.cash_amount) }}</span>
              </div>
              <div class="stats-row">
                <span>微信</span>
                <span>¥{{ formatMoney(todayStats.wechat_amount) }}</span>
              </div>
              <div class="stats-row">
                <span>支付宝</span>
                <span>¥{{ formatMoney(todayStats.alipay_amount) }}</span>
              </div>
              <div class="stats-row">
                <span>银行卡</span>
                <span>¥{{ formatMoney(todayStats.card_amount) }}</span>
              </div>
              <div class="stats-row">
                <span>医保</span>
                <span>¥{{ formatMoney(todayStats.insurance_amount) }}</span>
              </div>
            </div>

            <div class="stats-section">
              <div class="stats-title">项目分类</div>
              <div class="stats-row">
                <span>药品</span>
                <span>¥{{ formatMoney(todayStats.drug_amount) }}</span>
              </div>
              <div class="stats-row">
                <span>检查</span>
                <span>¥{{ formatMoney(todayStats.exam_amount) }}</span>
              </div>
              <div class="stats-row">
                <span>治疗</span>
                <span>¥{{ formatMoney(todayStats.treatment_amount) }}</span>
              </div>
            </div>
          </div>

          <el-button type="primary" style="width: 100%; margin-top: 16px" @click="generateReport">
            生成日结报表
          </el-button>
        </div>
      </el-col>
    </el-row>

    <!-- 收据打印 -->
    <el-dialog v-model="showReceipt" title="收费成功" width="600px" center>
      <div id="receipt-print" class="print-area" v-if="receiptData">
        <div class="print-header">
          <div class="header-left">
            <div class="print-title">门诊收费收据</div>
            <div class="print-subtitle">收据号: {{ receiptData.bill_no }}</div>
          </div>
          <div class="barcode-container">
            <svg id="receipt-barcode"></svg>
          </div>
        </div>
        <div class="print-info">
          <div class="info-row"><span class="info-label">患者姓名:</span><span>{{ receiptData.patient_name }}</span></div>
          <div class="info-row"><span class="info-label">就诊号:</span><span>{{ receiptData.visit_no }}</span></div>
          <div class="info-row"><span class="info-label">收费时间:</span><span>{{ receiptData.paid_at }}</span></div>
        </div>
        <table class="print-table">
          <thead>
            <tr><th>项目类型</th><th>项目名称</th><th>数量</th><th>单价</th><th>金额</th></tr>
          </thead>
          <tbody>
            <tr v-for="item in receiptData.items" :key="item.id">
              <td>{{ item.item_type_display }}</td>
              <td>{{ item.item_name }}</td>
              <td>{{ item.quantity }}</td>
              <td>¥{{ item.unit_price }}</td>
              <td>¥{{ item.subtotal }}</td>
            </tr>
          </tbody>
        </table>
        <div class="print-total">
          <div>支付方式: {{ receiptData.payment_method_display }}</div>
          <div>合计金额: ¥{{ receiptData.paid_amount }}</div>
        </div>
      </div>
      <template #footer>
        <el-button @click="showReceipt = false">关闭</el-button>
        <el-button type="primary" @click="printReceipt">打印收据</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { billingApi } from '@/api'
import { generateBarcode, printElement, formatMoney } from '@/utils/print'

const scanInputRef = ref()
const barcodeInput = ref('')
const scanning = ref(false)
const currentBill = ref<any>(null)
const paymentMethod = ref('cash')
const paying = ref(false)
const showReceipt = ref(false)
const receiptData = ref<any>(null)

const todayStats = ref({
  total_visits: 0,
  total_amount: 0,
  cash_amount: 0,
  wechat_amount: 0,
  alipay_amount: 0,
  card_amount: 0,
  insurance_amount: 0,
  drug_amount: 0,
  exam_amount: 0,
  treatment_amount: 0
})

const scanBarcode = async () => {
  if (!barcodeInput.value.trim()) {
    ElMessage.warning('请输入条码')
    return
  }
  scanning.value = true
  try {
    const res = await billingApi.getByBarcode(barcodeInput.value.trim()) as any
    if (res.success) {
      currentBill.value = res.data
      if (res.data.items.length === 0) {
        ElMessage.info('该单据无待缴费项目')
      }
    }
  } finally {
    scanning.value = false
  }
}

const getSummary = (param: any) => {
  const { columns, data } = param
  const sums: string[] = []
  columns.forEach((column: any, index: number) => {
    if (index === 0) {
      sums[index] = '合计'
      return
    }
    if (column.property === 'subtotal') {
      const total = data.reduce((sum: number, item: any) => sum + parseFloat(item.subtotal), 0)
      sums[index] = `¥${total.toFixed(2)}`
    } else {
      sums[index] = ''
    }
  })
  return sums
}

const confirmPay = async () => {
  if (!currentBill.value || currentBill.value.items.length === 0) {
    ElMessage.warning('无待缴费项目')
    return
  }

  paying.value = true
  try {
    const res = await billingApi.pay(currentBill.value.id, {
      payment_method: paymentMethod.value,
      paid_amount: currentBill.value.total_amount
    }) as any

    if (res.success) {
      ElMessage.success('收费成功')
      receiptData.value = res.data
      showReceipt.value = true
      await nextTick()
      generateBarcode('receipt-barcode', res.data.bill_no)
      currentBill.value = null
      barcodeInput.value = ''
      loadTodayStats()
    }
  } finally {
    paying.value = false
  }
}

const printReceipt = () => {
  printElement('receipt-print')
}

const loadTodayStats = async () => {
  const res = await billingApi.todayReport() as any
  todayStats.value = res
}

const generateReport = async () => {
  const res = await billingApi.generateReport() as any
  if (res.success) {
    ElMessage.success('日结报表已生成')
  }
}

onMounted(() => {
  loadTodayStats()
  scanInputRef.value?.focus()
})
</script>

<style scoped>
.scan-area {
  margin-bottom: 24px;
}

.scan-input {
  max-width: 500px;
}

.bill-detail {
  margin-top: 20px;
}

.bill-header {
  margin-bottom: 20px;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
}

.patient-info {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.info-item {
  display: flex;
  flex-direction: column;
}

.info-item .label {
  font-size: 12px;
  color: #909399;
  margin-bottom: 4px;
}

.info-item .value {
  font-size: 15px;
  font-weight: 500;
  color: #303133;
}

.pay-section {
  margin-top: 24px;
  padding: 20px;
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e8ec 100%);
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 16px;
}

.total-amount {
  font-size: 16px;
  color: #606266;
}

.total-amount .amount {
  font-size: 32px;
  font-weight: 700;
  color: #f56c6c;
}

.payment-methods {
  display: flex;
  align-items: center;
  gap: 12px;
}

.method-label {
  color: #606266;
}

.pay-btn {
  min-width: 150px;
  height: 50px;
  font-size: 18px;
}

.stats-detail {
  margin-top: 20px;
}

.stats-section {
  margin-bottom: 16px;
}

.stats-title {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 10px;
  padding-bottom: 8px;
  border-bottom: 1px solid #ebeef5;
}

.stats-row {
  display: flex;
  justify-content: space-between;
  padding: 6px 0;
  font-size: 14px;
  color: #606266;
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
  padding: 8px;
  text-align: left;
  font-size: 13px;
}

.print-table th {
  background: #f5f5f5;
}

.print-total {
  text-align: right;
  font-size: 14px;
  margin: 20px 0;
}

.print-total div {
  margin: 4px 0;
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
