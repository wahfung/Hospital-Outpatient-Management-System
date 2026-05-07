<template>
  <div class="page-container">
    <div class="page-header">
      <h1 class="page-title">患者挂号登记</h1>
      <div class="header-stats">
        <div class="stat-item">
          <span class="stat-num">{{ stats.total }}</span>
          <span class="stat-text">今日挂号</span>
        </div>
        <div class="stat-item waiting">
          <span class="stat-num">{{ stats.waiting }}</span>
          <span class="stat-text">等待中</span>
        </div>
      </div>
    </div>

    <el-row :gutter="20">
      <el-col :span="14">
        <div class="card-box">
          <div class="section-title">快速挂号</div>
          <el-tabs v-model="activeTab" class="register-tabs">
            <el-tab-pane label="新患者" name="new">
              <el-form
                ref="newFormRef"
                :model="newPatient"
                :rules="newPatientRules"
                label-width="80px"
                class="register-form"
              >
                <el-row :gutter="16">
                  <el-col :span="12">
                    <el-form-item label="姓名" prop="name">
                      <el-input v-model="newPatient.name" placeholder="请输入患者姓名" size="large" />
                    </el-form-item>
                  </el-col>
                  <el-col :span="12">
                    <el-form-item label="性别" prop="gender">
                      <el-radio-group v-model="newPatient.gender" size="large">
                        <el-radio-button value="M">男</el-radio-button>
                        <el-radio-button value="F">女</el-radio-button>
                      </el-radio-group>
                    </el-form-item>
                  </el-col>
                </el-row>
                <el-row :gutter="16">
                  <el-col :span="12">
                    <el-form-item label="年龄" prop="age">
                      <el-input-number v-model="newPatient.age" :min="0" :max="150" size="large" style="width: 100%" />
                    </el-form-item>
                  </el-col>
                  <el-col :span="12">
                    <el-form-item label="电话" prop="phone">
                      <el-input v-model="newPatient.phone" placeholder="请输入联系电话" size="large" />
                    </el-form-item>
                  </el-col>
                </el-row>
                <el-form-item label="挂号科室" prop="department_id">
                  <el-select v-model="newPatient.department_id" placeholder="请选择科室" size="large" style="width: 100%">
                    <el-option
                      v-for="dept in departments"
                      :key="dept.id"
                      :label="dept.name"
                      :value="dept.id"
                    />
                  </el-select>
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" size="large" :loading="submitting" @click="submitNewPatient" style="width: 100%">
                    <el-icon><Plus /></el-icon>
                    确认挂号
                  </el-button>
                </el-form-item>
              </el-form>
            </el-tab-pane>

            <el-tab-pane label="历史患者" name="history">
              <el-form label-width="80px" class="register-form">
                <el-form-item label="搜索患者">
                  <el-input
                    v-model="searchKeyword"
                    placeholder="输入姓名或病历号搜索"
                    size="large"
                    clearable
                    @input="handleSearch"
                  >
                    <template #prefix>
                      <el-icon><Search /></el-icon>
                    </template>
                  </el-input>
                </el-form-item>

                <div v-if="searchResults.length > 0" class="search-results">
                  <div
                    v-for="patient in searchResults"
                    :key="patient.id"
                    class="patient-item"
                    :class="{ selected: selectedPatient?.id === patient.id }"
                    @click="selectPatient(patient)"
                  >
                    <div class="patient-avatar">
                      <el-icon :size="24"><User /></el-icon>
                    </div>
                    <div class="patient-info">
                      <div class="patient-name">{{ patient.name }}</div>
                      <div class="patient-detail">
                        {{ patient.gender_display }} | {{ patient.age }}岁 | {{ patient.medical_record_no }}
                      </div>
                    </div>
                    <el-icon v-if="selectedPatient?.id === patient.id" class="check-icon"><Check /></el-icon>
                  </div>
                </div>

                <el-empty v-else-if="searchKeyword && !searching" description="未找到患者" :image-size="80" />

                <template v-if="selectedPatient">
                  <el-form-item label="挂号科室">
                    <el-select v-model="historyDepartmentId" placeholder="请选择科室" size="large" style="width: 100%">
                      <el-option
                        v-for="dept in departments"
                        :key="dept.id"
                        :label="dept.name"
                        :value="dept.id"
                      />
                    </el-select>
                  </el-form-item>
                  <el-form-item>
                    <el-button type="primary" size="large" :loading="submitting" @click="submitHistoryPatient" style="width: 100%">
                      <el-icon><Plus /></el-icon>
                      一键挂号
                    </el-button>
                  </el-form-item>
                </template>
              </el-form>
            </el-tab-pane>
          </el-tabs>
        </div>
      </el-col>

      <el-col :span="10">
        <div class="card-box queue-box">
          <div class="section-title">
            待诊队列
            <el-button type="primary" link @click="loadQueue">
              <el-icon><Refresh /></el-icon>
              刷新
            </el-button>
          </div>
          <div class="queue-list">
            <div v-for="visit in queue" :key="visit.id" class="queue-item">
              <div class="queue-number">{{ visit.queue_number }}</div>
              <div class="queue-info">
                <div class="queue-name">{{ visit.patient_name }}</div>
                <div class="queue-detail">
                  {{ visit.patient_gender }} | {{ visit.patient_age }}岁 | {{ visit.department_name }}
                </div>
              </div>
              <el-tag :type="visit.status === 'waiting' ? 'warning' : 'primary'" size="small">
                {{ visit.status_display }}
              </el-tag>
            </div>
            <el-empty v-if="queue.length === 0" description="暂无待诊患者" :image-size="80" />
          </div>
        </div>
      </el-col>
    </el-row>

    <el-dialog v-model="successDialogVisible" title="挂号成功" width="400px" center>
      <div class="success-content">
        <el-icon class="success-icon" :size="60"><CircleCheck /></el-icon>
        <div class="success-info">
          <p>患者：<strong>{{ successData?.patient?.name }}</strong></p>
          <p>病历号：<strong>{{ successData?.patient?.medical_record_no }}</strong></p>
          <p>就诊号：<strong>{{ successData?.visit?.visit_no }}</strong></p>
          <p>排队号：<strong class="queue-num">{{ successData?.visit?.queue_number }}</strong></p>
        </div>
      </div>
      <template #footer>
        <el-button type="primary" @click="successDialogVisible = false">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { visitApi, patientApi } from '@/api'
