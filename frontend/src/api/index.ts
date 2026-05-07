import axios from 'axios'
import { ElMessage } from 'element-plus'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

api.interceptors.response.use(
  response => response.data,
  error => {
    const message = error.response?.data?.message || error.response?.data?.detail || '请求失败'
    ElMessage.error(message)
    return Promise.reject(error)
  }
)

export const patientApi = {
  search: (keyword: string) => api.get('/patients/patients/', { params: { search: keyword } }),
  getById: (id: number) => api.get(`/patients/patients/${id}/`),
  create: (data: any) => api.post('/patients/patients/', data)
}

export const visitApi = {
  list: (params?: any) => api.get('/patients/visits/', { params }),
  getById: (id: number) => api.get(`/patients/visits/${id}/`),
  register: (data: any) => api.post('/patients/visits/register/', data),
  queue: (departmentId?: number) => api.get('/patients/visits/queue/', { params: { department: departmentId } }),
  call: (id: number) => api.post(`/patients/visits/${id}/call/`),
  complete: (id: number) => api.post(`/patients/visits/${id}/complete/`),
  todayStats: (departmentId?: number) => api.get('/patients/visits/today_stats/', { params: { department: departmentId } })
}

export const commonApi = {
  departments: () => api.get('/common/departments/'),
  icd10: (params?: any) => api.get('/common/icd10/', { params }),
  icd10Common: (departmentId?: number) => api.get('/common/icd10/common/', { params: { department: departmentId } }),
  examItems: (params?: any) => api.get('/common/exam-items/', { params }),
  treatmentItems: () => api.get('/common/treatment-items/'),
  diagnosisTemplates: (departmentId?: number) => api.get('/common/diagnosis-templates/', { params: { department: departmentId } })
}

export const doctorApi = {
  getMedicalRecord: (visitId: number) => api.get('/doctors/medical-records/by_visit/', { params: { visit_id: visitId } }),
  saveMedicalRecord: (data: any) => api.post('/doctors/medical-records/save_record/', data),

  getPrescriptions: (visitId: number) => api.get('/doctors/prescriptions/by_visit/', { params: { visit_id: visitId } }),
  createPrescription: (data: any) => api.post('/doctors/prescriptions/create_prescription/', data),
  getPrescriptionPrint: (id: number) => api.get(`/doctors/prescriptions/${id}/print_data/`),

  getExamRequests: (visitId: number) => api.get('/doctors/exam-requests/by_visit/', { params: { visit_id: visitId } }),
  createExamRequest: (data: any) => api.post('/doctors/exam-requests/create_request/', data),
  executeExam: (id: number) => api.post(`/doctors/exam-requests/${id}/execute/`),
  reportExam: (id: number, result: string) => api.post(`/doctors/exam-requests/${id}/report/`, { result }),

  getTreatments: (visitId: number) => api.get('/doctors/treatment-records/by_visit/', { params: { visit_id: visitId } }),
  createTreatment: (data: any) => api.post('/doctors/treatment-records/create_record/', data),
  executeTreatment: (id: number, executor: string) => api.post(`/doctors/treatment-records/${id}/execute/`, { executor })
}

export const pharmacyApi = {
  categories: () => api.get('/pharmacy/categories/'),
  drugs: (params?: any) => api.get('/pharmacy/drugs/', { params }),
  stockWarning: () => api.get('/pharmacy/drugs/stock_warning/'),
  adjustStock: (id: number, data: any) => api.post(`/pharmacy/drugs/${id}/adjust_stock/`, data),
  updateDrug: (id: number, data: any) => api.patch(`/pharmacy/drugs/${id}/`, data),
  stockLogs: (drugId?: number) => api.get('/pharmacy/stock-logs/', { params: { drug: drugId } }),
  pendingDispense: () => api.get('/pharmacy/dispense/'),
  dispense: (prescriptionId: number, operator: string) => api.post('/pharmacy/dispense/dispense/', { prescription_id: prescriptionId, operator })
}

export const billingApi = {
  getByBarcode: (barcode: string) => api.get('/billing/bills/by_barcode/', { params: { barcode } }),
  pay: (id: number, data: any) => api.post(`/billing/bills/${id}/pay/`, data),
  getReceipt: (id: number) => api.get(`/billing/bills/${id}/receipt/`),
  todayReport: () => api.get('/billing/reports/today/'),
  generateReport: (date?: string) => api.post('/billing/reports/generate/', { date })
}

export default api
