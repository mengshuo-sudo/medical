<script setup lang="ts">
import dayjs from 'dayjs'
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import ConfirmDangerButton from '@/components/common/ConfirmDangerButton.vue'
import EditDialog from '@/components/common/EditDialog.vue'
import PaginationTable from '@/components/common/PaginationTable.vue'
import SearchBar from '@/components/common/SearchBar.vue'
import {
  createDoctor,
  createSchedule,
  deleteDoctor,
  deleteSchedule,
  disableDoctorAccount,
  enableDoctorAccount,
  getDoctorPage,
  getSchedulePage,
  unbindDoctorAccount,
  updateDoctor,
  updateSchedule,
  type DoctorCreate,
  type DoctorOut,
  type ScheduleCreate,
  type ScheduleOut,
} from '@/api/doctor'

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
      pageSize: doctorPageSize.value,
      keyword: doctorQuery.keyword || undefined,
      real_name: doctorQuery.real_name || undefined,
      department: doctorQuery.department || undefined,
      title: doctorQuery.title || undefined,
    })
    doctorList.value = data.list
    doctorTotal.value = data.total
    doctorPage.value = data.page
    doctorPageSize.value = data.pageSize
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

function onDoctorPageChange(value: number) {
  doctorPage.value = value
  fetchDoctorList()
}

function onDoctorPageSizeChange(value: number) {
  doctorPageSize.value = value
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
  real_name: [
    { required: true, message: '请输入医生姓名', trigger: 'blur' },
    { min: 2, max: 20, message: '医生姓名长度应为 2-20 个字符', trigger: 'blur' },
  ],
  department: [{ required: true, message: '请输入所属科室', trigger: 'blur' }],
  title: [{ required: true, message: '请输入职称', trigger: 'blur' }],
  phone: [
    { required: true, message: '请输入联系电话', trigger: 'blur' },
    { pattern: /^1\d{10}$/, message: '请输入正确的 11 位手机号', trigger: 'blur' },
  ],
  work_year: [{ required: true, message: '请输入从业年限', trigger: 'change' }],
})

function fillDoctorForm(row?: DoctorOut) {
  doctorForm.id = row?.id
  doctorForm.real_name = row?.real_name || ''
  doctorForm.department = row?.department || ''
  doctorForm.title = row?.title || ''
  doctorForm.phone = row?.phone || ''
  doctorForm.work_year = row?.work_year ?? 0
}

function openDoctorAdd() {
  doctorDialogTitle.value = '新增医生'
  fillDoctorForm()
  doctorDialogVisible.value = true
}

function openDoctorEdit(row: DoctorOut) {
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
      ElMessage.success('医生信息已更新')
    } else {
      await createDoctor({
        real_name: doctorForm.real_name,
        department: doctorForm.department,
        title: doctorForm.title,
        phone: doctorForm.phone,
        work_year: doctorForm.work_year,
      })
      ElMessage.success('医生已新增')
      await fetchDoctorOptions()
    }
    doctorDialogVisible.value = false
    fetchDoctorList()
  } finally {
    doctorConfirmLoading.value = false
  }
}

function onDoctorDialogCancel() {
  doctorFormRef.value?.resetFields()
}

async function onDeleteDoctor(row: DoctorOut) {
  try {
    await deleteDoctor(row.id)
    ElMessage.success('医生已删除')
    await Promise.all([fetchDoctorList(), fetchDoctorOptions()])
  } catch {
    return
  }
}

async function onDisableDoctor(row: DoctorOut) {
  try {
    await disableDoctorAccount(row.id)
    ElMessage.success('医生账号已停用')
    fetchDoctorList()
  } catch {
    return
  }
}

async function onEnableDoctor(row: DoctorOut) {
  try {
    await enableDoctorAccount(row.id)
    ElMessage.success('医生账号已启用')
    fetchDoctorList()
  } catch {
    return
  }
}

async function onUnbindDoctor(row: DoctorOut) {
  try {
    await unbindDoctorAccount(row.id)
    ElMessage.success('医生账号已解绑')
    fetchDoctorList()
  } catch {
    return
  }
}

const allDoctors = ref<DoctorOut[]>([])
const allDoctorLoading = ref(false)

async function fetchDoctorOptions() {
  allDoctorLoading.value = true
  try {
    const data = await getDoctorPage({
      page: 1,
      pageSize: 200,
    })
    allDoctors.value = data.list
  } finally {
    allDoctorLoading.value = false
  }
}

const doctorMap = computed(() => {
  return new Map(allDoctors.value.map((doctor) => [doctor.id, doctor]))
})

