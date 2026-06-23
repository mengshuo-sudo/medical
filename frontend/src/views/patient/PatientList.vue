<script setup lang="ts">
import { computed, onActivated, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import dayjs from 'dayjs'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules, type UploadRequestOptions } from 'element-plus'
import SearchBar from '@/components/common/SearchBar.vue'
import PaginationTable from '@/components/common/PaginationTable.vue'
import EditDialog from '@/components/common/EditDialog.vue'
import ConfirmDangerButton from '@/components/common/ConfirmDangerButton.vue'
import DetailTabsDialog from '@/components/common/DetailTabsDialog.vue'
import {
  createPatient,
  deletePatient,
  exportPatients,
  getPatientDetail,
  getPatientPage,
  updatePatient,
  upsertPatientHistory,
  type PatientCreate,
  type PatientDetail,
  type PatientOut,
} from '@/api/patient'
import { getDoctorPage, type DoctorOut } from '@/api/doctor'
import { getRecordDetail, getRecordPage, type RecordOut } from '@/api/record'
import {
  createPatientHistoryCase,
  deletePatientHistoryCase,
  deletePatientHistoryFile,
  downloadPatientHistoryFile,
  getPatientHistoryCasePage,
  listPatientHistoryFiles,
  updatePatientHistoryCase,
  uploadPatientHistoryFile,
  type PatientHistoryCaseCreate,
  type PatientHistoryCaseOut,
  type PatientHistoryFileOut,
} from '@/api/patientArchive'
import { useUserStore } from '@/store/user'
import { emitPatientChanged, onRecordChanged } from '@/utils/domainEvents'

const userStore = useUserStore()
const isAdmin = computed(() => userStore.role === 'admin')
const isDoctor = computed(() => userStore.role === 'doctor')

const allDoctors = ref<DoctorOut[]>([])
const doctorLoading = ref(false)

const myDoctorId = computed(() => {
  const myDoctor = allDoctors.value.find((item) => item.phone === userStore.user?.phone)
  return myDoctor?.id ?? null
})

async function fetchDoctors() {
  doctorLoading.value = true
  try {
    const data = await getDoctorPage({ page: 1, pageSize: 200 })
    allDoctors.value = data.list
  } finally {
    doctorLoading.value = false
  }
}

const selectedRows = ref<PatientOut[]>([])

function onSelectionChange(rows: PatientOut[]) {
  selectedRows.value = rows
}

const query = reactive({
  keyword: '',
  name: '',
  phone: '',
  id_card: '',
})

const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const list = ref<PatientOut[]>([])
const loading = ref(false)

