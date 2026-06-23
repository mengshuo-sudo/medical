<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from 'vue'
import dayjs from 'dayjs'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import SearchBar from '@/components/common/SearchBar.vue'
import PaginationTable from '@/components/common/PaginationTable.vue'
import EditDialog from '@/components/common/EditDialog.vue'
import {
  createDoctor,
  createSchedule,
  deleteDoctor,
  deleteSchedule,
  getDoctorPage,
  getSchedulePage,
  updateDoctor,
  updateSchedule,
  type DoctorCreate,
  type DoctorOut,
  type ScheduleCreate,
  type ScheduleOut,
} from '@/api/doctor'
import { useUserStore } from '@/store/user'

const userStore = useUserStore()
const isAdmin = computed(() => userStore.role === 'admin')

const activeTab = ref<'doctor' | 'schedule'>('doctor')

const doctorQuery = reactive({
  keyword: '',
  real_name: '',
  department: '',
  title: '',
})
const doctorPage = ref(1)
const doctorPageSize = ref(10)
const doctorTotal = ref(0)
const doctorList = ref<DoctorOut[]>([])
const doctorLoading = ref(false)

async function fetchDoctorList() {
  doctorLoading.value = true
  try {
    const data = await getDoctorPage({
      page: doctorPage.value,
      page_size: doctorPageSize.value,
      keyword: doctorQuery.keyword || undefined,
      real_name: doctorQuery.real_name || undefined,
      department: doctorQuery.department || undefined,
      title: doctorQuery.title || undefined,
    })
    doctorList.value = data.list
    doctorTotal.value = data.total
    doctorPage.value = data.page
    doctorPageSize.value = data.page_size
  } finally {
    doctorLoading.value = false
  }
}

function onDoctorSearch() {
  doctorPage.value = 1
  fetchDoctorList()
}

function onDoctorReset() {
  doctorQuery.keyword = ''
  doctorQuery.real_name = ''
  doctorQuery.department = ''
  doctorQuery.title = ''
  doctorPage.value = 1
  fetchDoctorList()
}

const doctorDialogVisible = ref(false)
const doctorDialogTitle = ref('新增医生')
const doctorConfirmLoading = ref(false)
const doctorFormRef = ref<FormInstance>()
const doctorForm = reactive<DoctorCreate & { id?: number }>({
  real_name: '',
  department: '',
  title: '',
  phone: '',
  work_year: 0,
})

const doctorRules = reactive<FormRules>({
  real_name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  department: [{ required: true, message: '请输入科室', trigger: 'blur' }],
  title: [{ required: true, message: '请输入职称', trigger: 'blur' }],
  phone: [
    { required: true, message: '请输入手机号', trigger: 'blur' },
    { pattern: /^1\d{10}$/, message: '手机号格式不正确', trigger: 'blur' },
  ],
  work_year: [{ required: true, message: '请输入工龄', trigger: 'change' }],
})

function fillDoctorForm(row?: DoctorOut) {
  if (!row) {
    doctorForm.id = undefined
    doctorForm.real_name = ''
    doctorForm.department = ''
    doctorForm.title = ''
    doctorForm.phone = ''
    doctorForm.work_year = 0
    return
  }
  doctorForm.id = row.id
  doctorForm.real_name = row.real_name
  doctorForm.department = row.department
  doctorForm.title = row.title
  doctorForm.phone = row.phone
  doctorForm.work_year = row.work_year
}

function onDoctorAdd() {
  doctorDialogTitle.value = '新增医生'
  fillDoctorForm()
  doctorDialogVisible.value = true
}

function onDoctorEdit(row: DoctorOut) {
  doctorDialogTitle.value = '编辑医生'
  fillDoctorForm(row)
  doctorDialogVisible.value = true
}