function getDoctorDisplay(doctorId: number) {
  const doctor = doctorMap.value.get(doctorId)
  if (!doctor) return `医生ID：${doctorId}`
  return `${doctor.real_name}（${doctor.department} / ${doctor.title}）`
}

function formatAccountStatus(row: DoctorOut) {
  if (!row.has_account) return '未绑定'
  return row.account_status === 'disabled' ? '已停用' : '已启用'
}

const scheduleQuery = reactive({
  doctor_id: undefined as number | undefined,
  duty_date: '',
  department: '',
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
      pageSize: schedulePageSize.value,
      doctor_id: scheduleQuery.doctor_id,
      duty_date: scheduleQuery.duty_date || undefined,
      department: scheduleQuery.department || undefined,
    })
    scheduleList.value = data.list
    scheduleTotal.value = data.total
    schedulePage.value = data.page
    schedulePageSize.value = data.pageSize
  } finally {
    scheduleLoading.value = false
  }
}

function onScheduleSearch() {
  schedulePage.value = 1
  fetchScheduleList()
}

function onScheduleReset() {
  scheduleQuery.doctor_id = undefined
  scheduleQuery.duty_date = ''
  scheduleQuery.department = ''
  schedulePage.value = 1
  fetchScheduleList()
}

function onSchedulePageChange(value: number) {
  schedulePage.value = value
  fetchScheduleList()
}

function onSchedulePageSizeChange(value: number) {
  schedulePageSize.value = value
  schedulePage.value = 1
  fetchScheduleList()
}

type ScheduleForm = Omit<ScheduleCreate, 'doctor_id'> & {
  id?: number
  doctor_id: number | null
}

const dutyPeriodOptions = ['上午', '下午', '晚上']

const scheduleDialogVisible = ref(false)
const scheduleDialogTitle = ref('新增排班')
const scheduleConfirmLoading = ref(false)
const scheduleFormRef = ref<FormInstance>()
const scheduleForm = reactive<ScheduleForm>({
  doctor_id: null,
  duty_date: dayjs().format('YYYY-MM-DD'),
  duty_period: '上午',
  room: '',
})

const positiveIdValidator = (_rule: unknown, value: number | null, callback: (error?: Error) => void) => {
  if (typeof value !== 'number' || value < 1) {
    callback(new Error('请选择医生'))
    return
  }
  callback()
}

const scheduleRules = reactive<FormRules>({
  doctor_id: [{ validator: positiveIdValidator, trigger: 'change' }],
  duty_date: [{ required: true, message: '请选择排班日期', trigger: 'change' }],
  duty_period: [{ required: true, message: '请选择值班时段', trigger: 'change' }],
  room: [{ required: true, message: '请输入诊室', trigger: 'blur' }],
})

function fillScheduleForm(row?: ScheduleOut) {
  scheduleForm.id = row?.id
  scheduleForm.doctor_id = row?.doctor_id ?? null
  scheduleForm.duty_date = row?.duty_date || dayjs().format('YYYY-MM-DD')
  scheduleForm.duty_period = row?.duty_period || '上午'
  scheduleForm.room = row?.room || ''
}

function openScheduleAdd() {
  scheduleDialogTitle.value = '新增排班'
  fillScheduleForm()
  scheduleDialogVisible.value = true
}

function openScheduleEdit(row: ScheduleOut) {
  scheduleDialogTitle.value = '编辑排班'
  fillScheduleForm(row)
  scheduleDialogVisible.value = true
}

async function checkScheduleConflict() {
  if (!scheduleForm.doctor_id || !scheduleForm.duty_date || !scheduleForm.duty_period) {
    return false
  }

  const data = await getSchedulePage(
    {
      page: 1,
      pageSize: 200,
      doctor_id: scheduleForm.doctor_id,
      duty_date: scheduleForm.duty_date,
    },
    { showLoading: false },
  )

  return data.list.some(
    (item) => item.duty_period === scheduleForm.duty_period && item.id !== scheduleForm.id,
  )
}

async function onScheduleConfirm() {
  await scheduleFormRef.value?.validate()
  if (!scheduleForm.doctor_id) return

  const hasConflict = await checkScheduleConflict()
  if (hasConflict) {
    ElMessage.warning('该医生在同一天的同一时段已存在排班')
    return
  }

  scheduleConfirmLoading.value = true
  try {
    const payload: ScheduleCreate = {
      doctor_id: scheduleForm.doctor_id,
      duty_date: scheduleForm.duty_date,
      duty_period: scheduleForm.duty_period,
      room: scheduleForm.room,
    }

    if (scheduleForm.id) {
      await updateSchedule(scheduleForm.id, payload)
      ElMessage.success('排班已更新')
    } else {
      await createSchedule(payload)
      ElMessage.success('排班已新增')
    }
    scheduleDialogVisible.value = false
    fetchScheduleList()
  } finally {
    scheduleConfirmLoading.value = false
  }
}