async function fetchList() {
  loading.value = true
  try {
    const data = await getPatientPage({
      page: page.value,
      pageSize: pageSize.value,
      keyword: query.keyword || undefined,
      name: query.name || undefined,
      phone: query.phone || undefined,
      id_card: query.id_card || undefined,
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
  query.name = ''
  query.phone = ''
  query.id_card = ''
  page.value = 1
  fetchList()
}

const dialogVisible = ref(false)
const dialogTitle = ref('新增患者')
const confirmLoading = ref(false)
const formRef = ref<FormInstance>()
const form = reactive<PatientCreate & { id?: number }>({
  name: '',
  age: 0,
  gender: '男',
  id_card: '',
  phone: '',
  address: '',
  responsible_doctor_id: undefined,
})

const rules = reactive<FormRules>({
  name: [
    { required: true, message: '请输入姓名', trigger: 'blur' },
    { min: 2, max: 10, message: '姓名长度应为 2-10 个字符', trigger: 'blur' },
  ],
  age: [{ required: true, message: '请输入年龄', trigger: 'change' }],
  gender: [{ required: true, message: '请选择性别', trigger: 'change' }],
  phone: [
    { required: true, message: '请输入手机号', trigger: 'blur' },
    { pattern: /^1\d{10}$/, message: '手机号格式不正确', trigger: 'blur' },
  ],
  id_card: [
    { required: true, message: '请输入身份证号', trigger: 'blur' },
    { pattern: /^\d{17}[\dXx]$/, message: '身份证格式不正确', trigger: 'blur' },
  ],
  address: [{ required: true, message: '请输入住址', trigger: 'blur' }],
  responsible_doctor_id: [{ required: true, message: '请选择责任医生', trigger: 'change' }],
})

function fillForm(p?: PatientOut) {
  if (!p) {
    form.id = undefined
    form.name = ''
    form.age = 0
    form.gender = '男'
    form.id_card = ''
    form.phone = ''
    form.address = ''
    form.responsible_doctor_id = isDoctor.value ? myDoctorId.value ?? undefined : undefined
    return
  }
  form.id = p.id
  form.name = p.name
  form.age = p.age
  form.gender = p.gender
  form.id_card = p.id_card
  form.phone = p.phone
  form.address = p.address
  form.responsible_doctor_id = p.responsible_doctor_id ?? undefined
}

async function onAdd() {
  await fetchDoctors()
  dialogTitle.value = '新增患者'
  fillForm()
  dialogVisible.value = true
}

async function onEdit(row: PatientOut) {
  await fetchDoctors()
  dialogTitle.value = '编辑患者'
  fillForm(row)
  dialogVisible.value = true
}

async function onConfirm() {
  await formRef.value?.validate()
  confirmLoading.value = true
  try {
    if (form.id) {
      await updatePatient(form.id, {
        name: form.name,
        age: form.age,
        gender: form.gender,
        id_card: form.id_card,
        phone: form.phone,
        address: form.address,
        responsible_doctor_id: form.responsible_doctor_id,
      })
      ElMessage.success('患者已更新')
    } else {
      await createPatient({
        name: form.name,
        age: form.age,
        gender: form.gender,
        id_card: form.id_card,
        phone: form.phone,
        address: form.address,
        responsible_doctor_id: form.responsible_doctor_id,
      })
      ElMessage.success('患者已新增')
    }
    dialogVisible.value = false
    await fetchList()
    emitPatientChanged('patient-list')
  } finally {
    confirmLoading.value = false
  }
}

function onCancel() {
  formRef.value?.resetFields()
}

async function onDelete(row: PatientOut) {
  await deletePatient(row.id)
  ElMessage.success('患者已删除')
  await fetchList()
  emitPatientChanged('patient-list')
}

async function onBatchDelete() {
  if (!selectedRows.value.length) return
  const ids = selectedRows.value.map((r) => r.id)
  for (const id of ids) {
    await deletePatient(id)
  }
  selectedRows.value = []
  ElMessage.success('批量删除成功')
  await fetchList()
  emitPatientChanged('patient-list')
}

async function onExport() {
  await exportPatients({
    keyword: query.keyword || undefined,
    name: query.name || undefined,
    phone: query.phone || undefined,
    id_card: query.id_card || undefined,
  })
  await ElMessageBox.alert('患者档案已导出，请在浏览器下载栏查看。', '导出完成', { type: 'success' })
}

const columnStorageKey = 'patient_table_columns'
const columnVisible = reactive({
  age: true,
  gender: true,
  phone: true,
  id_card: true,
  address: true,
  create_time: true,
})

try {
  const raw = localStorage.getItem(columnStorageKey)
  if (raw) {
    const saved = JSON.parse(raw) as Partial<typeof columnVisible>
    Object.assign(columnVisible, saved)
  }
} catch {}

watch(
  () => ({ ...columnVisible }),
  (v) => {
    localStorage.setItem(columnStorageKey, JSON.stringify(v))
  },
  { deep: true },
)

const detailVisible = ref(false)
const detailLoading = ref(false)
const detailActive = ref<'base' | 'history' | 'records' | 'archives'>('base')
const detail = ref<PatientDetail | null>(null)
const historySaving = ref(false)
const historyForm = reactive({
  allergy: '',
  past_illness: '',
})

const recordLoading = ref(false)
const recordPage = ref(1)
const recordPageSize = ref(10)
const recordTotal = ref(0)
const recordList = ref<RecordOut[]>([])

async function fetchRecords() {
  if (!detail.value) return
  recordLoading.value = true
  try {
    const data = await getRecordPage({
      page: recordPage.value,
      pageSize: recordPageSize.value,
      patient_id: detail.value.patient.id,
    })
    recordList.value = data.list
    recordTotal.value = data.total
    recordPage.value = data.page
    recordPageSize.value = data.pageSize
  } finally {
    recordLoading.value = false
  }
}

const fileLoading = ref(false)
const fileUploading = ref(false)
const historyFiles = ref<PatientHistoryFileOut[]>([])
const uploadCategory = ref('外院病历')
const uploadRemark = ref('')

async function fetchHistoryFiles() {
  if (!detail.value) return
  fileLoading.value = true
  try {
    historyFiles.value = await listPatientHistoryFiles(detail.value.patient.id)
  } finally {
    fileLoading.value = false
  }
}

const caseLoading = ref(false)
const casePage = ref(1)
const casePageSize = ref(10)
const caseTotal = ref(0)
const caseKeyword = ref('')
const historyCases = ref<PatientHistoryCaseOut[]>([])

async function fetchHistoryCases() {
  if (!detail.value) return
  caseLoading.value = true
  try {
    const data = await getPatientHistoryCasePage({
      patient_id: detail.value.patient.id,
      page: casePage.value,
      pageSize: casePageSize.value,
      keyword: caseKeyword.value || undefined,
    })
    historyCases.value = data.list
    caseTotal.value = data.total
    casePage.value = data.page
    casePageSize.value = data.pageSize
  } finally {
    caseLoading.value = false
  }
}

const caseDialogVisible = ref(false)
const caseDialogTitle = ref('新增历史病历')
const caseConfirmLoading = ref(false)
const caseFormRef = ref<FormInstance>()
const caseEditingId = ref<number | null>(null)
const caseForm = reactive<Omit<PatientHistoryCaseCreate, 'patient_id'>>({
  visit_date: dayjs().format('YYYY-MM-DD'),
  hospital: '',
  department: '',
  doctor_name: '',
  diagnosis: '',
  treatment: '',
  medicine: '',
  note: '',
})

const caseRules = reactive<FormRules>({
  visit_date: [{ required: true, message: '请选择就诊日期', trigger: 'change' }],
})

function fillCaseForm(row?: PatientHistoryCaseOut) {
  if (!row) {
    caseEditingId.value = null
    caseForm.visit_date = dayjs().format('YYYY-MM-DD')
    caseForm.hospital = ''
    caseForm.department = ''
    caseForm.doctor_name = ''
    caseForm.diagnosis = ''
    caseForm.treatment = ''
    caseForm.medicine = ''
    caseForm.note = ''
    return
  }
  caseEditingId.value = row.id
  caseForm.visit_date = row.visit_date
  caseForm.hospital = row.hospital
  caseForm.department = row.department
  caseForm.doctor_name = row.doctor_name
  caseForm.diagnosis = row.diagnosis
  caseForm.treatment = row.treatment
  caseForm.medicine = row.medicine
  caseForm.note = row.note
}

function onAddHistoryCase() {
  caseDialogTitle.value = '新增历史病历'
  fillCaseForm()
  caseDialogVisible.value = true
}

function onEditHistoryCase(row: PatientHistoryCaseOut) {
  caseDialogTitle.value = '编辑历史病历'
  fillCaseForm(row)
  caseDialogVisible.value = true
}

async function onConfirmHistoryCase() {
  if (!detail.value) return
  await caseFormRef.value?.validate()
  caseConfirmLoading.value = true
  try {
    if (caseEditingId.value) {
      await updatePatientHistoryCase(caseEditingId.value, { ...caseForm })
      ElMessage.success('历史病历已更新')
    } else {
      await createPatientHistoryCase({
        patient_id: detail.value.patient.id,
        ...caseForm,
      })
      ElMessage.success('历史病历已新增')
    }
    caseDialogVisible.value = false
    fetchHistoryCases()
  } finally {
    caseConfirmLoading.value = false
  }
}

async function onDeleteHistoryCase(row: PatientHistoryCaseOut) {
  await deletePatientHistoryCase(row.id)
  ElMessage.success('历史病历已删除')
  fetchHistoryCases()
}

function onSearchHistoryCase() {
  casePage.value = 1
  fetchHistoryCases()
}

function onResetHistoryCase() {
  caseKeyword.value = ''
  casePage.value = 1
  fetchHistoryCases()
}

function onCancelHistoryCase() {
  caseFormRef.value?.resetFields()
}

function beforeUploadHistoryFile(raw: File) {
  const ext = (raw.name.split('.').pop() || '').toLowerCase()
  if (!['pdf', 'png', 'jpg', 'jpeg'].includes(ext)) {
    ElMessage.error('仅支持上传 PDF/PNG/JPG 文件')
    return false
  }
  if (raw.size > 10 * 1024 * 1024) {
    ElMessage.error('文件大小不能超过 10MB')
    return false
  }
  return true
}

async function uploadHistoryFileRequest(options: UploadRequestOptions) {
  if (!detail.value) return
  const file = options.file as File
  fileUploading.value = true
  try {
    await uploadPatientHistoryFile({
      patient_id: detail.value.patient.id,
      file,
      category: uploadCategory.value,
      remark: uploadRemark.value,
    })
    ElMessage.success('附件上传成功')
    uploadRemark.value = ''
    fetchHistoryFiles()
    options.onSuccess?.({})
  } catch (e) {
    options.onError?.(e as any)
    throw e
  } finally {
    fileUploading.value = false
  }
}

function formatSize(size: number) {
  if (!size) return '-'
  const kb = size / 1024
  if (kb < 1024) return `${kb.toFixed(1)} KB`
  return `${(kb / 1024).toFixed(1)} MB`
}

async function onDownloadHistoryFile(row: PatientHistoryFileOut) {
  await downloadPatientHistoryFile(row.id, row.original_name)
}

async function onDeleteHistoryFile(row: PatientHistoryFileOut) {
  await deletePatientHistoryFile(row.id)
  ElMessage.success('附件已删除')
  fetchHistoryFiles()
}

async function onDetail(row: PatientOut) {
  detailVisible.value = true
  detailActive.value = 'base'
  detailLoading.value = true
  try {
    recordPage.value = 1
    recordPageSize.value = 10
    recordTotal.value = 0
    recordList.value = []
    casePage.value = 1
    casePageSize.value = 10
    caseTotal.value = 0
    caseKeyword.value = ''
    historyCases.value = []
    historyFiles.value = []
    const data = await getPatientDetail(row.id)
    detail.value = data
    historyForm.allergy = data.history?.allergy || ''
    historyForm.past_illness = data.history?.past_illness || ''
  } finally {
    detailLoading.value = false
  }
}

watch(
  () => detailActive.value,
  (tab) => {
    if (tab === 'records') fetchRecords()
    if (tab === 'archives') {
      fetchHistoryCases()
      fetchHistoryFiles()
    }
  },
)

async function onSaveHistory() {
  if (!detail.value) return
  historySaving.value = true
  try {
    await upsertPatientHistory({
      patient_id: detail.value.patient.id,
      allergy: historyForm.allergy,
      past_illness: historyForm.past_illness,
    })
    ElMessage.success('病史已保存')
    const data = await getPatientDetail(detail.value.patient.id)
    detail.value = data
  } finally {
    historySaving.value = false
  }
}

const medicalDetailVisible = ref(false)
const medicalDetailLoading = ref(false)
const medicalDetail = ref<RecordOut | null>(null)

async function onMedicalDetail(row: RecordOut) {
  medicalDetailVisible.value = true
  medicalDetailLoading.value = true
  try {
    medicalDetail.value = await getRecordDetail(row.id)
  } finally {
    medicalDetailLoading.value = false
  }
}

function formatTime(v: string) {
  if (!v) return '-'
  return dayjs(v).format('YYYY-MM-DD HH:mm')
}

function formatDate(v: string) {
  if (!v) return '-'
  return dayjs(v).format('YYYY-MM-DD')
}

const disposeRecordChanged = onRecordChanged(async () => {
  if (detailVisible.value && detailActive.value === 'records') {
    await fetchRecords()
  }
})

onMounted(() => {
  fetchDoctors()
  fetchList()
})

onActivated(() => {
  fetchDoctors()
  fetchList()
})

onBeforeUnmount(() => {
  disposeRecordChanged()
})
</script>

<template>
  <div>
    <SearchBar @search="onSearch" @reset="onReset">
      <el-form-item label="关键词">
        <el-input v-model="query.keyword" placeholder="姓名 / 手机号 / 身份证" clearable class="w-280" />
      </el-form-item>
      <el-form-item label="患者姓名">
        <el-input v-model="query.name" placeholder="患者姓名" clearable class="w-220" />
      </el-form-item>
      <el-form-item label="身份证">
        <el-input v-model="query.id_card" placeholder="身份证号" clearable class="w-280" />
      </el-form-item>
      <el-form-item label="手机号">
        <el-input v-model="query.phone" placeholder="手机号" clearable class="w-220" />
      </el-form-item>
    </SearchBar>

    <PaginationTable
      title="患者管理"
      :list="list"
      :total="total"
      :page="page"
      :page-size="pageSize"
      :loading="loading"
      @update:page="(v) => { page = v; fetchList() }"
      @update:page-size="(v) => { pageSize = v; page = 1; fetchList() }"
      @selection-change="onSelectionChange"
    >
      <template #header-extra>
        <el-button type="primary" @click="onAdd">新增患者</el-button>
        <el-button v-if="isAdmin" type="danger" plain :disabled="!selectedRows.length" @click="onBatchDelete">
          批量删除
        </el-button>
        <el-button v-if="isAdmin" plain @click="onExport">导出 Excel</el-button>
        <el-popover trigger="click" placement="bottom-end" width="220">
          <div style="display: flex; flex-direction: column; gap: 8px">
            <el-checkbox v-model="columnVisible.age">年龄</el-checkbox>
            <el-checkbox v-model="columnVisible.gender">性别</el-checkbox>
            <el-checkbox v-model="columnVisible.phone">手机号</el-checkbox>
            <el-checkbox v-model="columnVisible.id_card">身份证</el-checkbox>
            <el-checkbox v-model="columnVisible.address">住址</el-checkbox>
            <el-checkbox v-model="columnVisible.create_time">创建时间</el-checkbox>
          </div>
          <template #reference>
            <el-button plain>列显示</el-button>
          </template>
        </el-popover>
      </template>

      <el-table-column type="selection" width="48" />
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="name" label="姓名" />
      <el-table-column v-if="columnVisible.age" prop="age" label="年龄" width="80" />
      <el-table-column v-if="columnVisible.gender" prop="gender" label="性别" width="80" />
      <el-table-column v-if="columnVisible.phone" prop="phone" label="手机号" />
      <el-table-column v-if="columnVisible.id_card" prop="id_card" label="身份证" width="200" show-overflow-tooltip />
      <el-table-column v-if="columnVisible.address" prop="address" label="住址" min-width="200" show-overflow-tooltip />
      <el-table-column label="责任医生" min-width="180" show-overflow-tooltip>
        <template #default="{ row }">
          {{ row.responsible_doctor_name ? `${row.responsible_doctor_name}${row.responsible_doctor_department ? `（${row.responsible_doctor_department}）` : ''}` : '-' }}
        </template>
      </el-table-column>
      <el-table-column v-if="columnVisible.create_time" label="创建时间" width="170">
        <template #default="{ row }">{{ formatTime(row.create_time) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="220" align="right">
        <template #default="{ row }">
          <el-button type="primary" link @click="onDetail(row)">查看</el-button>
          <el-button type="primary" link @click="onEdit(row)">编辑</el-button>
          <ConfirmDangerButton
            v-if="isAdmin"
            text="删除"
            confirm-text="确认删除该患者吗？"
            @confirm="onDelete(row)"
          />
        </template>
      </el-table-column>
    </PaginationTable>

    <EditDialog
      v-model="dialogVisible"
      :title="dialogTitle"
      :confirm-loading="confirmLoading"
      @confirm="onConfirm"
      @cancel="onCancel"
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="90px" label-position="left" class="app-form--two-column">
        <el-form-item label="姓名" prop="name">
          <el-input v-model="form.name" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="年龄" prop="age">
          <el-input-number v-model="form.age" :min="0" :max="150" class="w-220" />
        </el-form-item>
        <el-form-item label="性别" prop="gender">
          <el-select v-model="form.gender" class="w-220">
            <el-option label="男" value="男" />
            <el-option label="女" value="女" />
          </el-select>
        </el-form-item>
        <el-form-item label="手机号" prop="phone">
          <el-input v-model="form.phone" maxlength="11" />
        </el-form-item>
        <el-form-item label="身份证" prop="id_card">
          <el-input v-model="form.id_card" maxlength="18" />
        </el-form-item>
        <el-form-item label="责任医生" prop="responsible_doctor_id">
          <el-select
            v-model="form.responsible_doctor_id"
            class="w-220"
            filterable
            :loading="doctorLoading"
            :disabled="isDoctor"
          >
            <el-option
              v-for="doctor in allDoctors"
              :key="doctor.id"
              :label="`${doctor.real_name}（${doctor.department}）`"
              :value="doctor.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="住址" prop="address">
          <el-input v-model="form.address" maxlength="255" show-word-limit />
        </el-form-item>
      </el-form>
    </EditDialog>

    <DetailTabsDialog
      v-model="detailVisible"
      title="患者详情"
      width="70%"
      :loading="detailLoading"
      :active-name="detailActive"
      @update:active-name="(v) => (detailActive = v as 'base' | 'history' | 'records' | 'archives')"
    >
      <el-tab-pane label="基础信息" name="base">
        <el-descriptions v-if="detail" :column="2" border>
          <el-descriptions-item label="姓名">{{ detail.patient.name }}</el-descriptions-item>
          <el-descriptions-item label="性别">{{ detail.patient.gender }}</el-descriptions-item>
          <el-descriptions-item label="年龄">{{ detail.patient.age }}</el-descriptions-item>
          <el-descriptions-item label="手机号">{{ detail.patient.phone }}</el-descriptions-item>
          <el-descriptions-item label="身份证">{{ detail.patient.id_card }}</el-descriptions-item>
          <el-descriptions-item label="住址">{{ detail.patient.address }}</el-descriptions-item>
          <el-descriptions-item label="责任医生">
            {{ detail.patient.responsible_doctor_name ? `${detail.patient.responsible_doctor_name}${detail.patient.responsible_doctor_department ? `（${detail.patient.responsible_doctor_department}）` : ''}` : '-' }}
          </el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ formatTime(detail.patient.create_time) }}</el-descriptions-item>
          <el-descriptions-item label="更新时间">{{ formatTime(detail.patient.update_time) }}</el-descriptions-item>
        </el-descriptions>
      </el-tab-pane>

      <el-tab-pane label="病史信息" name="history">
        <el-form v-if="detail" label-width="100px" label-position="left">
          <el-form-item label="过敏史">
            <el-input v-model="historyForm.allergy" type="textarea" :rows="4" maxlength="2000" show-word-limit />
          </el-form-item>
          <el-form-item label="既往病史">
            <el-input v-model="historyForm.past_illness" type="textarea" :rows="4" maxlength="2000" show-word-limit />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" :loading="historySaving" @click="onSaveHistory">保存病史</el-button>
          </el-form-item>
        </el-form>
      </el-tab-pane>

      <el-tab-pane label="系统病历" name="records">
        <el-table :data="recordList" border stripe :loading="recordLoading" class="app-table" style="width: 100%">
          <el-table-column prop="visit_date" label="就诊日期" width="120">
            <template #default="{ row }">{{ formatDate(row.visit_date) }}</template>
          </el-table-column>
          <el-table-column prop="main_complaint" label="主诉" min-width="180" show-overflow-tooltip />
          <el-table-column prop="diagnosis" label="诊断" min-width="180" show-overflow-tooltip />
          <el-table-column label="操作" width="120" align="right">
            <template #default="{ row }">
              <el-button type="primary" link @click="onMedicalDetail(row)">详情</el-button>
            </template>
          </el-table-column>
        </el-table>
        <div class="app-pagination">
          <el-pagination
            background
            layout="total, sizes, prev, pager, next"
            :total="recordTotal"
            :page-size="recordPageSize"
            :current-page="recordPage"
            @update:page-size="(v: number) => { recordPageSize = v; recordPage = 1; fetchRecords() }"
            @update:current-page="(v: number) => { recordPage = v; fetchRecords() }"
          />
        </div>
      </el-tab-pane>

      <el-tab-pane label="关联档案" name="archives">
        <el-divider content-position="left">附件上传</el-divider>
        <el-form inline>
          <el-form-item label="类别">
            <el-select v-model="uploadCategory" class="w-220">
              <el-option label="外院病历" value="外院病历" />
              <el-option label="检查报告" value="检查报告" />
              <el-option label="出院小结" value="出院小结" />
              <el-option label="其他" value="其他" />
            </el-select>
          </el-form-item>
          <el-form-item label="备注">
            <el-input v-model="uploadRemark" placeholder="可选" class="w-280" />
          </el-form-item>
          <el-form-item>
            <el-upload
              :show-file-list="false"
              :before-upload="beforeUploadHistoryFile"
              :http-request="uploadHistoryFileRequest"
            >
              <el-button type="primary" :loading="fileUploading">上传附件</el-button>
            </el-upload>
          </el-form-item>
        </el-form>

        <el-table :data="historyFiles" border stripe :loading="fileLoading" class="app-table" style="width: 100%">
          <el-table-column prop="original_name" label="文件名" min-width="220" show-overflow-tooltip />
          <el-table-column prop="category" label="类别" width="120" />
          <el-table-column label="大小" width="110">
            <template #default="{ row }">{{ formatSize(row.size) }}</template>
          </el-table-column>
          <el-table-column label="上传时间" width="170">
            <template #default="{ row }">{{ formatTime(row.create_time) }}</template>
          </el-table-column>
          <el-table-column label="操作" width="160" align="right">
            <template #default="{ row }">
              <el-button type="primary" link @click="onDownloadHistoryFile(row)">下载</el-button>
              <ConfirmDangerButton
                v-if="isAdmin"
                text="删除"
                confirm-text="确认删除该附件吗？"
                @confirm="onDeleteHistoryFile(row)"
              />
            </template>
          </el-table-column>
        </el-table>

        <el-divider content-position="left">手动记录</el-divider>
        <div class="app-card-header" style="margin-bottom: 12px">
          <div style="display: flex; gap: 12px; align-items: center">
            <el-input v-model="caseKeyword" placeholder="按医院 / 科室 / 医生 / 诊断搜索" class="w-280" clearable />
            <el-button type="primary" :loading="caseLoading" @click="onSearchHistoryCase">查询</el-button>
            <el-button plain @click="onResetHistoryCase">重置</el-button>
          </div>
          <el-button type="primary" @click="onAddHistoryCase">新增历史病历</el-button>
        </div>

        <el-table :data="historyCases" border stripe :loading="caseLoading" class="app-table" style="width: 100%">
          <el-table-column prop="visit_date" label="就诊日期" width="120">
            <template #default="{ row }">{{ formatDate(row.visit_date) }}</template>
          </el-table-column>
          <el-table-column prop="hospital" label="医院" width="160" show-overflow-tooltip />
          <el-table-column prop="department" label="科室" width="140" show-overflow-tooltip />
          <el-table-column prop="doctor_name" label="医生" width="140" show-overflow-tooltip />
          <el-table-column prop="diagnosis" label="诊断" min-width="180" show-overflow-tooltip />
          <el-table-column label="操作" width="160" align="right">
            <template #default="{ row }">
              <el-button type="primary" link @click="onEditHistoryCase(row)">编辑</el-button>
              <ConfirmDangerButton
                v-if="isAdmin"
                text="删除"
                confirm-text="确认删除这条历史病历吗？"
                @confirm="onDeleteHistoryCase(row)"
              />
            </template>
          </el-table-column>
        </el-table>

        <div class="app-pagination">
          <el-pagination
            background
            layout="total, sizes, prev, pager, next"
            :total="caseTotal"
            :page-size="casePageSize"
            :current-page="casePage"
            @update:page-size="(v: number) => { casePageSize = v; casePage = 1; fetchHistoryCases() }"
            @update:current-page="(v: number) => { casePage = v; fetchHistoryCases() }"
          />
        </div>
      </el-tab-pane>
    </DetailTabsDialog>

    <EditDialog
      v-model="caseDialogVisible"
      :title="caseDialogTitle"
      :confirm-loading="caseConfirmLoading"
      @confirm="onConfirmHistoryCase"
      @cancel="onCancelHistoryCase"
    >
      <el-form ref="caseFormRef" :model="caseForm" :rules="caseRules" label-width="90px" label-position="left">
        <el-form-item label="就诊日期" prop="visit_date">
          <el-date-picker v-model="caseForm.visit_date" type="date" value-format="YYYY-MM-DD" format="YYYY-MM-DD" />
        </el-form-item>
        <el-form-item label="医院">
          <el-input v-model="caseForm.hospital" maxlength="100" show-word-limit />
        </el-form-item>
        <el-form-item label="科室">
          <el-input v-model="caseForm.department" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="医生">
          <el-input v-model="caseForm.doctor_name" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="诊断">
          <el-input v-model="caseForm.diagnosis" type="textarea" :rows="3" maxlength="2000" show-word-limit />
        </el-form-item>
        <el-form-item label="治疗方案">
          <el-input v-model="caseForm.treatment" type="textarea" :rows="3" maxlength="2000" show-word-limit />
        </el-form-item>
        <el-form-item label="用药记录">
          <el-input v-model="caseForm.medicine" type="textarea" :rows="3" maxlength="2000" show-word-limit />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="caseForm.note" type="textarea" :rows="3" maxlength="2000" show-word-limit />
        </el-form-item>
      </el-form>
    </EditDialog>

    <el-dialog v-model="medicalDetailVisible" title="病历详情" width="60%" class="app-dialog" append-to-body destroy-on-close>
      <div v-loading="medicalDetailLoading">
        <el-descriptions v-if="medicalDetail" :column="2" border>
          <el-descriptions-item label="就诊日期">{{ formatDate(medicalDetail.visit_date) }}</el-descriptions-item>
          <el-descriptions-item label="病历ID">{{ medicalDetail.id }}</el-descriptions-item>
          <el-descriptions-item label="主诉" :span="2">{{ medicalDetail.main_complaint }}</el-descriptions-item>
          <el-descriptions-item label="诊断" :span="2">{{ medicalDetail.diagnosis }}</el-descriptions-item>
          <el-descriptions-item label="治疗方案" :span="2">{{ medicalDetail.treatment_plan }}</el-descriptions-item>
          <el-descriptions-item label="医嘱" :span="2">{{ medicalDetail.doctor_advice }}</el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ formatTime(medicalDetail.create_time) }}</el-descriptions-item>
          <el-descriptions-item label="更新时间">{{ formatTime(medicalDetail.update_time) }}</el-descriptions-item>
        </el-descriptions>
      </div>
    </el-dialog>
  </div>
</template>