async function onDoctorConfirm() {
  await doctorFormRef.value?.validate()
  doctorConfirmLoading.value = true
  try {
    if (doctorForm.id) {
      await updateDoctor(doctorForm.id, {
        real_name: doctorForm.real_name,
        department: doctorForm.department,
        title: doctorForm.title,
        phone: doctorForm.phone,
        work_year: doctorForm.work_year,
      })
      ElMessage.success('修改成功')
    } else {
      await createDoctor({
        real_name: doctorForm.real_name,
        department: doctorForm.department,
        title: doctorForm.title,
        phone: doctorForm.phone,
        work_year: doctorForm.work_year,
      })
      ElMessage.success('新增成功')
    }
    doctorDialogVisible.value = false
    fetchDoctorList()
    fetchAllDoctors()
  } finally {
    doctorConfirmLoading.value = false
  }
}

function onDoctorCancel() {
  doctorFormRef.value?.resetFields()
}

async function onDoctorDelete(row: DoctorOut) {
  await ElMessageBox.confirm(`确认删除医生「${row.real_name}」吗？`, '删除确认', {
    type: 'warning',
    confirmButtonText: '确认删除',
    cancelButtonText: '取消',
  })
  await deleteDoctor(row.id)
  ElMessage.success('删除成功')
  fetchDoctorList()
  fetchAllDoctors()
}

const allDoctors = ref<DoctorOut[]>([])
const allDoctorLoading = ref(false)

async function fetchAllDoctors() {
  allDoctorLoading.value = true
  try {
    const pageSize = 200
    const items: DoctorOut[] = []
    let page = 1
    while (true) {
      const data = await getDoctorPage({ page, page_size: pageSize })
      items.push(...data.list)
      if (items.length >= data.total || data.list.length < pageSize) break
      page += 1
    }
    allDoctors.value = items
  } finally {
    allDoctorLoading.value = false
  }
}

const doctorMap = computed(() => {
  const m = new Map<number, DoctorOut>()
  for (const d of allDoctors.value) m.set(d.id, d)
  return m
})

function getDoctorDisplay(doctorId: number) {
  const d = doctorMap.value.get(doctorId)
  if (!d) return `医生ID: ${doctorId}`
  return `${d.real_name}（${d.department} / ${d.title}）`
}

const scheduleQuery = reactive({
  duty_date: dayjs().format('YYYY-MM-DD'),
  department: '',
  doctor_id: undefined as number | undefined,
})
const schedulePage = ref(1)
const schedulePageSize = ref(10)
const scheduleTotal = ref(0)
const scheduleList = ref<ScheduleOut[]>([])
const scheduleLoading = ref(false)

async function fetchScheduleList() {
  scheduleLoading.value = true
  try {
    const data = await getSchedulePage({
      page: schedulePage.value,
      page_size: schedulePageSize.value,
      duty_date: scheduleQuery.duty_date || undefined,
      department: scheduleQuery.department || undefined,
      doctor_id: scheduleQuery.doctor_id || undefined,
    })
    scheduleList.value = data.list
    scheduleTotal.value = data.total
    schedulePage.value = data.page
    schedulePageSize.value = data.page_size
  } finally {
    scheduleLoading.value = false
  }
}

function onScheduleSearch() {
  schedulePage.value = 1
  fetchScheduleList()
}

function onScheduleReset() {
  scheduleQuery.duty_date = dayjs().format('YYYY-MM-DD')
  scheduleQuery.department = ''
  scheduleQuery.doctor_id = undefined
  schedulePage.value = 1
  fetchScheduleList()
}

const scheduleDialogVisible = ref(false)
const scheduleDialogTitle = ref('新增排班')
const scheduleConfirmLoading = ref(false)
const scheduleFormRef = ref<FormInstance>()
const scheduleForm = reactive<ScheduleCreate & { id?: number }>({
  doctor_id: 0,
  duty_date: dayjs().format('YYYY-MM-DD'),
  duty_period: '上午',
  room: '',
})

const dutyPeriodOptions = [
  { label: '上午', value: '上午' },
  { label: '下午', value: '下午' },
  { label: '晚上', value: '晚上' },
]

