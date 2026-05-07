<template>
  <div class="page-container">
    <div class="page-header">
      <h1 class="page-title">库存管理</h1>
      <div class="header-actions">
        <el-input
          v-model="searchKeyword"
          placeholder="搜索药品名称/编码"
          style="width: 250px"
          clearable
          @input="handleSearch"
        >
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>
        <el-select v-model="categoryFilter" placeholder="药品分类" style="width: 150px" clearable @change="loadDrugs">
          <el-option v-for="cat in categories" :key="cat.id" :label="cat.name" :value="cat.id" />
        </el-select>
        <el-button type="warning" @click="showWarningList">
          <el-icon><Warning /></el-icon>
          库存预警 ({{ warningCount }})
        </el-button>
      </div>
    </div>

    <div class="card-box">
      <el-table :data="drugList" stripe v-loading="loading">
        <el-table-column prop="code" label="药品编码" width="100" />
        <el-table-column prop="name" label="药品名称" min-width="150" />
        <el-table-column prop="specification" label="规格" width="120" />
        <el-table-column prop="unit" label="单位" width="60" />
        <el-table-column prop="price" label="单价" width="80">
          <template #default="{ row }">¥{{ row.price }}</template>
        </el-table-column>
        <el-table-column prop="category_name" label="分类" width="80" />
        <el-table-column prop="stock" label="库存" width="100">
          <template #default="{ row }">
            <el-tag :type="getStockTagType(row)" size="small">
              {{ row.stock }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="库存范围" width="120">
          <template #default="{ row }">
            {{ row.stock_lower_limit }} - {{ row.stock_upper_limit }}
          </template>
        </el-table-column>
        <el-table-column prop="manufacturer" label="生产厂家" min-width="150" show-overflow-tooltip />
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="warning" link size="small" @click="showEditDialog(row)">
              编辑
            </el-button>
            <el-button type="primary" link size="small" @click="showAdjustDialog(row)">
              调整库存
            </el-button>
            <el-button type="info" link size="small" @click="showLogDialog(row)">
              记录
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrap">
        <el-pagination
          v-model:current-page="currentPage"
          :page-size="pageSize"
          :total="total"
          layout="total, prev, pager, next"
          @current-change="loadDrugs"
        />
      </div>
    </div>

    <!-- 库存调整对话框 -->
    <el-dialog v-model="adjustDialogVisible" title="库存调整" width="450px">
      <el-form v-if="currentDrug" label-width="100px">
        <el-form-item label="药品名称">
          <span>{{ currentDrug.name }}</span>
        </el-form-item>
        <el-form-item label="当前库存">
          <span>{{ currentDrug.stock }} {{ currentDrug.unit }}</span>
        </el-form-item>
        <el-form-item label="调整后库存">
          <el-input-number v-model="newStock" :min="0" :max="99999" style="width: 100%" />
        </el-form-item>
        <el-form-item label="调整说明">
          <el-input v-model="adjustNotes" type="textarea" :rows="2" placeholder="请输入调整原因" />
        </el-form-item>
        <el-form-item label="操作人">
          <el-input v-model="adjustOperator" placeholder="请输入操作人姓名" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="adjustDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmAdjust" :loading="adjusting">确认调整</el-button>
      </template>
    </el-dialog>

    <!-- 药品编辑对话框 -->
    <el-dialog v-model="editDialogVisible" title="编辑药品信息" width="550px">
      <el-form v-if="editForm" label-width="100px">
        <el-form-item label="药品编码">
          <span>{{ editForm.code }}</span>
        </el-form-item>
        <el-form-item label="药品名称">
          <el-input v-model="editForm.name" placeholder="请输入药品名称" />
        </el-form-item>
        <el-form-item label="规格">
          <el-input v-model="editForm.specification" placeholder="请输入规格" />
        </el-form-item>
        <el-form-item label="单价">
          <el-input-number v-model="editForm.price" :min="0" :precision="2" :step="0.1" style="width: 100%" />
        </el-form-item>
        <el-form-item label="生产厂家">
          <el-input v-model="editForm.manufacturer" placeholder="请输入生产厂家" />
        </el-form-item>
        <el-divider content-position="left">库存预警设置</el-divider>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="库存下限">
              <el-input-number v-model="editForm.stock_lower_limit" :min="0" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="库存上限">
              <el-input-number v-model="editForm.stock_upper_limit" :min="0" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmEdit" :loading="editing">保存</el-button>
      </template>
    </el-dialog>

    <!-- 库存记录对话框 -->
    <el-dialog v-model="logDialogVisible" :title="`${currentDrug?.name} - 库存记录`" width="700px">
      <el-table :data="stockLogs" stripe max-height="400px">
        <el-table-column prop="type_display" label="类型" width="100" />
        <el-table-column prop="quantity" label="变动数量" width="100">
          <template #default="{ row }">
            <span :class="row.quantity > 0 ? 'text-success' : 'text-danger'">
              {{ row.quantity > 0 ? '+' : '' }}{{ row.quantity }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="before_stock" label="变动前" width="80" />
        <el-table-column prop="after_stock" label="变动后" width="80" />
        <el-table-column prop="reference_no" label="关联单号" width="160" />
        <el-table-column prop="operator" label="操作人" width="80" />
        <el-table-column prop="created_at" label="时间" width="160" />
      </el-table>
    </el-dialog>

    <!-- 库存预警列表 -->
    <el-dialog v-model="warningDialogVisible" title="库存预警" width="800px">
      <el-table :data="warningList" stripe>
        <el-table-column prop="code" label="编码" width="100" />
        <el-table-column prop="name" label="药品名称" />
        <el-table-column prop="specification" label="规格" width="120" />
        <el-table-column prop="stock" label="当前库存" width="100">
          <template #default="{ row }">
            <el-tag :type="getStockTagType(row)" size="small">{{ row.stock }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="库存范围" width="120">
          <template #default="{ row }">
            {{ row.stock_lower_limit }} - {{ row.stock_upper_limit }}
          </template>
        </el-table-column>
        <el-table-column prop="stock_status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.stock_status === 'low' ? 'danger' : 'warning'" size="small">
              {{ row.stock_status === 'low' ? '库存不足' : '库存过高' }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { pharmacyApi } from '@/api'

const loading = ref(false)
const drugList = ref<any[]>([])
const categories = ref<any[]>([])
const searchKeyword = ref('')
const categoryFilter = ref<number | null>(null)
const currentPage = ref(1)
const pageSize = 20
const total = ref(0)

const adjustDialogVisible = ref(false)
const currentDrug = ref<any>(null)
const newStock = ref(0)
const adjustNotes = ref('')
const adjustOperator = ref('')
const adjusting = ref(false)

const logDialogVisible = ref(false)
const stockLogs = ref<any[]>([])

const warningDialogVisible = ref(false)
const warningList = ref<any[]>([])
const warningCount = computed(() => warningList.value.length)

// 编辑药品
const editDialogVisible = ref(false)
const editForm = ref<any>(null)
const editing = ref(false)

let searchTimer: number

const handleSearch = () => {
  clearTimeout(searchTimer)
  searchTimer = window.setTimeout(() => {
    currentPage.value = 1
    loadDrugs()
  }, 300)
}

const loadDrugs = async () => {
  loading.value = true
  try {
    const res = await pharmacyApi.drugs({
      search: searchKeyword.value,
      category: categoryFilter.value,
      page: currentPage.value
    }) as any
    drugList.value = res.results || res || []
    total.value = res.count || drugList.value.length
  } finally {
    loading.value = false
  }
}

const loadCategories = async () => {
  const res = await pharmacyApi.categories() as any[]
  categories.value = res || []
}

const loadWarningList = async () => {
  const res = await pharmacyApi.stockWarning() as any[]
  warningList.value = res || []
}

const getStockTagType = (drug: any) => {
  if (drug.stock <= drug.stock_lower_limit) return 'danger'
  if (drug.stock >= drug.stock_upper_limit) return 'warning'
  return 'success'
}

const showAdjustDialog = (drug: any) => {
  currentDrug.value = drug
  newStock.value = drug.stock
  adjustNotes.value = ''
  adjustOperator.value = ''
  adjustDialogVisible.value = true
}

const confirmAdjust = async () => {
  if (!adjustOperator.value.trim()) {
    ElMessage.warning('请输入操作人姓名')
    return
  }

  adjusting.value = true
  try {
    const res = await pharmacyApi.adjustStock(currentDrug.value.id, {
      stock: newStock.value,
      notes: adjustNotes.value,
      operator: adjustOperator.value
    }) as any

    if (res.success) {
      ElMessage.success('库存调整成功')
      adjustDialogVisible.value = false
      loadDrugs()
      loadWarningList()
    }
  } finally {
    adjusting.value = false
  }
}

const showLogDialog = async (drug: any) => {
  currentDrug.value = drug
  const res = await pharmacyApi.stockLogs(drug.id) as any
  stockLogs.value = res.results || res || []
  logDialogVisible.value = true
}

const showWarningList = () => {
  warningDialogVisible.value = true
}

const showEditDialog = (drug: any) => {
  editForm.value = {
    id: drug.id,
    code: drug.code,
    name: drug.name,
    specification: drug.specification,
    price: parseFloat(drug.price),
    manufacturer: drug.manufacturer || '',
    stock_lower_limit: drug.stock_lower_limit,
    stock_upper_limit: drug.stock_upper_limit
  }
  editDialogVisible.value = true
}

const confirmEdit = async () => {
  if (!editForm.value.name.trim()) {
    ElMessage.warning('请输入药品名称')
    return
  }
  editing.value = true
  try {
    const res = await pharmacyApi.updateDrug(editForm.value.id, {
      name: editForm.value.name,
      specification: editForm.value.specification,
      price: editForm.value.price,
      manufacturer: editForm.value.manufacturer,
      stock_lower_limit: editForm.value.stock_lower_limit,
      stock_upper_limit: editForm.value.stock_upper_limit
    }) as any
    if (res) {
      ElMessage.success('药品信息更新成功')
      editDialogVisible.value = false
      loadDrugs()
      loadWarningList()
    }
  } finally {
    editing.value = false
  }
}

onMounted(() => {
  loadDrugs()
  loadCategories()
  loadWarningList()
})
</script>

<style scoped>
.header-actions {
  display: flex;
  gap: 12px;
}

.pagination-wrap {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

.text-success {
  color: #67c23a;
  font-weight: 600;
}

.text-danger {
  color: #f56c6c;
  font-weight: 600;
}
</style>
