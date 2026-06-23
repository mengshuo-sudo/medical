<script setup lang="ts">
import { useUserStore } from '@/store/user'

const userStore = useUserStore()
</script>

<template>
  <el-card class="app-card">
    <div class="dashboard__title">欢迎使用</div>
    <div class="dashboard__meta">当前用户：{{ userStore.user?.username || '-' }}（{{ userStore.role || '-' }}）</div>
    <div class="dashboard__tip">后端健康检查：/api/health（可在 Swagger /docs 查看接口）</div>
  </el-card>
</template>

<style scoped lang="scss">
.dashboard__title {
  font-size: $font-size-subtitle;
  font-weight: 700;
}

.dashboard__meta {
  margin-top: 8px;
  color: var(--app-text-secondary);
}

.dashboard__tip {
  margin-top: 8px;
  color: var(--app-text-secondary);
  font-size: $font-size-tip;
}
</style>
