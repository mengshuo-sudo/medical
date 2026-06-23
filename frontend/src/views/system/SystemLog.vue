<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import dayjs from 'dayjs'
import SearchBar from '@/components/common/SearchBar.vue'
import PaginationTable from '@/components/common/PaginationTable.vue'
import { getLogPage, type LogOut } from '@/api/log'

const query = reactive({
  keyword: '',
  operate_type: '',
  dateRange: [] as string[],
})

const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const list = ref<LogOut[]>([])
const loading = ref(false)

async function fetchList() {
  loading.value = true
  try {
    const data = await getLogPage({
      page: page.value,
      pageSize: pageSize.value,
      keyword: query.keyword || undefined,
      operate_type: query.operate_type || undefined,
      start_date: query.dateRange[0] || undefined,
      end_date: query.dateRange[1] || undefined,
    })
    list.value = data.list
    total.value = data.total
    page.value = data.page
    pageSize.value = data.pageSize
  } finally {
    loading.value = false
  }
}

function onSearch() {
  page.value = 1
  fetchList()
}

function onReset() {
  query.keyword = ''
  query.operate_type = ''
  query.dateRange = []
  page.value = 1
  fetchList()
}

function formatTime(value: string) {
  if (!value) return '-'
  return dayjs(value).format('YYYY-MM-DD HH:mm:ss')
}

onMounted(() => {
  fetchList()
})
</script>

<template>
  <SearchBar :loading="loading" @search="onSearch" @reset="onReset">
    <el-form-item label="关键词">
      <el-input v-model="query.keyword" placeholder="操作内容 / 操作人" clearable class="w-280" />
    </el-form-item>
    <el-form-item label="操作类型">
      <el-select v-model="query.operate_type" clearable class="w-220">
        <el-option label="登录" value="登录" />
        <el-option label="注册" value="注册" />
        <el-option label="新增" value="新增" />
        <el-option label="修改" value="修改" />
        <el-option label="删除" value="删除" />
      </el-select>
    </el-form-item>
    <el-form-item label="操作日期">
      <el-date-picker
        v-model="query.dateRange"
        type="daterange"
        range-separator="至"
        start-placeholder="开始日期"
        end-placeholder="结束日期"
        format="YYYY-MM-DD"
        value-format="YYYY-MM-DD"
      />
    </el-form-item>
  </SearchBar>

  <PaginationTable
    title="系统日志"
    :list="list"
    :total="total"
    :page="page"
    :page-size="pageSize"
    :loading="loading"
    @update:page="
      (v) => {
        page = v
        fetchList()
      }
    "
    @update:page-size="
      (v) => {
        pageSize = v
        page = 1
        fetchList()
      }
    "
  >
    <el-table-column prop="id" label="ID" width="80" />
    <el-table-column label="操作人" min-width="160">
      <template #default="{ row }">
        <div>{{ row.real_name || '-' }}</div>
        <div class="log-user">@{{ row.username || '-' }}</div>
      </template>
    </el-table-column>
    <el-table-column prop="operate_type" label="类型" width="110">
      <template #default="{ row }">
        <el-tag
          :type="
            row.operate_type === '删除'
              ? 'danger'
              : row.operate_type === '修改'
                ? 'warning'
                : row.operate_type === '登录'
                  ? 'success'
                  : 'primary'
          "
        >
          {{ row.operate_type }}
        </el-tag>
      </template>
    </el-table-column>
    <el-table-column prop="content" label="操作内容" min-width="320" show-overflow-tooltip />
    <el-table-column prop="ip" label="IP" width="150" />
    <el-table-column label="操作时间" width="180">
      <template #default="{ row }">{{ formatTime(row.operate_time) }}</template>
    </el-table-column>
  </PaginationTable>
</template>

<style scoped lang="scss">
.log-user {
  margin-top: 4px;
  font-size: 12px;
  color: var(--app-text-secondary);
}
</style>