const scheduleRules = reactive<FormRules>({
  doctor_id: [{ required: true, message: '请选择医生', trigger: 'change' }],
  duty_date: [{ required: true, message: '请选择日期', trigger: 'change' }],
  duty_period: [{ required: true, message: '请选择时段', trigger: 'change' }],
  room: [{ required: true, message: '请输入诊室', trigger: 'blur' }],
})

function fillScheduleForm(row?: ScheduleOut) {
  if (!row) {
    scheduleForm.id = undefined
    scheduleForm.doctor_id = 0
    scheduleForm.duty_date = dayjs().format('YYYY-MM-DD')
    scheduleForm.duty_period = '上午'
    scheduleForm.room = ''
    return
  }
  scheduleForm.id = row.id
  scheduleForm.doctor_id = row.doctor_id
  scheduleForm.duty_date = row.duty_date
  scheduleForm.duty_period = row.duty_period
  scheduleForm.room = row.room
}

function onScheduleAdd() {
  scheduleDialogTitle.value = '新增排班'
  fillScheduleForm()
  scheduleDialogVisible.value = true
}

function onScheduleEdit(row: ScheduleOut) {
  scheduleDialogTitle.value = '修改排班'
  fillScheduleForm(row)
  scheduleDialogVisible.value = true
}

async function onScheduleDelete(row: ScheduleOut) {
  await ElMessageBox.confirm('确认取消该排班吗？', '取消确认', {
    type: 'warning',
    confirmButtonText: '确认取消',
    cancelButtonText: '返回',
  })
  await deleteSchedule(row.id)
  ElMessage.success('取消成功')
  fetchScheduleList()
}

const scheduleConflict = ref('')
let conflictSeq = 0

async function checkScheduleConflict() {
  scheduleConflict.value = ''
  if (!scheduleForm.doctor_id || !scheduleForm.duty_date || !scheduleForm.duty_period) return
  const seq = ++conflictSeq
  const data = await getSchedulePage({
    page: 1,
    page_size: 200,
    doctor_id: scheduleForm.doctor_id,
    duty_date: scheduleForm.duty_date,
  })
  if (seq !== conflictSeq) return
  const hit = data.list.find(
    (i) => i.duty_period === scheduleForm.duty_period && i.id !== scheduleForm.id,
  )
  if (hit) {
    scheduleConflict.value = '排班冲突：同一医生同一天同一时段不可重复排班'
  }
}

watch(
  () => [scheduleForm.doctor_id, scheduleForm.duty_date, scheduleForm.duty_period],
  () => {
    if (!scheduleDialogVisible.value) return
    checkScheduleConflict()
  },
)

async function onScheduleConfirm() {
  await scheduleFormRef.value?.validate()
  await checkScheduleConflict()
  if (scheduleConflict.value) {
    ElMessage.warning(scheduleConflict.value)
    return
  }

  scheduleConfirmLoading.value = true
  try {
    if (scheduleForm.id) {
      await updateSchedule(scheduleForm.id, {
        doctor_id: scheduleForm.doctor_id,
        duty_date: scheduleForm.duty_date,
        duty_period: scheduleForm.duty_period,
        room: scheduleForm.room,
      })
      ElMessage.success('修改成功')
    } else {
      await createSchedule({
        doctor_id: scheduleForm.doctor_id,
        duty_date: scheduleForm.duty_date,
        duty_period: scheduleForm.duty_period,
        room: scheduleForm.room,
      })
      ElMessage.success('新增成功')
    }
    scheduleDialogVisible.value = false
    fetchScheduleList()
  } finally {
    scheduleConfirmLoading.value = false
  }
}

function onScheduleCancel() {
  scheduleFormRef.value?.resetFields()
  scheduleConflict.value = ''
}

function formatTime(v: string) {
  if (!v) return '-'
  return dayjs(v).format('YYYY-MM-DD HH:mm')
}

function formatDate(v: string) {
  if (!v) return '-'
  return dayjs(v).format('YYYY-MM-DD')
}

onMounted(async () => {
  await Promise.all([fetchDoctorList(), fetchAllDoctors()])
  fetchScheduleList()
})
</script>

