import { defineStore } from 'pinia'
import { ref } from 'vue'
import { commonApi } from '@/api'

export const useCommonStore = defineStore('common', () => {
  const departments = ref<any[]>([])
  const loading = ref(false)

  const loadDepartments = async () => {
    if (departments.value.length > 0) return
    loading.value = true
    try {
      const res = await commonApi.departments()
      departments.value = res as any[]
    } finally {
      loading.value = false
    }
  }

  return {
    departments,
    loading,
    loadDepartments
  }
})
