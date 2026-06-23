<script setup lang="ts">
import { ElMessage } from 'element-plus'
import { ref } from 'vue'
import SearchBar from '@/components/common/SearchBar.vue'

const keyword = ref('')

function onSearch() {
  ElMessage.info('演示页面：后端接口未实现')
}

function onReset() {
  keyword.value = ''
}
</script>

<template>
  <SearchBar @search="onSearch" @reset="onReset">
    <el-form-item label="用户名">
      <el-input v-model="keyword" placeholder="按用户名搜索（占位）" clearable class="w-280" />
    </el-form-item>
  </SearchBar>

  <el-card>
    <template #header>
      <div class="app-card-header">
        <span class="app-card-title">用户管理</span>
      </div>
    </template>

    <el-empty description="后端业务接口未实现，前端已完成基础结构与权限菜单" />
  </el-card>
</template>
