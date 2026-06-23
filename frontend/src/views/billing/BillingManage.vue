<script setup lang="ts">
import dayjs from 'dayjs'
import { computed, onActivated, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import SearchBar from '@/components/common/SearchBar.vue'
import PaginationTable from '@/components/common/PaginationTable.vue'
import EditDialog from '@/components/common/EditDialog.vue'
import ExportButton from '@/components/common/ExportButton.vue'
import ConfirmDangerButton from '@/components/common/ConfirmDangerButton.vue'
import { getPatientPage, type PatientOut } from '@/api/patient'
import { getRecordPage, type RecordOut } from '@/api/record'
import {
  createBilling,
  deleteBilling,
  getBillingPage,
  payBilling,
  updateBilling,
  type BillingCreate,
  type BillingOut,
  type BillingStatus,
} from '@/api/billing'
import { formatDate, formatDateTime, formatMoney } from '@/utils/format'
import { isMoney } from '@/utils/validate'
import { useUserStore } from '@/store/user'
import { emitRecordChanged, onPatientChanged, onRecordChanged } from '@/utils/domainEvents'

const userStore = useUserStore()
const isAdmin = computed(() => userStore.role === 'admin')

const query = reactive({
  patient_name: '',
  status: '' as BillingStatus | '',
  pay_time: '',
})

const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const list = ref<BillingOut[]>([])
const loading = ref(false)

async function fetchList() {
  loading.value = true
  try {
    const data = await getBillingPage({
      page: page.value,
      pageSize: pageSize.value,
      patient_name: query.patient_name || undefined,
      status: query.status || undefined,
      pay_time: query.pay_time || undefined,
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
  query.status = ''
  query.pay_time = ''
  page.value = 1
  fetchList()
}

const patients = ref<PatientOut[]>([])
const records = ref<RecordOut[]>([])
const optionLoading = ref(false)

async function fetchOptions() {
  if (!isAdmin.value) return
  optionLoading.value = true
  try {
    const [patientData, recordData] = await Promise.all([
      getPatientPage({ page: 1, pageSize: 200 }),
      getRecordPage({ page: 1, pageSize: 200 }),
    ])
    patients.value = patientData.list
    records.value = recordData.list
  } finally {
    optionLoading.value = false
  }
}

async function refreshPageData() {
  await Promise.all([fetchList(), fetchOptions()])
}

type BillingForm = Omit<BillingCreate, 'patient_id' | 'medical_id'> & {
  id?: number
  patient_id: number | null
  medical_id: number | null
}

const dialogVisible = ref(false)
const dialogTitle = ref('新增账单')
const confirmLoading = ref(false)
const formRef = ref<FormInstance>()
const form = reactive<BillingForm>({
  patient_id: null,
  medical_id: null,
  register_fee: 0,
  check_fee: 0,
  medicine_fee: 0,
  treat_fee: 0,
})

const positiveIdValidator = (_: unknown, value: number | null, callback: (error?: Error) => void) => {
  if (typeof value !== 'number' || value < 1) {
    callback(new Error('请选择有效数据'))
    return
  }
  callback()
}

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
  patient_id: [{ validator: positiveIdValidator, trigger: 'change' }],
  medical_id: [{ validator: positiveIdValidator, trigger: 'change' }],
  register_fee: [{ validator: moneyValidator, trigger: 'blur' }],
  check_fee: [{ validator: moneyValidator, trigger: 'blur' }],
  medicine_fee: [{ validator: moneyValidator, trigger: 'blur' }],
  treat_fee: [{ validator: moneyValidator, trigger: 'blur' }],
})

function fillForm(row?: BillingOut) {
  form.id = row?.id
  form.patient_id = row?.patient_id ?? null
  form.medical_id = row?.medical_id ?? null
  form.register_fee = row?.register_fee ?? 0
  form.check_fee = row?.check_fee ?? 0
  form.medicine_fee = row?.medicine_fee ?? 0
  form.treat_fee = row?.treat_fee ?? 0
}

async function onAdd() {
  await fetchOptions()
  dialogTitle.value = '新增账单'
  fillForm()
  dialogVisible.value = true
}

async function onEdit(row: BillingOut) {
  await fetchOptions()
  dialogTitle.value = '编辑账单'
  fillForm(row)
  dialogVisible.value = true
}

async function onConfirm() {
  try {
    await formRef.value?.validate()
    if (form.patient_id == null || form.medical_id == null) return

    confirmLoading.value = true
    const payload: BillingCreate = {
      patient_id: form.patient_id,
      medical_id: form.medical_id,
      register_fee: Number(form.register_fee || 0),
      check_fee: Number(form.check_fee || 0),
      medicine_fee: Number(form.medicine_fee || 0),
      treat_fee: Number(form.treat_fee || 0),
    }

    if (form.id) {
      await updateBilling(form.id, payload)
      ElMessage.success('账单已更新')
    } else {
      await createBilling(payload)
      ElMessage.success('账单已新增')
    }

    dialogVisible.value = false
    await refreshPageData()
    emitRecordChanged('billing-manage')
  } finally {
    confirmLoading.value = false
  }
}

function onCancel() {
  formRef.value?.resetFields()
}

const payVisible = ref(false)
const payLoading = ref(false)
const payFormRef = ref<FormInstance>()
const payForm = reactive({
  bill_id: 0,
  pay_time: dayjs().format('YYYY-MM-DD HH:mm:ss'),
})

const payRules = reactive<FormRules>({
  pay_time: [{ required: true, message: '请选择支付时间', trigger: 'change' }],
})

function openPay(row: BillingOut) {
  payForm.bill_id = row.id
  payForm.pay_time = dayjs().format('YYYY-MM-DD HH:mm:ss')
  payVisible.value = true
}

async function onPayConfirm() {
  try {
    await payFormRef.value?.validate()
    payLoading.value = true
    await payBilling(payForm.bill_id, {
      pay_time: payForm.pay_time,
    })
    ElMessage.success('账单已结算')
    payVisible.value = false
    await fetchList()
    emitRecordChanged('billing-manage')
  } finally {
    payLoading.value = false
  }
}

async function onDelete(row: BillingOut) {
  await deleteBilling(row.id)
  ElMessage.success('账单已删除')
  await fetchList()
  emitRecordChanged('billing-manage')
}

const filteredRecords = computed(() => {
  if (!form.patient_id) return records.value
  return records.value.filter((record) => record.patient_id === form.patient_id)
})

watch(
  () => form.patient_id,
  (patientId) => {
    if (!patientId) {
      form.medical_id = null
      return
    }
    if (!filteredRecords.value.some((record) => record.id === form.medical_id)) {
      form.medical_id = null
    }
  },
)

function rowClassName({ row }: { row: BillingOut; rowIndex: number }) {
  return row.status === '未结算' ? 'row-highlight-warning' : ''
}

const disposePatientChanged = onPatientChanged(async () => {
  await refreshPageData()
})

const disposeRecordChanged = onRecordChanged(async (detail) => {
  if (detail.source === 'billing-manage') return
  await refreshPageData()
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
  <div>
    <SearchBar @search="onSearch" @reset="onReset">
      <el-form-item label="患者">
        <el-input v-model="query.patient_name" placeholder="按患者姓名查询" clearable class="w-220" />
      </el-form-item>
      <el-form-item label="状态">
        <el-select v-model="query.status" clearable class="w-220">
          <el-option label="未结算" value="未结算" />
          <el-option label="已结算" value="已结算" />
        </el-select>
      </el-form-item>
      <el-form-item label="日期">
        <el-date-picker
          v-model="query.pay_time"
          type="date"
          value-format="YYYY-MM-DD"
          format="YYYY-MM-DD"
          class="w-220"
        />
      </el-form-item>
    </SearchBar>

    <PaginationTable
      title="费用账单"
      :list="list"
      :total="total"
      :page="page"
      :page-size="pageSize"
      :loading="loading"
      :row-class-name="rowClassName"
      @update:page="(v) => { page = v; fetchList() }"
      @update:page-size="(v) => { pageSize = v; page = 1; fetchList() }"
    >
      <template #header-extra>
        <ExportButton
          v-if="isAdmin"
          url="/bill/export"
          :params="{ patient_name: query.patient_name || undefined, status: query.status || undefined, pay_time: query.pay_time || undefined }"
          filename="billing-report.xlsx"
        />
        <el-button v-if="isAdmin" type="primary" @click="onAdd">新增账单</el-button>
      </template>

      <el-table-column prop="id" label="账单ID" width="90" />
      <el-table-column prop="patient_name" label="患者" width="120" />
      <el-table-column prop="medical_id" label="病历ID" width="90" />
      <el-table-column prop="doctor_name" label="接诊医生" width="120" />
      <el-table-column label="就诊日期" width="120">
        <template #default="{ row }">{{ formatDate(row.visit_date || '') }}</template>
      </el-table-column>
      <el-table-column label="总金额" width="120">
        <template #default="{ row }">{{ formatMoney(row.total_money) }}</template>
      </el-table-column>
      <el-table-column label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.status === '已结算' ? 'success' : 'warning'">{{ row.status }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="支付时间" width="170">
        <template #default="{ row }">{{ row.pay_time ? formatDateTime(row.pay_time) : '-' }}</template>
      </el-table-column>
      <el-table-column label="操作" width="260" align="right">
        <template #default="{ row }">
          <template v-if="isAdmin">
            <el-button v-if="row.status !== '已结算'" type="primary" link @click="openPay(row)">结算</el-button>
            <el-button type="primary" link @click="onEdit(row)">编辑</el-button>
            <ConfirmDangerButton
              text="删除"
              confirm-text="确认删除这条账单吗？"
              @confirm="onDelete(row)"
            />
          </template>
          <span v-else>-</span>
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
      <el-form ref="formRef" :model="form" :rules="rules" label-width="90px" label-position="left">
        <el-form-item label="患者" prop="patient_id">
          <el-select v-model="form.patient_id" filterable class="w-320" :loading="optionLoading" clearable>
            <el-option v-for="patient in patients" :key="patient.id" :label="patient.name" :value="patient.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="关联病历" prop="medical_id">
          <el-select v-model="form.medical_id" filterable class="w-360" :loading="optionLoading" clearable>
            <el-option
              v-for="record in filteredRecords"
              :key="record.id"
              :label="`${record.id} - ${record.patient_name} / ${record.doctor_name}`"
              :value="record.id"
            />
          </el-select>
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

    <EditDialog
      v-model="payVisible"
      title="账单结算"
      width="480px"
      :confirm-loading="payLoading"
      @confirm="onPayConfirm"
      @cancel="() => payFormRef?.resetFields?.()"
    >
      <el-form ref="payFormRef" :model="payForm" :rules="payRules" label-width="90px" label-position="left">
        <el-form-item label="支付时间" prop="pay_time">
          <el-date-picker
            v-model="payForm.pay_time"
            type="datetime"
            value-format="YYYY-MM-DD HH:mm:ss"
            format="YYYY-MM-DD HH:mm:ss"
            class="w-320"
          />
        </el-form-item>
      </el-form>
    </EditDialog>
  </div>
</template>
