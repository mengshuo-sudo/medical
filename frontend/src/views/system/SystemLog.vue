<script setup lang="ts">
import { ElMessage } from 'element-plus'
import { ref } from 'vue'
import SearchBar from '@/components/common/SearchBar.vue'

const dateRange = ref<[Date, Date] | null>(null)

function onSearch() {
  ElMessage.info('演示页面：后端日志查询接口未实现')
}

function onReset() {
  dateRange.value = null
}
</script>

<template>
  <SearchBar @search="onSearch" @reset="onReset">
    <el-form-item label="操作日期">
      <el-date-picker
        v-model="dateRange"
        type="daterange"
        range-separator="至"
        start-placeholder="开始日期"
        end-placeholder="结束日期"
        format="YYYY-MM-DD"
        value-format="YYYY-MM-DD"
      />
    </el-form-item>
  </SearchBar>

  <el-card>
    <template #header>
      <div class="app-card-header">
        <span class="app-card-title">系统日志</span>
      </div>
    </template>

    <el-empty description="后端日志查询接口未实现，页面已按规范占位" />
  </el-card>
</template>