import { useCommonStore } from '@/stores'

const commonStore = useCommonStore()
const departments = computed(() => commonStore.departments)

const activeTab = ref('new')
const submitting = ref(false)
const searching = ref(false)
const searchKeyword = ref('')
const searchResults = ref<any[]>([])
const selectedPatient = ref<any>(null)
const historyDepartmentId = ref<number | null>(null)
const queue = ref<any[]>([])
const stats = ref({ total: 0, waiting: 0, in_progress: 0, completed: 0 })
const successDialogVisible = ref(false)
const successData = ref<any>(null)

const newFormRef = ref<FormInstance>()
const newPatient = reactive({
  name: '',
  gender: 'M',
  age: null as number | null,
  phone: '',
  department_id: null as number | null
})

const validatePhone = (_rule: any, value: string, callback: any) => {
  if (!value) {
    callback(new Error('请输入电话'))
  } else if (!/^1\d{10}$/.test(value)) {
    callback(new Error('请输入正确的11位手机号'))
  } else {
    callback()
  }
}

const newPatientRules: FormRules = {
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  gender: [{ required: true, message: '请选择性别', trigger: 'change' }],
  age: [{ required: true, message: '请输入年龄', trigger: 'blur' }],
  phone: [{ required: true, validator: validatePhone, trigger: 'blur' }],
  department_id: [{ required: true, message: '请选择科室', trigger: 'change' }]
}

