<script setup lang="ts">
import dayjs from 'dayjs'
import { computed, onActivated, onBeforeUnmount, onMounted, reactive, ref } from 'vue'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import SearchBar from '@/components/common/SearchBar.vue'
import PaginationTable from '@/components/common/PaginationTable.vue'
import EditDialog from '@/components/common/EditDialog.vue'
import DetailTabsDialog from '@/components/common/DetailTabsDialog.vue'
import ConfirmDangerButton from '@/components/common/ConfirmDangerButton.vue'
import { getDoctorPage, type DoctorOut } from '@/api/doctor'
import { getPatientPage, type PatientOut } from '@/api/patient'
import {
  createRecord,
  deleteRecord,
  getRecordDetail,
  getRecordPage,
  getRecordPrintData,
  updateRecord,
  type RecordCreate,
  type RecordOut,
} from '@/api/record'
import { formatDate, formatDateTime, formatMoney } from '@/utils/format'
import { isMoney } from '@/utils/validate'
import { useUserStore } from '@/store/user'
import {
  emitRecordChanged,
  onPatientChanged,
  onRecordChanged,
} from '@/utils/domainEvents'

const userStore = useUserStore()
const isAdmin = computed(() => userStore.role === 'admin')
const isDoctor = computed(() => userStore.role === 'doctor')

const query = reactive({
  patient_name: '',
  visit_date: '',
  doctor_id: undefined as number | undefined,
})

const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const list = ref<RecordOut[]>([])
const loading = ref(false)

