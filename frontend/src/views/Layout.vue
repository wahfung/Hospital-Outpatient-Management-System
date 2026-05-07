<template>
  <el-container class="layout-container">
    <el-header class="layout-header">
      <div class="header-left">
        <el-icon :size="28" class="logo-icon"><FirstAidKit /></el-icon>
        <span class="system-title">医院门诊管理系统</span>
      </div>
      <div class="header-right">
        <span class="current-time">{{ currentTime }}</span>
      </div>
    </el-header>
    <el-container>
      <el-aside class="layout-aside" width="220px">
        <el-menu
          :default-active="currentRoute"
          router
          class="aside-menu"
        >
          <el-menu-item index="/registration">
            <el-icon><Tickets /></el-icon>
            <span>挂号登记</span>
          </el-menu-item>
          <el-menu-item index="/doctor">
            <el-icon><User /></el-icon>
            <span>医生工作站</span>
          </el-menu-item>
          <el-menu-item index="/billing">
            <el-icon><Money /></el-icon>
            <span>收费管理</span>
          </el-menu-item>
          <el-sub-menu index="pharmacy-menu">
            <template #title>
              <el-icon><Box /></el-icon>
              <span>药房管理</span>
            </template>
            <el-menu-item index="/pharmacy">发药窗口</el-menu-item>
            <el-menu-item index="/pharmacy/stock">库存管理</el-menu-item>
          </el-sub-menu>
        </el-menu>
      </el-aside>
      <el-main class="layout-main">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import { useCommonStore } from '@/stores'

const route = useRoute()
const commonStore = useCommonStore()

const currentRoute = computed(() => route.path)
const currentTime = ref('')

let timer: number

const updateTime = () => {
  const now = new Date()
  currentTime.value = now.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    weekday: 'short',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  })
}

onMounted(() => {
  commonStore.loadDepartments()
  updateTime()
  timer = window.setInterval(updateTime, 1000)
})

onUnmounted(() => {
  clearInterval(timer)
})
</script>

<style scoped>
.layout-container {
  height: 100vh;
}

.layout-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.15);
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.logo-icon {
  color: #fff;
}

.system-title {
  font-size: 20px;
  font-weight: 600;
  color: #fff;
  letter-spacing: 2px;
}

.header-right {
  color: rgba(255, 255, 255, 0.9);
  font-size: 14px;
}

.layout-aside {
  background: #fff;
  box-shadow: 2px 0 12px rgba(0, 0, 0, 0.05);
}

.aside-menu {
  height: 100%;
  border-right: none;
}

.aside-menu .el-menu-item,
.aside-menu :deep(.el-sub-menu__title) {
  height: 50px;
  line-height: 50px;
  font-size: 15px;
}

.aside-menu .el-menu-item:hover,
.aside-menu :deep(.el-sub-menu__title:hover) {
  background: rgba(64, 158, 255, 0.08);
}

.layout-main {
  background: transparent;
  padding: 0;
  overflow-y: auto;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
