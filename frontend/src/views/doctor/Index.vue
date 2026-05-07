<template>
  <div class="page-container">
    <div class="page-header">
      <h1 class="page-title">医生工作站</h1>
      <div class="header-actions">
        <el-select v-model="selectedDepartment" placeholder="选择科室" style="width: 150px" @change="loadQueue">
          <el-option label="全部科室" :value="null" />
          <el-option v-for="dept in departments" :key="dept.id" :label="dept.name" :value="dept.id" />
        </el-select>
        <el-button type="primary" @click="loadQueue">
          <el-icon><Refresh /></el-icon>
          刷新
        </el-button>
      </div>
    </div>

    <el-row :gutter="20">
      <el-col :span="8">
        <div class="card-box">
          <div class="section-title">今日统计</div>
          <el-row :gutter="12">
            <el-col :span="12">
              <div class="stat-card">
                <div class="stat-value">{{ stats.total }}</div>
                <div class="stat-label">总挂号数</div>
              </div>
            </el-col>
            <el-col :span="12">
              <div class="stat-card warning">
                <div class="stat-value">{{ stats.waiting }}</div>
                <div class="stat-label">待诊人数</div>
              </div>
            </el-col>
          </el-row>
        </div>

        <div class="card-box queue-panel">
          <div class="section-title">诊间队列</div>
          <el-tabs v-model="queueTab">
            <el-tab-pane label="待诊" name="waiting">
              <div class="queue-list">
                <div v-for="visit in waitingQueue" :key="visit.id" class="queue-item">
                  <div class="queue-number">{{ visit.queue_number }}</div>
                  <div class="queue-info">
                    <div class="queue-name">{{ visit.patient_name }}</div>
                    <div class="queue-detail">
                      {{ visit.patient_gender }} | {{ visit.patient_age }}岁
                    </div>
                  </div>
                  <el-button type="primary" size="small" @click="callPatient(visit)">
                    叫号
                  </el-button>
                </div>
                <el-empty v-if="waitingQueue.length === 0" description="暂无待诊患者" :image-size="60" />
              </div>
            </el-tab-pane>
            <el-tab-pane label="诊中" name="in_progress">
              <div class="queue-list">
                <div v-for="visit in inProgressQueue" :key="visit.id" class="queue-item current">
                  <div class="queue-number">{{ visit.queue_number }}</div>
                  <div class="queue-info">
                    <div class="queue-name">{{ visit.patient_name }}</div>
                    <div class="queue-detail">
                      {{ visit.patient_gender }} | {{ visit.patient_age }}岁
                    </div>
                  </div>
                  <el-button type="success" size="small" @click="startConsultation(visit)">
                    进入诊疗
                  </el-button>
                </div>
                <el-empty v-if="inProgressQueue.length === 0" description="暂无诊中患者" :image-size="60" />
              </div>
            </el-tab-pane>
          </el-tabs>
        </div>
      </el-col>

      <el-col :span="16">
        <div class="card-box">
          <div class="section-title">已诊患者</div>
          <el-table :data="completedList" stripe style="width: 100%">
            <el-table-column prop="queue_number" label="排队号" width="80" />
            <el-table-column prop="patient_name" label="患者姓名" width="100" />
            <el-table-column prop="medical_record_no" label="病历号" width="160" />
            <el-table-column prop="patient_gender" label="性别" width="60" />
            <el-table-column prop="patient_age" label="年龄" width="60" />
            <el-table-column prop="department_name" label="科室" />
            <el-table-column prop="completed_at" label="完成时间" width="160">
              <template #default="{ row }">
                {{ formatTime(row.completed_at) }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="100">
              <template #default="{ row }">
                <el-button type="primary" link size="small" @click="viewRecord(row)">
                  查看病历
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { visitApi } from '@/api'
import { useCommonStore } from '@/stores'
import { formatDateTime } from '@/utils/print'

const router = useRouter()
const commonStore = useCommonStore()
const departments = computed(() => commonStore.departments)

const selectedDepartment = ref<number | null>(null)
const queueTab = ref('waiting')
const queue = ref<any[]>([])
const completedList = ref<any[]>([])
const stats = ref({ total: 0, waiting: 0, in_progress: 0, completed: 0 })

const waitingQueue = computed(() => queue.value.filter(v => v.status === 'waiting'))
const inProgressQueue = computed(() => queue.value.filter(v => v.status === 'in_progress'))

const loadQueue = async () => {
  const res = await visitApi.queue(selectedDepartment.value || undefined) as any[]
  queue.value = res || []
}

const loadCompleted = async () => {
  const res = await visitApi.list({ status: 'completed' }) as any
  completedList.value = res.results || res || []
}

const loadStats = async () => {
  const res = await visitApi.todayStats(selectedDepartment.value || undefined) as any
  stats.value = res
}

const callPatient = async (visit: any) => {
  const res = await visitApi.call(visit.id) as any
  if (res.success) {
    ElMessage.success(`请${visit.queue_number}号 ${visit.patient_name} 到诊室就诊`)
    loadQueue()
    loadStats()
    queueTab.value = 'in_progress'
  }
}

const startConsultation = (visit: any) => {
  router.push(`/doctor/consultation/${visit.id}`)
}

const viewRecord = (visit: any) => {
  router.push(`/doctor/consultation/${visit.id}`)
}

const formatTime = (time: string) => {
  return formatDateTime(time)
}

onMounted(() => {
  loadQueue()
  loadCompleted()
  loadStats()
})
</script>

<style scoped>
.header-actions {
  display: flex;
  gap: 12px;
}

.queue-panel {
  max-height: calc(100vh - 380px);
  overflow: hidden;
}

.queue-list {
  max-height: 400px;
  overflow-y: auto;
}

.queue-item.current {
  background: linear-gradient(135deg, rgba(64, 158, 255, 0.1) 0%, rgba(103, 194, 58, 0.1) 100%);
  border: 1px solid rgba(64, 158, 255, 0.3);
}

.queue-item.current .queue-number {
  background: linear-gradient(135deg, #67c23a 0%, #95d475 100%);
}
</style>