<template>
  <el-card>
    <template #header>
      <div class="app-card-header">
        <span class="app-card-title">医生管理</span>
      </div>
    </template>

    <el-tabs v-model="activeTab">
      <el-tab-pane label="医生信息" name="doctor">
        <SearchBar @search="onDoctorSearch" @reset="onDoctorReset">
          <el-form-item label="关键词">
            <el-input v-model="doctorQuery.keyword" placeholder="姓名/手机号/科室/职称" clearable class="w-280" />
          </el-form-item>
          <el-form-item label="姓名">
            <el-input v-model="doctorQuery.real_name" placeholder="医生姓名" clearable class="w-220" />
          </el-form-item>
          <el-form-item label="科室">
            <el-input v-model="doctorQuery.department" placeholder="科室" clearable class="w-220" />
          </el-form-item>
          <el-form-item label="职称">
            <el-input v-model="doctorQuery.title" placeholder="职称" clearable class="w-220" />
          </el-form-item>
        </SearchBar>

        <PaginationTable
          title="医生列表"
          :list="doctorList"
          :total="doctorTotal"
          :page="doctorPage"
          :page-size="doctorPageSize"
          :loading="doctorLoading"
          @update:page="
            (v) => {
              doctorPage = v
              fetchDoctorList()
            }
          "
          @update:page-size="
            (v) => {
              doctorPageSize = v
              doctorPage = 1
              fetchDoctorList()
            }
          "
        >
          <template #header-extra>
            <el-button v-if="isAdmin" type="primary" @click="onDoctorAdd">新增医生</el-button>
          </template>

          <el-table-column prop="id" label="ID" width="80" />
          <el-table-column prop="real_name" label="姓名" width="140" />
          <el-table-column prop="department" label="科室" width="160" show-overflow-tooltip />
          <el-table-column prop="title" label="职称" width="160" show-overflow-tooltip />
          <el-table-column prop="phone" label="手机号" width="140" />
          <el-table-column prop="work_year" label="工龄" width="90" />
          <el-table-column label="创建时间" width="170">
            <template #default="{ row }">{{ formatTime(row.create_time) }}</template>
          </el-table-column>
          <el-table-column label="操作" width="160" align="right">
            <template #default="{ row }">
              <el-button v-if="isAdmin" type="primary" link @click="onDoctorEdit(row)">编辑</el-button>
              <el-button v-if="isAdmin" type="danger" link @click="onDoctorDelete(row)">删除</el-button>
            </template>
          </el-table-column>
        </PaginationTable>

        <EditDialog
          v-model="doctorDialogVisible"
          :title="doctorDialogTitle"
          :confirm-loading="doctorConfirmLoading"
          @confirm="onDoctorConfirm"
          @cancel="onDoctorCancel"
        >
          <el-form
            ref="doctorFormRef"
            :model="doctorForm"
            :rules="doctorRules"
            label-width="90px"
            label-position="left"
            class="app-form--two-column"
          >
            <el-form-item label="姓名" prop="real_name">
              <el-input v-model="doctorForm.real_name" maxlength="50" show-word-limit />
            </el-form-item>
            <el-form-item label="科室" prop="department">
              <el-input v-model="doctorForm.department" maxlength="50" show-word-limit />
            </el-form-item>
            <el-form-item label="职称" prop="title">
              <el-input v-model="doctorForm.title" maxlength="50" show-word-limit />
            </el-form-item>
            <el-form-item label="手机号" prop="phone">
              <el-input v-model="doctorForm.phone" maxlength="11" />
            </el-form-item>
            <el-form-item label="工龄" prop="work_year">
              <el-input-number v-model="doctorForm.work_year" :min="0" :max="80" class="w-220" />
            </el-form-item>
          </el-form>
        </EditDialog>
      </el-tab-pane>

      <el-tab-pane label="排班管理" name="schedule">
        <SearchBar @search="onScheduleSearch" @reset="onScheduleReset">
          <el-form-item label="日期">
            <el-date-picker
              v-model="scheduleQuery.duty_date"
              type="date"
              value-format="YYYY-MM-DD"
              format="YYYY-MM-DD"
              class="w-220"
            />
          </el-form-item>
          <el-form-item label="科室">
            <el-input v-model="scheduleQuery.department" placeholder="按科室筛选" clearable class="w-220" />
          </el-form-item>
          <el-form-item label="医生">
            <el-select
              v-model="scheduleQuery.doctor_id"
              filterable
              clearable
              placeholder="可选"
              class="w-280"
              :loading="allDoctorLoading"
            >
              <el-option v-for="d in allDoctors" :key="d.id" :label="getDoctorDisplay(d.id)" :value="d.id" />
            </el-select>
          </el-form-item>
        </SearchBar>

        <PaginationTable
          title="排班列表"
          :list="scheduleList"
          :total="scheduleTotal"
          :page="schedulePage"
          :page-size="schedulePageSize"
          :loading="scheduleLoading"
          @update:page="
            (v) => {
              schedulePage = v
              fetchScheduleList()
            }
          "
          @update:page-size="
            (v) => {
              schedulePageSize = v
              schedulePage = 1
              fetchScheduleList()
            }
          "
        >
          <template #header-extra>
            <el-button v-if="isAdmin" type="primary" @click="onScheduleAdd">新增排班</el-button>
          </template>

          <el-table-column prop="id" label="ID" width="80" />
          <el-table-column prop="duty_date" label="日期" width="120">
            <template #default="{ row }">{{ formatDate(row.duty_date) }}</template>
          </el-table-column>
          <el-table-column prop="duty_period" label="时段" width="100" />
          <el-table-column label="医生" min-width="220" show-overflow-tooltip>
            <template #default="{ row }">{{ getDoctorDisplay(row.doctor_id) }}</template>
          </el-table-column>
          <el-table-column prop="room" label="诊室" width="160" show-overflow-tooltip />
          <el-table-column label="创建时间" width="170">
            <template #default="{ row }">{{ formatTime(row.create_time) }}</template>
          </el-table-column>
          <el-table-column label="操作" width="160" align="right">
            <template #default="{ row }">
              <el-button v-if="isAdmin" type="primary" link @click="onScheduleEdit(row)">修改</el-button>
              <el-button v-if="isAdmin" type="danger" link @click="onScheduleDelete(row)">取消</el-button>
            </template>
          </el-table-column>
        </PaginationTable>

        <EditDialog
          v-model="scheduleDialogVisible"
          :title="scheduleDialogTitle"
          :confirm-loading="scheduleConfirmLoading"
          @confirm="onScheduleConfirm"
          @cancel="onScheduleCancel"
        >
          <el-form ref="scheduleFormRef" :model="scheduleForm" :rules="scheduleRules" label-width="90px" label-position="left">
            <el-form-item label="医生" prop="doctor_id">
              <el-select
                v-model="scheduleForm.doctor_id"
                filterable
                placeholder="请选择医生"
                class="w-320"
                :loading="allDoctorLoading"
              >
                <el-option v-for="d in allDoctors" :key="d.id" :label="getDoctorDisplay(d.id)" :value="d.id" />
              </el-select>
            </el-form-item>
            <el-form-item label="日期" prop="duty_date">
              <el-date-picker
                v-model="scheduleForm.duty_date"
                type="date"
                value-format="YYYY-MM-DD"
                format="YYYY-MM-DD"
                class="w-220"
              />
            </el-form-item>
            <el-form-item label="时段" prop="duty_period">
              <el-select v-model="scheduleForm.duty_period" class="w-220">
                <el-option v-for="p in dutyPeriodOptions" :key="p.value" :label="p.label" :value="p.value" />
              </el-select>
            </el-form-item>
            <el-form-item label="诊室" prop="room">
              <el-input v-model="scheduleForm.room" maxlength="30" show-word-limit class="w-320" />
            </el-form-item>
            <el-form-item v-if="scheduleConflict">
              <el-alert :title="scheduleConflict" type="warning" :closable="false" />
            </el-form-item>
          </el-form>
        </EditDialog>
      </el-tab-pane>
    </el-tabs>
  </el-card>
</template>

