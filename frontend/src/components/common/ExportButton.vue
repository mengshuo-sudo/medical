<script setup lang="ts">
import { computed } from 'vue'
import { downloadExcel } from '@/utils/request'

const props = defineProps<{
  url: string
  params?: Record<string, any> | (() => Record<string, any>)
  filename?: string
  disabled?: boolean
}>()

const resolvedParams = computed(() => {
  if (!props.params) return {}
  return typeof props.params === 'function' ? props.params() : props.params
})

async function onClick() {
  await downloadExcel(props.url, resolvedParams.value, props.filename || 'export.xlsx')
}
</script>

<template>
  <el-button type="primary" plain :disabled="disabled" @click="onClick">导出</el-button>
</template>