async function fetchList() {
  loading.value = true
  try {
    const data = await getRecordPage({
      page: page.value,
      pageSize: pageSize.value,
      patient_name: query.patient_name || undefined,
      visit_date: query.visit_date || undefined,
      doctor_id: query.doctor_id || undefined,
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
  query.patient_name = ''
  query.visit_date = ''
  query.doctor_id = isDoctor.value ? myDoctorId.value || undefined : undefined
  page.value = 1
  fetchList()
}

const allPatients = ref<PatientOut[]>([])
const allDoctors = ref<DoctorOut[]>([])
const optionLoading = ref(false)

const myDoctorId = computed(() => {
  const myDoctor = allDoctors.value.find((item) => item.phone === userStore.user?.phone)
  return myDoctor?.id
})

async function fetchOptions() {
  optionLoading.value = true
  try {
    const [patientData, doctorData] = await Promise.all([
      getPatientPage({ page: 1, pageSize: 200 }),
      getDoctorPage({ page: 1, pageSize: 200 }),
    ])
    allPatients.value = patientData.list
    allDoctors.value = doctorData.list
    if (isDoctor.value) {
      query.doctor_id = myDoctorId.value || undefined
    }
  } finally {
    optionLoading.value = false
  }
}

async function refreshPageData() {
  await Promise.all([fetchOptions(), fetchList()])
}

const dialogVisible = ref(false)
const dialogTitle = ref('新增病历')
const confirmLoading = ref(false)
const formRef = ref<FormInstance>()
const form = reactive<RecordCreate & { id?: number }>({
  patient_id: 0,
  doctor_id: 0,
  main_complaint: '',
  diagnosis: '',
  treatment_plan: '',
  doctor_advice: '',
  visit_date: dayjs().format('YYYY-MM-DD'),
  register_fee: 0,
  check_fee: 0,
  medicine_fee: 0,
  treat_fee: 0,
})

const moneyValidator = (_: unknown, value: number, callback: (error?: Error) => void) => {
  if (value == null || Number.isNaN(value)) {
    callback(new Error('请输入金额'))
    return
  }
  if (!isMoney(String(value))) {
    callback(new Error('金额最多保留两位小数'))
    return
  }
  callback()
}

const rules = reactive<FormRules>({
  patient_id: [{ required: true, message: '请选择患者', trigger: 'change' }],
  doctor_id: [{ required: true, message: '请选择接诊医生', trigger: 'change' }],
  main_complaint: [{ required: true, message: '请输入主诉', trigger: 'blur' }],
  diagnosis: [{ required: true, message: '请输入诊断', trigger: 'blur' }],
  treatment_plan: [{ required: true, message: '请输入治疗方案', trigger: 'blur' }],
  doctor_advice: [{ required: true, message: '请输入医嘱', trigger: 'blur' }],
  visit_date: [{ required: true, message: '请选择就诊日期', trigger: 'change' }],
  register_fee: [{ validator: moneyValidator, trigger: 'blur' }],
  check_fee: [{ validator: moneyValidator, trigger: 'blur' }],
  medicine_fee: [{ validator: moneyValidator, trigger: 'blur' }],
  treat_fee: [{ validator: moneyValidator, trigger: 'blur' }],
})

function scrollToFirstError() {
  const firstError = document.querySelector('.el-form-item.is-error')
  firstError?.scrollIntoView({ behavior: 'smooth', block: 'center' })
}

function fillForm(row?: RecordOut) {
  form.id = row?.id
  form.patient_id = row?.patient_id ?? 0
  form.doctor_id = row?.doctor_id ?? (myDoctorId.value || 0)
  form.main_complaint = row?.main_complaint ?? ''
  form.diagnosis = row?.diagnosis ?? ''
  form.treatment_plan = row?.treatment_plan ?? ''
  form.doctor_advice = row?.doctor_advice ?? ''
  form.visit_date = row?.visit_date ?? dayjs().format('YYYY-MM-DD')
  form.register_fee = 0
  form.check_fee = 0
  form.medicine_fee = 0
  form.treat_fee = 0
}

async function onAdd() {
  await fetchOptions()
  dialogTitle.value = '新增病历'
  fillForm()
  dialogVisible.value = true
}

async function onEdit(row: RecordOut) {
  await fetchOptions()
  dialogTitle.value = '编辑病历'
  const detail = await getRecordDetail(row.id)
  fillForm(detail)
  dialogVisible.value = true
}

async function onConfirm() {
  try {
    await formRef.value?.validate()
  } catch {
    scrollToFirstError()
    return
  }

  confirmLoading.value = true
  try {
    const payload = {
      patient_id: form.patient_id,
      doctor_id: form.doctor_id,
      main_complaint: form.main_complaint,
      diagnosis: form.diagnosis,
      treatment_plan: form.treatment_plan,
      doctor_advice: form.doctor_advice,
      visit_date: form.visit_date,
      register_fee: Number(form.register_fee || 0),
      check_fee: Number(form.check_fee || 0),
      medicine_fee: Number(form.medicine_fee || 0),
      treat_fee: Number(form.treat_fee || 0),
    }

    if (form.id) {
      await updateRecord(form.id, payload)
      ElMessage.success('病历已更新')
    } else {
      await createRecord(payload)
      ElMessage.success('病历已新增')
    }

    dialogVisible.value = false
    await refreshPageData()
    emitRecordChanged('record-manage')
  } finally {
    confirmLoading.value = false
  }
}

function onCancel() {
  formRef.value?.resetFields()
}

async function onDelete(row: RecordOut) {
  await deleteRecord(row.id)
  ElMessage.success('病历已删除')
  await refreshPageData()
  emitRecordChanged('record-manage')
}

const detailVisible = ref(false)
const detailLoading = ref(false)
const detailActive = ref('basic')
const currentDetail = ref<RecordOut | null>(null)

async function openDetail(row: RecordOut) {
  detailVisible.value = true
  detailActive.value = 'basic'
  detailLoading.value = true
  try {
    currentDetail.value = await getRecordDetail(row.id)
  } finally {
    detailLoading.value = false
  }
}

const printVisible = ref(false)
const printLoading = ref(false)
const printData = ref<RecordOut | null>(null)

async function openPrint(row: RecordOut) {
  printVisible.value = true
  printLoading.value = true
  try {
    const data = await getRecordPrintData(row.id)
    printData.value = data.medical
  } finally {
    printLoading.value = false
  }
}

function doPrint() {
  window.print()
}

const disposePatientChanged = onPatientChanged(async () => {
  await fetchOptions()
  await fetchList()
})

const disposeRecordChanged = onRecordChanged(async (detail) => {
  if (detail.source === 'record-manage') return
  await fetchList()
})

onMounted(async () => {
  await refreshPageData()
})

onActivated(async () => {
  await refreshPageData()
})

onBeforeUnmount(() => {
  disposePatientChanged()
  disposeRecordChanged()
})
</script>

<template>
  <div class="record-page">
    <SearchBar @search="onSearch" @reset="onReset">
      <el-form-item label="患者姓名">
        <el-input v-model="query.patient_name" placeholder="按患者姓名查询" clearable class="w-220" />
      </el-form-item>
      <el-form-item label="就诊日期">
        <el-date-picker
          v-model="query.visit_date"
          type="date"
          value-format="YYYY-MM-DD"
          format="YYYY-MM-DD"
          class="w-220"
        />
      </el-form-item>
      <el-form-item label="接诊医生">
        <el-select v-model="query.doctor_id" clearable filterable class="w-320" :loading="optionLoading" :disabled="isDoctor">
          <el-option
            v-for="doctor in allDoctors"
            :key="doctor.id"
            :label="`${doctor.real_name}（${doctor.department}）`"
            :value="doctor.id"
          />
        </el-select>
      </el-form-item>
    </SearchBar>

    <PaginationTable
      title="病历列表"
      :list="list"
      :total="total"
      :page="page"
      :page-size="pageSize"
      :loading="loading"
      @update:page="(v) => { page = v; fetchList() }"
      @update:page-size="(v) => { pageSize = v; page = 1; fetchList() }"
    >
      <template #header-extra>
        <el-button type="primary" @click="onAdd">新增病历</el-button>
      </template>

      <el-table-column prop="id" label="病历ID" width="90" />
      <el-table-column prop="patient_name" label="患者" width="120" />
      <el-table-column prop="doctor_name" label="接诊医生" width="140" />
      <el-table-column prop="doctor_department" label="科室" width="120" />
      <el-table-column label="就诊日期" width="120">
        <template #default="{ row }">{{ formatDate(row.visit_date) }}</template>
      </el-table-column>
      <el-table-column prop="diagnosis" label="诊断" min-width="220" show-overflow-tooltip />
      <el-table-column label="账单状态" width="100">
        <template #default="{ row }">
          <el-tag v-if="row.bill_status" :type="row.bill_status === '已结算' ? 'success' : 'warning'">
            {{ row.bill_status }}
          </el-tag>
          <span v-else>-</span>
        </template>
      </el-table-column>
      <el-table-column label="账单金额" width="120">
        <template #default="{ row }">{{ row.total_money != null ? formatMoney(row.total_money) : '-' }}</template>
      </el-table-column>
      <el-table-column label="操作" width="240" align="right">
        <template #default="{ row }">
          <el-button type="primary" link @click="openDetail(row)">详情</el-button>
          <el-button type="primary" link @click="openPrint(row)">打印</el-button>
          <el-button type="primary" link @click="onEdit(row)">编辑</el-button>
          <ConfirmDangerButton
            v-if="isAdmin"
            text="删除"
            confirm-text="确认删除这条病历吗？"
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
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="90px"
        label-position="left"
        class="app-form--two-column"
      >
        <el-form-item label="患者" prop="patient_id">
          <el-select v-model="form.patient_id" filterable class="w-320" :loading="optionLoading">
            <el-option v-for="patient in allPatients" :key="patient.id" :label="patient.name" :value="patient.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="接诊医生" prop="doctor_id">
          <el-select v-model="form.doctor_id" filterable class="w-320" :loading="optionLoading" :disabled="isDoctor">
            <el-option
              v-for="doctor in allDoctors"
              :key="doctor.id"
              :label="`${doctor.real_name}（${doctor.department}）`"
              :value="doctor.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="就诊日期" prop="visit_date">
          <el-date-picker
            v-model="form.visit_date"
            type="date"
            value-format="YYYY-MM-DD"
            format="YYYY-MM-DD"
            class="w-220"
          />
        </el-form-item>
        <el-form-item label="主诉" prop="main_complaint">
          <el-input v-model="form.main_complaint" type="textarea" :rows="4" maxlength="2000" show-word-limit />
        </el-form-item>
        <el-form-item label="诊断" prop="diagnosis">
          <el-input v-model="form.diagnosis" type="textarea" :rows="6" maxlength="2000" show-word-limit />
        </el-form-item>
        <el-form-item label="治疗方案" prop="treatment_plan">
          <el-input v-model="form.treatment_plan" type="textarea" :rows="6" maxlength="2000" show-word-limit />
        </el-form-item>
        <el-form-item label="医嘱" prop="doctor_advice">
          <el-input v-model="form.doctor_advice" type="textarea" :rows="6" maxlength="2000" show-word-limit />
        </el-form-item>
        <el-form-item label="挂号费" prop="register_fee">
          <el-input-number v-model="form.register_fee" :min="0" :precision="2" class="w-220" />
        </el-form-item>
        <el-form-item label="检查费" prop="check_fee">
          <el-input-number v-model="form.check_fee" :min="0" :precision="2" class="w-220" />
        </el-form-item>
        <el-form-item label="药费" prop="medicine_fee">
          <el-input-number v-model="form.medicine_fee" :min="0" :precision="2" class="w-220" />
        </el-form-item>
        <el-form-item label="治疗费" prop="treat_fee">
          <el-input-number v-model="form.treat_fee" :min="0" :precision="2" class="w-220" />
        </el-form-item>
      </el-form>
    </EditDialog>

    <DetailTabsDialog
      v-model="detailVisible"
      title="病历详情"
      :loading="detailLoading"
      :active-name="detailActive"
      @update:active-name="(v) => (detailActive = v)"
    >
      <el-tab-pane label="基础信息" name="basic">
        <el-descriptions v-if="currentDetail" :column="2" border>
          <el-descriptions-item label="病历ID">{{ currentDetail.id }}</el-descriptions-item>
          <el-descriptions-item label="患者">{{ currentDetail.patient_name }}</el-descriptions-item>
          <el-descriptions-item label="接诊医生">{{ currentDetail.doctor_name }}</el-descriptions-item>
          <el-descriptions-item label="科室">{{ currentDetail.doctor_department }}</el-descriptions-item>
          <el-descriptions-item label="就诊日期">{{ formatDate(currentDetail.visit_date) }}</el-descriptions-item>
          <el-descriptions-item label="账单状态">{{ currentDetail.bill_status || '-' }}</el-descriptions-item>
        </el-descriptions>
      </el-tab-pane>
      <el-tab-pane label="病历内容" name="content">
        <template v-if="currentDetail">
          <h4>主诉</h4>
          <p class="record-page__rich">{{ currentDetail.main_complaint }}</p>
          <h4>诊断</h4>
          <p class="record-page__rich">{{ currentDetail.diagnosis }}</p>
          <h4>治疗方案</h4>
          <p class="record-page__rich">{{ currentDetail.treatment_plan }}</p>
          <h4>医嘱</h4>
          <p class="record-page__rich">{{ currentDetail.doctor_advice }}</p>
        </template>
      </el-tab-pane>
    </DetailTabsDialog>

    <el-dialog v-model="printVisible" title="病历打印页" width="820px" class="record-print-dialog" append-to-body>
      <div v-loading="printLoading" class="record-print">
        <div v-if="printData" class="record-print__paper">
          <div class="record-print__header">
            <h2>门诊病历</h2>
            <div>打印时间：{{ formatDateTime(new Date()) }}</div>
          </div>
          <div class="record-print__meta">
            <span>病历ID：{{ printData.id }}</span>
            <span>患者：{{ printData.patient_name }}</span>
            <span>接诊医生：{{ printData.doctor_name }}</span>
            <span>就诊日期：{{ formatDate(printData.visit_date) }}</span>
          </div>
          <section>
            <h3>主诉</h3>
            <p>{{ printData.main_complaint }}</p>
          </section>
          <section>
            <h3>诊断</h3>
            <p>{{ printData.diagnosis }}</p>
          </section>
          <section>
            <h3>治疗方案</h3>
            <p>{{ printData.treatment_plan }}</p>
          </section>
          <section>
            <h3>医嘱</h3>
            <p>{{ printData.doctor_advice }}</p>
          </section>
        </div>
      </div>
      <template #footer>
        <el-button @click="printVisible = false">关闭</el-button>
        <el-button type="primary" @click="doPrint">打印</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped lang="scss">
.record-page__rich {
  margin: 0 0 16px;
  line-height: 1.8;
  white-space: pre-wrap;
}

.record-print__paper {
  width: 210mm;
  min-height: 297mm;
  margin: 0 auto;
  padding: 18mm 16mm;
  background: #fff;
  color: #111827;
  box-sizing: border-box;
}

.record-print__header {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  border-bottom: 2px solid #cbd5e1;
  padding-bottom: 12px;
  margin-bottom: 16px;
}

.record-print__meta {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px 16px;
  margin-bottom: 20px;
}

.record-print__paper section {
  margin-bottom: 20px;
}

.record-print__paper p {
  line-height: 1.9;
  white-space: pre-wrap;
}

@media print {
  :global(body) * {
    visibility: hidden;
  }

  :global(.record-print-dialog),
  :global(.record-print-dialog *) {
    visibility: visible;
  }

  :global(.record-print-dialog .el-dialog__header),
  :global(.record-print-dialog .el-dialog__footer) {
    display: none !important;
  }

  :global(.record-print-dialog .el-dialog) {
    width: auto !important;
    margin: 0 !important;
    box-shadow: none !important;
  }
}
</style>
