<script setup lang="ts">
defineProps<{
  title?: string
  list: any[]
  total: number
  page: number
  pageSize: number
  loading?: boolean
  rowClassName?: string | ((data: { row: any; rowIndex: number }) => string)
}>()

const emit = defineEmits<{
  (e: 'update:page', v: number): void
  (e: 'update:pageSize', v: number): void
  (e: 'selection-change', v: any[]): void
}>()
</script>

<template>
  <el-card class="pagination-table">
    <template v-if="title || $slots['header-extra']" #header>
      <div class="app-card-header">
        <span v-if="title" class="app-card-title">{{ title }}</span>
        <div v-else />
        <div class="pagination-table__header-extra">
          <slot name="header-tools" />
          <slot name="header-extra" />
        </div>
      </div>
    </template>
    <el-table
      :data="list"
      border
      stripe
      class="pagination-table__table app-table"
      :loading="loading"
      :row-class-name="rowClassName"
      @selection-change="(v: any[]) => emit('selection-change', v)"
    >
      <slot />
    </el-table>
    <div class="app-pagination">
      <el-pagination
        background
        layout="total, sizes, prev, pager, next"
        :total="total"
        :page-size="pageSize"
        :current-page="page"
        @update:page-size="(v: number) => emit('update:pageSize', v)"
        @update:current-page="(v: number) => emit('update:page', v)"
      />
    </div>
  </el-card>
</template>

<style scoped lang="scss">
.pagination-table :deep(.el-card__body) {
  padding: $padding-card;
}

.pagination-table__table {
  width: 100%;
}

.pagination-table__header-extra {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
</style>