let searchTimer: number

const handleSearch = () => {
  clearTimeout(searchTimer)
  if (!searchKeyword.value) {
    searchResults.value = []
    return
  }
  searchTimer = window.setTimeout(async () => {
    searching.value = true
    try {
      const res = await patientApi.search(searchKeyword.value) as any
      searchResults.value = res.results || res || []
    } finally {
      searching.value = false
    }
  }, 300)
}

const selectPatient = (patient: any) => {
  selectedPatient.value = patient
}

const submitNewPatient = async () => {
  const valid = await newFormRef.value?.validate()
  if (!valid) return

  submitting.value = true
  try {
    const res = await visitApi.register({
      name: newPatient.name,
      gender: newPatient.gender,
      age: newPatient.age,
      phone: newPatient.phone,
      department_id: newPatient.department_id
    }) as any

    if (res.success) {
      ElMessage.success('挂号成功')
      successData.value = res.data
      successDialogVisible.value = true
      newFormRef.value?.resetFields()
      loadQueue()
      loadStats()
    }
  } finally {
    submitting.value = false
  }
}

const submitHistoryPatient = async () => {
  if (!selectedPatient.value || !historyDepartmentId.value) {
    ElMessage.warning('请选择患者和科室')
    return
  }

  submitting.value = true
  try {
    const res = await visitApi.register({
      patient_id: selectedPatient.value.id,
      department_id: historyDepartmentId.value
    }) as any

    if (res.success) {
      ElMessage.success('挂号成功')
      successData.value = res.data
      successDialogVisible.value = true
      selectedPatient.value = null
      searchKeyword.value = ''
      searchResults.value = []
      historyDepartmentId.value = null
      loadQueue()
      loadStats()
    }
  } finally {
    submitting.value = false
  }
}

const loadQueue = async () => {
  const res = await visitApi.queue() as any[]
  queue.value = res || []
}

const loadStats = async () => {
  const res = await visitApi.todayStats() as any
  stats.value = res
}

onMounted(() => {
  loadQueue()
  loadStats()
})
</script>

<style scoped>
.header-stats {
  display: flex;
  gap: 24px;
}

.stat-item {
  text-align: center;
  padding: 8px 20px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 8px;
}

.stat-item.waiting {
  background: rgba(230, 162, 60, 0.1);
}

.stat-num {
  display: block;
  font-size: 24px;
  font-weight: 700;
  color: #409eff;
}

.stat-item.waiting .stat-num {
  color: #e6a23c;
}

.stat-text {
  font-size: 12px;
  color: #909399;
}

.register-tabs {
  margin-top: 10px;
}

.register-form {
  padding: 20px 0;
}

.search-results {
  max-height: 300px;
  overflow-y: auto;
  margin-bottom: 20px;
}

.patient-item {
  display: flex;
  align-items: center;
  padding: 12px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
  margin-bottom: 8px;
  background: #f5f7fa;
}

.patient-item:hover {
  background: #ecf5ff;
}

.patient-item.selected {
  background: #ecf5ff;
  border: 1px solid #409eff;
}

.patient-avatar {
  width: 40px;
  height: 40px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  margin-right: 12px;
}

.patient-info {
  flex: 1;
}

.patient-name {
  font-weight: 600;
  color: #303133;
  margin-bottom: 4px;
}

.patient-detail {
  font-size: 12px;
  color: #909399;
}

.check-icon {
  color: #409eff;
}

.queue-box {
  max-height: calc(100vh - 200px);
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.queue-list {
  flex: 1;
  overflow-y: auto;
}

.success-content {
  text-align: center;
  padding: 20px;
}

.success-icon {
  color: #67c23a;
  margin-bottom: 20px;
}

.success-info p {
  margin: 8px 0;
  font-size: 15px;
  color: #606266;
}

.queue-num {
  font-size: 28px;
  color: #409eff;
}
</style>
