<template>
  <div class="page-container">
    <div class="page-header">
      <h1 class="page-title">发药窗口</h1>
      <el-button type="primary" @click="loadPendingList">
        <el-icon><Refresh /></el-icon>
        刷新
      </el-button>
    </div>

    <div class="card-box">
      <div class="section-title">待发药处方</div>
      <el-table :data="pendingList" stripe v-loading="loading">
        <el-table-column prop="prescription_no" label="处方号" width="160" />
        <el-table-column prop="patient_name" label="患者姓名" width="100" />
        <el-table-column prop="patient_gender" label="性别" width="60" />
        <el-table-column prop="patient_age" label="年龄" width="60" />
        <el-table-column label="药品明细" min-width="250">
          <template #default="{ row }">
            <div class="drug-list">
              <el-tag v-for="item in row.items" :key="item.id" size="small" class="drug-tag">
                {{ item.drug_name }} x{{ item.quantity }}
              </el-tag>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="total_amount" label="金额" width="100">
          <template #default="{ row }">
            <span class="amount">¥{{ row.total_amount }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="开具时间" width="160" />
        <el-table-column label="操作" width="120" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="showDispenseDialog(row)">
              发药
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-empty v-if="pendingList.length === 0 && !loading" description="暂无待发药处方" :image-size="100" />
    </div>

    <!-- 发药确认对话框 -->
    <el-dialog v-model="dispenseDialogVisible" title="发药确认" width="600px">
      <div class="dispense-info" v-if="currentPrescription">
        <div class="patient-brief">
          <span>患者：<strong>{{ currentPrescription.patient_name }}</strong></span>
          <span>处方号：<strong>{{ currentPrescription.prescription_no }}</strong></span>
        </div>

        <el-table :data="currentPrescription.items" stripe size="small">
          <el-table-column prop="drug_name" label="药品名称" />
          <el-table-column prop="drug_spec" label="规格" width="120" />
          <el-table-column prop="quantity" label="数量" width="80">
            <template #default="{ row }">
              {{ row.quantity }}{{ row.drug_unit }}
            </template>
          </el-table-column>
          <el-table-column prop="dosage" label="用法用量" />
        </el-table>

        <el-form style="margin-top: 20px" label-width="80px">
          <el-form-item label="发药人">
            <el-input v-model="operator" placeholder="请输入发药人姓名" />
          </el-form-item>
        </el-form>
      </div>

      <template #footer>
        <el-button @click="dispenseDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmDispense" :loading="dispensing">
          确认发药
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { pharmacyApi } from '@/api'

const loading = ref(false)
const pendingList = ref<any[]>([])
const dispenseDialogVisible = ref(false)
const currentPrescription = ref<any>(null)
const operator = ref('')
const dispensing = ref(false)

const loadPendingList = async () => {
  loading.value = true
  try {
    const res = await pharmacyApi.pendingDispense() as any[]
    pendingList.value = res || []
  } finally {
    loading.value = false
  }
}

const showDispenseDialog = (prescription: any) => {
  currentPrescription.value = prescription
  dispenseDialogVisible.value = true
}

const confirmDispense = async () => {
  if (!operator.value.trim()) {
    ElMessage.warning('请输入发药人姓名')
    return
  }

  dispensing.value = true
  try {
    const res = await pharmacyApi.dispense(currentPrescription.value.id, operator.value) as any
    if (res.success) {
      ElMessage.success('发药成功')
      dispenseDialogVisible.value = false
      operator.value = ''
      loadPendingList()
    }
  } finally {
    dispensing.value = false
  }
}

onMounted(() => {
  loadPendingList()
})
</script>

<style scoped>
.drug-list {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}

.drug-tag {
  margin: 2px;
}

.amount {
  font-weight: 600;
  color: #f56c6c;
}

.dispense-info {
  padding: 10px 0;
}

.patient-brief {
  display: flex;
  gap: 24px;
  margin-bottom: 16px;
  font-size: 15px;
}
</style>
