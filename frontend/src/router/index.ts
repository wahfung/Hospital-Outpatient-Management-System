import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    component: () => import('@/views/Layout.vue'),
    redirect: '/registration',
    children: [
      {
        path: 'registration',
        name: 'Registration',
        component: () => import('@/views/registration/Index.vue'),
        meta: { title: '挂号登记' }
      },
      {
        path: 'doctor',
        name: 'Doctor',
        component: () => import('@/views/doctor/Index.vue'),
        meta: { title: '医生工作站' }
      },
      {
        path: 'doctor/consultation/:visitId',
        name: 'Consultation',
        component: () => import('@/views/doctor/Consultation.vue'),
        meta: { title: '患者诊疗' }
      },
      {
        path: 'billing',
        name: 'Billing',
        component: () => import('@/views/billing/Index.vue'),
        meta: { title: '收费管理' }
      },
      {
        path: 'pharmacy',
        name: 'Pharmacy',
        component: () => import('@/views/pharmacy/Index.vue'),
        meta: { title: '药房管理' }
      },
      {
        path: 'pharmacy/stock',
        name: 'DrugStock',
        component: () => import('@/views/pharmacy/Stock.vue'),
        meta: { title: '库存管理' }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
