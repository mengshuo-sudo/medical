<script setup lang="ts">
const props = defineProps<{
  modelValue: boolean
  title: string
  width?: string
  confirmLoading?: boolean
}>()

const emit = defineEmits<{
  (e: 'update:modelValue', v: boolean): void
  (e: 'confirm'): void
  (e: 'cancel'): void
}>()

function close() {
  emit('update:modelValue', false)
}

function onCancel() {
  emit('cancel')
  close()
}

function onConfirm() {
  emit('confirm')
}
</script>

<template>
  <el-dialog
    class="app-dialog"
    :model-value="props.modelValue"
    :title="title"
    :width="width || '60%'"
    append-to-body
    destroy-on-close
    @close="close"
  >
    <slot />
    <template #footer>
      <slot name="footer">
        <el-button @click="onCancel">取消</el-button>
        <el-button type="primary" :loading="confirmLoading" @click="onConfirm">确认</el-button>
      </slot>
    </template>
  </el-dialog>
</template>

<style scoped lang="scss">
.app-dialog :deep(.el-dialog) {
  max-width: 1000px;
  border-radius: $radius-dialog;
}

.app-dialog :deep(.el-dialog__header) {
  font-weight: 700;
}

.app-dialog :deep(.el-dialog__body) {
  padding: $padding-card;
}
</style>
