<script setup lang="ts">
import { ref } from 'vue'
import { ElMessageBox } from 'element-plus'

const props = withDefaults(
  defineProps<{
    text?: string
    confirmText?: string
    confirmButtonText?: string
    cancelButtonText?: string
    type?: 'danger' | 'warning' | 'primary'
    disabled?: boolean
    loading?: boolean
  }>(),
  {
    text: '删除',
    confirmText: '确认执行此操作吗？',
    confirmButtonText: '确认',
    cancelButtonText: '取消',
    type: 'danger',
    disabled: false,
    loading: false,
  },
)

const emit = defineEmits<{
  (e: 'confirm'): void | Promise<void>
}>()

const innerLoading = ref(false)

async function handleClick() {
  if (props.disabled || props.loading || innerLoading.value) return

  await ElMessageBox.confirm(props.confirmText, '操作确认', {
    type: 'warning',
    confirmButtonText: props.confirmButtonText,
    cancelButtonText: props.cancelButtonText,
  })

  innerLoading.value = true
  try {
    await emit('confirm')
  } catch {
    return
  } finally {
    innerLoading.value = false
  }
}
</script>

<template>
  <el-button
    :type="type"
    link
    :disabled="disabled"
    :loading="loading || innerLoading"
    @click="handleClick"
  >
    <slot>{{ text }}</slot>
  </el-button>
</template>
