<script setup lang="ts">
const emit = defineEmits<{
  (e: 'search'): void
  (e: 'reset'): void
}>()

defineProps<{
  loading?: boolean
}>()
</script>

<template>
  <el-card class="search-bar app-search-card">
    <el-form inline class="search-bar__form">
      <slot />
      <el-form-item class="search-bar__actions">
        <el-button type="primary" :loading="loading" @click="emit('search')">查询</el-button>
        <el-button plain @click="emit('reset')">重置</el-button>
      </el-form-item>
    </el-form>
  </el-card>
</template>

<style scoped lang="scss">
.search-bar {
  margin-bottom: $gap-module;
}

.search-bar :deep(.el-card__body) {
  padding: $padding-card;
}

.search-bar__form {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.search-bar__actions {
  margin-right: 0;
}
</style>