function onScheduleDialogCancel() {
  scheduleFormRef.value?.resetFields()
}

async function onDeleteSchedule(row: ScheduleOut) {
  try {
    await deleteSchedule(row.id)
    ElMessage.success('排班已删除')
    fetchScheduleList()
  } catch {
    return
  }
}

function formatTime(value: string) {
  if (!value) return '-'
  return dayjs(value).format('YYYY-MM-DD HH:mm')
}

function formatDate(value: string) {
  if (!value) return '-'
  return dayjs(value).format('YYYY-MM-DD')
}

onMounted(async () => {
  await Promise.all([fetchDoctorList(), fetchDoctorOptions(), fetchScheduleList()])
})
</script>

<template>
  <div class="doctor-manage">
    <el-card class="app-tabs-card">
      <el-tabs v-model="activeTab">
        <el-tab-pane label="医生管理" name="doctor">
          <SearchBar :loading="doctorLoading" @search="onDoctorSearch" @reset="onDoctorReset">
            <el-form-item label="关键字">
              <el-input
                v-model="doctorQuery.keyword"
                placeholder="姓名 / 手机号 / 科室 / 职称"
                clearable
                class="w-280"
              />
            </el-form-item>
            <el-form-item label="姓名">
              <el-input v-model="doctorQuery.real_name" placeholder="医生姓名" clearable class="w-220" />
            </el-form-item>
            <el-form-item label="科室">
              <el-input v-model="doctorQuery.department" placeholder="所属科室" clearable class="w-220" />
            </el-form-item>
            <el-form-item label="职称">
              <el-input v-model="doctorQuery.title" placeholder="医生职称" clearable class="w-220" />
            </el-form-item>
          </SearchBar>

          <PaginationTable
            title="医生列表"
            :list="doctorList"
            :total="doctorTotal"
            :page="doctorPage"
            :page-size="doctorPageSize"
            :loading="doctorLoading"
            @update:page="onDoctorPageChange"
            @update:page-size="onDoctorPageSizeChange"
          >
            <template #header-extra>
              <el-button type="primary" @click="openDoctorAdd">新增医生</el-button>
            </template>

            <el-table-column prop="id" label="ID" width="80" />
            <el-table-column prop="real_name" label="姓名" min-width="120" />
            <el-table-column prop="department" label="科室" min-width="120" />
            <el-table-column prop="title" label="职称" min-width="120" />
            <el-table-column prop="phone" label="联系电话" width="140" />
            <el-table-column prop="work_year" label="从业年限" width="100" />
            <el-table-column label="账号状态" width="110">
              <template #default="{ row }">
                <el-tag :type="row.has_account ? (row.account_status === 'disabled' ? 'warning' : 'success') : 'info'">
                  {{ formatAccountStatus(row) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="创建时间" width="170">
              <template #default="{ row }">{{ formatTime(row.create_time) }}</template>
            </el-table-column>
            <el-table-column label="操作" min-width="320" align="right" fixed="right">
              <template #default="{ row }">
                <el-button type="primary" link @click="openDoctorEdit(row)">编辑</el-button>
                <el-button
                  v-if="row.has_account && row.account_status === 'enabled'"
                  type="warning"
                  link
                  @click="onDisableDoctor(row)"
                >
                  停用账号
                </el-button>
                <el-button
                  v-if="row.has_account && row.account_status === 'disabled'"
                  type="success"
                  link
                  @click="onEnableDoctor(row)"
                >
                  启用账号
                </el-button>
                <el-button v-if="row.has_account" type="warning" link @click="onUnbindDoctor(row)">解绑账号</el-button>
                <ConfirmDangerButton
                  text="删除"
                  confirm-text="确认删除该医生吗？删除后不可恢复。"
                  @confirm="onDeleteDoctor(row)"
                />
              </template>
            </el-table-column>
          </PaginationTable>
        </el-tab-pane>

        <el-tab-pane label="排班管理" name="schedule">
          <SearchBar :loading="scheduleLoading" @search="onScheduleSearch" @reset="onScheduleReset">
            <el-form-item label="医生">
              <el-select
                v-model="scheduleQuery.doctor_id"
                filterable
                clearable
                class="w-320"
                :loading="allDoctorLoading"
              >
                <el-option
                  v-for="doctor in allDoctors"
                  :key="doctor.id"
                  :label="getDoctorDisplay(doctor.id)"
                  :value="doctor.id"
                />
              </el-select>
            </el-form-item>
            <el-form-item label="排班日期">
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
          </SearchBar>

          <PaginationTable
            title="排班列表"
            :list="scheduleList"
            :total="scheduleTotal"
            :page="schedulePage"
            :page-size="schedulePageSize"
            :loading="scheduleLoading"
            @update:page="onSchedulePageChange"
            @update:page-size="onSchedulePageSizeChange"
          >
            <template #header-extra>
              <el-button type="primary" @click="openScheduleAdd">新增排班</el-button>
            </template>

            <el-table-column prop="id" label="ID" width="80" />
            <el-table-column label="医生" min-width="220" show-overflow-tooltip>
              <template #default="{ row }">{{ getDoctorDisplay(row.doctor_id) }}</template>
            </el-table-column>
            <el-table-column label="排班日期" width="120">
              <template #default="{ row }">{{ formatDate(row.duty_date) }}</template>
            </el-table-column>
            <el-table-column prop="duty_period" label="值班时段" width="100" />
            <el-table-column prop="doctor_department" label="科室" width="120" />
            <el-table-column prop="room" label="诊室" min-width="140" />
            <el-table-column label="创建时间" width="170">
              <template #default="{ row }">{{ formatTime(row.create_time) }}</template>
            </el-table-column>
            <el-table-column label="操作" width="160" align="right">
              <template #default="{ row }">
                <el-button type="primary" link @click="openScheduleEdit(row)">编辑</el-button>
                <ConfirmDangerButton
                  text="删除"
                  confirm-text="确认删除该排班吗？"
                  @confirm="onDeleteSchedule(row)"
                />
              </template>
            </el-table-column>
          </PaginationTable>
        </el-tab-pane>
      </el-tabs>
    </el-card>

    <EditDialog
      v-model="doctorDialogVisible"
      :title="doctorDialogTitle"
      :confirm-loading="doctorConfirmLoading"
      @confirm="onDoctorConfirm"
      @cancel="onDoctorDialogCancel"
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
          <el-input v-model="doctorForm.real_name" maxlength="20" />
        </el-form-item>
        <el-form-item label="科室" prop="department">
          <el-input v-model="doctorForm.department" maxlength="50" />
        </el-form-item>
        <el-form-item label="职称" prop="title">
          <el-input v-model="doctorForm.title" maxlength="50" />
        </el-form-item>
        <el-form-item label="联系电话" prop="phone">
          <el-input v-model="doctorForm.phone" maxlength="11" />
        </el-form-item>
        <el-form-item label="从业年限" prop="work_year">
          <el-input-number v-model="doctorForm.work_year" :min="0" :max="80" class="w-220" />
        </el-form-item>
      </el-form>
    </EditDialog>

    <EditDialog
      v-model="scheduleDialogVisible"
      :title="scheduleDialogTitle"
      :confirm-loading="scheduleConfirmLoading"
      @confirm="onScheduleConfirm"
      @cancel="onScheduleDialogCancel"
    >
      <el-form
        ref="scheduleFormRef"
        :model="scheduleForm"
        :rules="scheduleRules"
        label-width="90px"
        label-position="left"
      >
        <el-form-item label="医生" prop="doctor_id">
          <el-select
            v-model="scheduleForm.doctor_id"
            filterable
            clearable
            class="w-360"
            :loading="allDoctorLoading"
          >
            <el-option
              v-for="doctor in allDoctors"
              :key="doctor.id"
              :label="getDoctorDisplay(doctor.id)"
              :value="doctor.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="排班日期" prop="duty_date">
          <el-date-picker
            v-model="scheduleForm.duty_date"
            type="date"
            value-format="YYYY-MM-DD"
            format="YYYY-MM-DD"
            class="w-220"
          />
        </el-form-item>
        <el-form-item label="值班时段" prop="duty_period">
          <el-select v-model="scheduleForm.duty_period" class="w-220">
            <el-option
              v-for="period in dutyPeriodOptions"
              :key="period"
              :label="period"
              :value="period"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="诊室" prop="room">
          <el-input v-model="scheduleForm.room" maxlength="30" placeholder="例如：门诊 301" />
        </el-form-item>
      </el-form>
    </EditDialog>
  </div>
</template>

<style scoped lang="scss">
.doctor-manage {
  display: grid;
  gap: 20px;
}

.app-tabs-card :deep(.el-card__body) {
  padding: $padding-card;
}
</style>
