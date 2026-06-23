<script setup lang="ts">
import dayjs from 'dayjs'
import { onMounted, reactive, ref } from 'vue'
import PaginationTable from '@/components/common/PaginationTable.vue'
import SearchBar from '@/components/common/SearchBar.vue'
import { getMySchedulePage, type ScheduleOut } from '@/api/doctor'

const query = reactive({
  duty_date: dayjs().format('YYYY-MM-DD'),
})

const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const list = ref<ScheduleOut[]>([])
const scheduleLoading = ref(false)

async function fetchSchedules() {
  scheduleLoading.value = true
  try {
    const data = await getMySchedulePage({
      page: page.value,
      pageSize: pageSize.value,
      duty_date: query.duty_date || undefined,
    })
    list.value = data.list
    total.value = data.total
    page.value = data.page
    pageSize.value = data.pageSize
  } finally {
    scheduleLoading.value = false
  }
}

function onSearch() {
  page.value = 1
  fetchSchedules()
}

function onReset() {
  query.duty_date = dayjs().format('YYYY-MM-DD')
  page.value = 1
  fetchSchedules()
}

function onPageChange(value: number) {
  page.value = value
  fetchSchedules()
}

function onPageSizeChange(value: number) {
  pageSize.value = value
  page.value = 1
  fetchSchedules()
}

function formatTime(value: string) {
  if (!value) return '-'
  return dayjs(value).format('YYYY-MM-DD HH:mm')
}

function formatDate(value: string) {
  if (!value) return '-'
  return dayjs(value).format('YYYY-MM-DD')
}

onMounted(() => {
  fetchSchedules()
})
</script>

<template>
  <div class="doctor-workbench">
    <SearchBar :loading="scheduleLoading" @search="onSearch" @reset="onReset">
      <el-form-item label="排班日期">
        <el-date-picker
          v-model="query.duty_date"
          type="date"
          value-format="YYYY-MM-DD"
          format="YYYY-MM-DD"
          class="w-220"
        />
      </el-form-item>
    </SearchBar>

    <PaginationTable
      title="我的排班"
      :list="list"
      :total="total"
      :page="page"
      :page-size="pageSize"
      :loading="scheduleLoading"
      @update:page="onPageChange"
      @update:page-size="onPageSizeChange"
    >
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column label="日期" width="130">
        <template #default="{ row }">{{ formatDate(row.duty_date) }}</template>
      </el-table-column>
      <el-table-column prop="duty_period" label="时段" width="120" />
      <el-table-column prop="doctor_department" label="科室" width="140" />
      <el-table-column prop="room" label="诊室" min-width="180" />
      <el-table-column label="创建时间" width="180">
        <template #default="{ row }">{{ formatTime(row.create_time) }}</template>
      </el-table-column>
    </PaginationTable>
  </div>
</template>

<style scoped lang="scss">
.doctor-workbench {
  display: grid;
  gap: 20px;
}
</style>
