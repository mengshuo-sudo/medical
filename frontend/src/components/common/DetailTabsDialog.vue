<script setup lang="ts">
const props = withDefaults(
  defineProps<{
    modelValue: boolean
    title: string
    width?: string
    activeName?: string
    loading?: boolean
  }>(),
  {
    width: '70%',
    activeName: 'basic',
    loading: false,
  },
)

const emit = defineEmits<{
  (e: 'update:modelValue', value: boolean): void
  (e: 'update:activeName', value: string): void
}>()

function close() {
  emit('update:modelValue', false)
}
</script>

<template>
  <el-dialog
    class="app-dialog"
    :model-value="props.modelValue"
    :title="props.title"
    :width="props.width"
    append-to-body
    destroy-on-close
    @close="close"
  >
    <div v-loading="props.loading" class="detail-tabs-dialog">
      <el-tabs :model-value="props.activeName" @update:model-value="(v: string | number) => emit('update:activeName', String(v))">
        <slot />
      </el-tabs>
    </div>
  </el-dialog>
</template>

<style scoped lang="scss">
.detail-tabs-dialog {
  min-height: 240px;
}
</style>
